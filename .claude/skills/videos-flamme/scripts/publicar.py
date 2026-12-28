"""Cria a demanda, anexa o MP4 e agenda como Reels de teste na Plataforma Flamme (cliente Flamme).
Uso: python3 publicar.py videos/<slug> <AAAA-MM-DDTHH:MM-03:00>"""
import json, pathlib, subprocess, sys
B = "https://plataforma-flamme.andrezaoli.workers.dev"
pasta = pathlib.Path(sys.argv[1]); quando = sys.argv[2]
rot = json.loads((pasta/"roteiro.json").read_text()); mp4 = pasta/"saida"/f"{pasta.name}.mp4"

def api(metodo, rota, corpo=None, arquivo=None):
    cmd = ["curl", "-sS", "--fail-with-body", "-X", metodo, "-H", "Authorization: Bearer proxy", B + rota]
    if arquivo: cmd += ["-H", "content-type: video/mp4", "-H", f"x-nome: {arquivo.name}", "--data-binary", f"@{arquivo}"]
    elif corpo is not None: cmd += ["-H", "content-type: application/json", "--data", json.dumps(corpo, ensure_ascii=False)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(f"ERRO {metodo} {rota}: {r.stdout[:400]} {r.stderr[:200]}")
    return json.loads(r.stdout or "{}")

flamme = next(c for c in api("GET", "/api/clientes") if c["slug"] == "flamme")
titulo = f"Reels teste {quando[8:10]}/{quando[5:7]} {quando[11:13]}h{quando[14:16]} · {rot['titulo']}"
if any(d["titulo"].endswith(rot["titulo"]) for d in api("GET", f"/api/demandas?cliente={flamme['id']}")):
    sys.exit(f"já existe demanda para: {rot['titulo']}")
d = api("POST", "/api/demandas", {"cliente_id": flamme["id"], "titulo": titulo, "tipo": "reels", "status": "producao",
    "legenda": rot["legenda"], "redes": ["instagram"], "ig_teste": True, "ig_teste_modo": "manual"})["id"]
api("POST", f"/api/demandas/{d}/anexos", arquivo=mp4)
api("POST", f"/api/demandas/{d}/status", {"status": "aprovado"})
api("POST", f"/api/demandas/{d}/agendar", {"agendado_para": quando, "publicar_auto": True})
x = api("GET", f"/api/demandas/{d}")
print(d, x["status"], x["agendado_para"], "teste" if x["ig_teste"] else "NORMAL", x["ig_teste_modo"], len(x["anexos"]), "anexo |", x["titulo"])
