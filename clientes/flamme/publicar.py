#!/usr/bin/env python3
"""Sobe e programa os carrosséis do dia da Flamme (@flamme_mkt) na plataforma da Flamme.

Uso:
  python3 clientes/flamme/publicar.py AAAA-MM-DD            # programa as pastas 08h, 11h, 13h, 18h, 21h
  python3 clientes/flamme/publicar.py AAAA-MM-DD --checar   # lista o que já está programado no dia
  python3 clientes/flamme/publicar.py --historico 30        # títulos dos últimos dias (para não repetir tema)
  python3 clientes/flamme/publicar.py AAAA-MM-DD --substituir 11h 13h   # troca as imagens de posts já programados

Lê carrosseis/flamme-diario/AAAA-MM-DD/HHh/{jpg/slide-0N.jpg, legenda.txt, roteiro.json}.
Cada carrossel vira uma demanda tipo "post" com várias imagens (carrossel), legenda e publicação automática.
Não duplica: se já houver post da Flamme programado naquele horário, pula.
"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

B = "https://plataforma-flamme.andrezaoli.workers.dev"
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
CLIENTE = json.load(open(os.path.join(AQUI, "config.json")))["cliente_id"]
TZ = ZoneInfo("America/Sao_Paulo")
HORARIOS = ["08h", "11h", "13h", "18h", "21h"]


def api(method, path, data=None, arquivo=None, nome=None):
    cmd = ["curl", "-s", "-X", method, B + path]
    if arquivo:
        cmd += ["-H", "content-type: image/jpeg", "-H", "x-nome: " + nome, "--data-binary", "@" + arquivo]
    elif data is not None:
        cmd += ["-H", "content-type: application/json", "-d", json.dumps(data)]
    r = subprocess.run(cmd, capture_output=True, text=True).stdout
    try:
        return json.loads(r)
    except Exception:
        raise SystemExit(f"Resposta inesperada de {path}: {r[:300]}")


def demandas():
    d = api("GET", f"/api/demandas?cliente={CLIENTE}")
    return d if isinstance(d, list) else d.get("demandas", [])


def local(ag):
    return datetime.fromisoformat(ag.replace("Z", "+00:00")).astimezone(TZ)


def do_dia(dia):
    return [x for x in demandas() if x.get("agendado_para") and x.get("agendado_para") != "None"
            and local(x["agendado_para"]).date().isoformat() == dia]


def limpa(t):
    return re.sub(r"<[^>]+>", "", t.replace("<br>", " "))


def main():
    a = sys.argv[1:]
    if a and a[0] == "--historico":
        lim = datetime.now(timezone.utc) - timedelta(days=int(a[1]) if len(a) > 1 else 30)
        for x in sorted(demandas(), key=lambda x: str(x.get("agendado_para"))):
            ag = x.get("agendado_para")
            if ag and ag != "None" and local(ag) >= lim:
                print(local(ag).strftime("%d/%m %Hh"), "|", x.get("titulo"))
        return
    dia = a[0]
    ja = do_dia(dia)
    horas_ja = {local(x["agendado_para"]).strftime("%H") for x in ja}
    if "--substituir" in a:
        for h in a[a.index("--substituir") + 1:]:
            pasta = os.path.join(RAIZ, "carrosseis", "flamme-diario", dia, h)
            alvo = [x for x in ja if local(x["agendado_para"]).strftime("%H") == h[:2]]
            if not alvo:
                print(h, "não está programado"); continue
            did = alvo[0]["id"]
            det = api("GET", f"/api/demandas/{did}")
            for an in det.get("anexos", []):
                api("DELETE", f"/api/anexos/{an['id']}")
            for f in sorted(f for f in os.listdir(os.path.join(pasta, "jpg")) if f.endswith(".jpg")):
                api("POST", f"/api/demandas/{did}/anexos", arquivo=os.path.join(pasta, "jpg", f), nome=f)
            rot = json.load(open(os.path.join(pasta, "roteiro.json")))
            leg = open(os.path.join(pasta, "legenda.txt")).read()
            tit = f"Carrossel {dia[8:]}/{dia[5:7]} {h} · {rot['editoria']}: {limpa(rot['capa']['titulo'])[:90]}"
            api("PATCH", f"/api/demandas/{did}", {"legenda": leg, "titulo": tit, "pilar": rot["editoria"]})
            det = api("GET", f"/api/demandas/{did}")
            print(f"#{did} {h}: {len(det.get('anexos', []))} imagens novas, status {det.get('status')}")
        return
    if "--checar" in a:
        print(f"{dia}: {len(ja)} posts programados:", sorted(horas_ja))
        return
    base = os.path.join(RAIZ, "carrosseis", "flamme-diario", dia)
    for h in HORARIOS:
        pasta = os.path.join(base, h)
        if not os.path.isdir(pasta):
            print(h, "sem pasta, pulando"); continue
        if h[:2] in horas_ja:
            print(h, "já programado, pulando"); continue
        rot = json.load(open(os.path.join(pasta, "roteiro.json")))
        jpgs = sorted(f for f in os.listdir(os.path.join(pasta, "jpg")) if f.endswith(".jpg"))
        leg = open(os.path.join(pasta, "legenda.txt")).read() if os.path.exists(os.path.join(pasta, "legenda.txt")) else ""
        titulo = f"Carrossel {dia[8:]}/{dia[5:7]} {h} · {rot['editoria']}: {limpa(rot['capa']['titulo'])[:90]}"
        hora = datetime.fromisoformat(dia).replace(hour=int(h[:2]), tzinfo=TZ)
        d = api("POST", "/api/demandas", {"cliente_id": CLIENTE, "titulo": titulo, "tipo": "post", "responsavel_id": None,
                                           "prazo": dia, "descricao": "Gerado automaticamente (rotina diária Flamme).",
                                           "pilar": rot["editoria"]})
        did = d["id"]
        for f in jpgs:
            api("POST", f"/api/demandas/{did}/anexos", arquivo=os.path.join(pasta, "jpg", f), nome=f)
        api("PATCH", f"/api/demandas/{did}", {"legenda": leg, "redes": ["instagram"]})
        g = api("POST", f"/api/demandas/{did}/agendar",
                {"agendado_para": hora.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), "publicar_auto": True})
        print(f"#{did} {h} {len(jpgs)} imagens -> {g}")
    for x in sorted(do_dia(dia), key=lambda x: x["agendado_para"]):
        print("confere:", x["id"], x["status"], local(x["agendado_para"]).strftime("%Hh"), x.get("n_anexos"), "imgs |", x["titulo"][:70])


if __name__ == "__main__":
    main()
