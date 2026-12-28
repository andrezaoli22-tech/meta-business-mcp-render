#!/usr/bin/env python3
"""Sobe os stories do dia na plataforma da Flamme e programa no Instagram da Megha.

Uso:
  python3 clientes/megha/publicar.py AAAA-MM-DD            # programa 08h, 09h, 10h... (Brasília)
  python3 clientes/megha/publicar.py AAAA-MM-DD --checar   # só diz se o dia já tem stories programados
  python3 clientes/megha/publicar.py --historico 21        # textos dos últimos 21 dias (para não repetir)

Lê carrosseis/megha-diario/AAAA-MM-DD/jpg/story-0N.jpg e textos.json.
Não duplica: se o dia já tiver stories da Megha agendados, não faz nada.
"""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

B = "https://plataforma-flamme.andrezaoli.workers.dev"
CLIENTE = 6  # MEGHA VEÍCULOS (@meghaveiculos)
TZ = ZoneInfo("America/Sao_Paulo")
HORA_INICIAL = 8
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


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


def do_dia(dia):
    out = []
    for x in demandas():
        ag = x.get("agendado_para")
        if x.get("tipo") == "story" and ag:
            local = datetime.fromisoformat(ag.replace("Z", "+00:00")).astimezone(TZ).date().isoformat()
            if local == dia:
                out.append(x)
    return out


def historico(dias):
    lim = datetime.now(timezone.utc) - timedelta(days=dias)
    for x in sorted(demandas(), key=lambda x: x.get("agendado_para") or ""):
        ag = x.get("agendado_para")
        if x.get("tipo") == "story" and ag and datetime.fromisoformat(ag.replace("Z", "+00:00")) >= lim:
            print(ag[:16], "|", x.get("titulo"), "|", (x.get("descricao") or "").replace("\n", " ")[:400])


def main():
    a = sys.argv[1:]
    if a and a[0] == "--historico":
        return historico(int(a[1]) if len(a) > 1 else 21)
    dia = a[0]
    ja = do_dia(dia)
    if "--checar" in a:
        print(f"{dia}: {len(ja)} stories já programados")
        return
    if ja:
        print(f"{dia} já tem {len(ja)} stories programados (#{', #'.join(str(x['id']) for x in ja)}). Nada feito.")
        return
    pasta = os.path.join(RAIZ, "carrosseis", "megha-diario", dia)
    cfg = json.load(open(os.path.join(pasta, "textos.json")))
    for i, s in enumerate(cfg["stories"], 1):
        hora = datetime.fromisoformat(dia).replace(hour=HORA_INICIAL + i - 1, tzinfo=TZ)
        resumo = s.get("titulo") or s.get("frase") or " ".join(s.get("palavras", []))
        resumo = resumo.replace("<br>", " ").replace("<b>", "").replace("</b>", "")
        import re
        resumo = re.sub(r"<[^>]+>", "", resumo)[:80]
        d = api("POST", "/api/demandas", {
            "cliente_id": CLIENTE, "titulo": f"Story {dia[8:]}/{dia[5:7]} {hora:%Hh}: {resumo}", "tipo": "story",
            "responsavel_id": None, "prazo": dia,
            "descricao": "Gerado automaticamente. Textos: " + json.dumps(s, ensure_ascii=False)})
        did = d["id"]
        api("POST", f"/api/demandas/{did}/anexos", arquivo=os.path.join(pasta, "jpg", f"story-0{i}.jpg"), nome=f"story-0{i}.jpg")
        g = api("POST", f"/api/demandas/{did}/agendar",
                {"agendado_para": hora.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), "publicar_auto": True})
        print(f"#{did} {hora:%d/%m %Hh} {resumo} -> {g}")
    print("Confere:", [(x["id"], x["status"], x["agendado_para"]) for x in do_dia(dia)])


if __name__ == "__main__":
    main()
