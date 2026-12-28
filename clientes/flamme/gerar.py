#!/usr/bin/env python3
"""Gera um carrossel da Flamme (formato manchete, 1080x1350) a partir de um JSON.

Uso:
  python3 clientes/flamme/gerar.py carrosseis/flamme-diario/AAAA-MM-DD/HHh/roteiro.json

O JSON fica na pasta do carrossel; imagens referenciadas por caminho relativo a essa pasta.
Saída na mesma pasta: stories.html, slide-0N.png, jpg/slide-0N.jpg, folha.jpg, checagem.json.

Formato (texto aceita <br> e <em>…</em> para a ênfase terracota):
{
  "editoria": "Análise de marca",
  "credito": "Imagens: Reprodução/Burger King · Fonte: Meio & Mensagem",
  "capa": {"estilo": "foto" | "cartao", "img": "img/capa.jpg", "foco": "50% 30%",
           "titulo": "Fato em branco: <em>a curiosidade em terracota?</em>"},
  "slides": [
    {"titulo": "...", "texto": "...", "img": "img/2.jpg", "foco": "50% 50%"},   # img opcional
    {"titulo": "...", "texto": "..."},
    {"numero": "R$ 10", "titulo": "...", "texto": "..."}                       # destaque numérico
  ],
  "fim": {"titulo": "...", "texto": "..."},
  "legenda": "..."
}
Capa + até 8 slides + fim = no máximo 10.
"""
import html as H, json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
CFG = json.load(open(os.path.join(AQUI, "config.json")))
HANDLE = CFG["handle"]

CSS = """
:root{--terra:#912F12;--terraTxt:#C9532A;--bg:#0E0E0E;--px:72px}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#222;font-family:'Inter Tight',sans-serif;color:#fff}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--bg);margin:0 auto 40px}
em{font-style:normal;color:var(--terraTxt)}
.top{position:absolute;top:44px;left:var(--px);right:var(--px);display:flex;justify-content:space-between;
  font-size:22px;font-weight:600;letter-spacing:-.01em;color:rgba(255,255,255,.9);z-index:5}
.top .pg{font-weight:500;color:rgba(255,255,255,.6)}
.bg{position:absolute;inset:0}
.bg img{width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,14,.55) 0%,rgba(14,14,14,0) 18%,rgba(14,14,14,0) 38%,rgba(14,14,14,.88) 62%,#0E0E0E 82%)}
.tag{display:inline-block;background:var(--terra);color:#fff;font-weight:600;font-size:26px;letter-spacing:-.01em;
  padding:12px 26px 13px;border-radius:40px}
.capa .txt{position:absolute;left:var(--px);right:var(--px);bottom:150px}
.capa h1{font-weight:800;font-size:66px;line-height:1.02;letter-spacing:-.045em;margin-top:26px}
.assin{position:absolute;left:var(--px);bottom:66px;display:flex;align-items:center;gap:14px;font-size:24px;font-weight:600;letter-spacing:-.01em}
.assin img{width:46px;height:46px}
.card{position:absolute;left:48px;right:48px;bottom:56px;background:#141414;border-radius:26px;padding:50px 52px 30px}
.card h1{font-weight:800;font-size:60px;line-height:1.03;letter-spacing:-.045em}
.card .foot{margin-top:34px;padding-top:22px;border-top:1px solid rgba(255,255,255,.18);display:flex;justify-content:space-between;
  font-size:22px;font-weight:600}
.card .foot b{color:var(--terraTxt);letter-spacing:.12em;text-transform:uppercase;font-size:20px}
.cartao .shade{background:linear-gradient(180deg,rgba(14,14,14,.5) 0%,rgba(14,14,14,0) 20%,rgba(14,14,14,0) 50%,rgba(14,14,14,.6) 100%)}
.in .box{position:absolute;left:var(--px);right:var(--px);top:150px;bottom:120px;display:flex;flex-direction:column}
.in h2{font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.04em}
.in p{font-weight:500;font-size:36px;line-height:1.32;letter-spacing:-.015em;color:rgba(255,255,255,.86);margin-top:30px}
.in p b{color:#fff;font-weight:700}
.in .ph{margin-top:44px;flex:1;min-height:0;border-radius:22px;overflow:hidden}
.in .ph img{width:100%;height:100%;object-fit:cover}
.in .num{font-weight:800;font-size:200px;line-height:.9;letter-spacing:-.06em;color:var(--terraTxt);margin-bottom:30px}
.in.st .box{justify-content:center}
.in.st h2{font-size:72px}
.in.st p{font-size:40px;margin-top:36px}
.in.st p{line-height:1.35}
.in .rod{position:absolute;left:var(--px);right:var(--px);bottom:52px;display:flex;justify-content:space-between;
  font-size:21px;font-weight:600;color:rgba(255,255,255,.55)}
.fim{background:var(--terra)}
.fim .box{position:absolute;left:var(--px);right:var(--px);top:50%;transform:translateY(-50%)}
.fim .ic{width:120px;margin-bottom:50px}
.fim h2{font-weight:800;font-size:76px;line-height:1.0;letter-spacing:-.045em}
.fim h2 em{color:#fff;text-decoration:underline;text-decoration-thickness:6px;text-underline-offset:10px}
.fim p{font-weight:500;font-size:34px;line-height:1.3;margin-top:34px;color:rgba(255,255,255,.9)}
.fim .nome{position:absolute;left:var(--px);bottom:70px;width:230px}
.cred{position:absolute;right:var(--px);bottom:24px;font-size:15px;color:rgba(255,255,255,.45);font-weight:500;z-index:6}
"""

FIT = """<script>
document.fonts.ready.then(()=>{
 document.querySelectorAll('[data-max]').forEach(el=>{const max=+el.dataset.max;let fs=parseFloat(getComputedStyle(el).fontSize);
  while(el.getBoundingClientRect().height>max&&fs>30){fs-=2;el.style.fontSize=fs+'px';}});
 document.querySelectorAll('.in .box').forEach(b=>{let p=b.querySelector('p');if(!p)return;let fs=parseFloat(getComputedStyle(p).fontSize);
  while(b.scrollHeight>b.clientHeight+1&&fs>26){fs-=1;p.style.fontSize=fs+'px';}});
 document.body.dataset.pronto='1';});
</script>"""


def top(i, n):
    return f'<div class="top"><span>flamme. · {HANDLE}</span><span class="pg">{i}/{n}</span></div>'


def capa(c, ed, n, cred):
    img = f'<div class="bg"><img src="{c["img"]}" style="object-position:{c.get("foco","50% 50%")}"></div>' if c.get("img") else ""
    if c.get("estilo") == "cartao":
        return f"""<section class="slide capa cartao">{img}<div class="shade"></div>{top(1,n)}
  <div class="card"><h1 data-max="430">{c['titulo']}</h1>
  <div class="foot"><span>{HANDLE}</span><b>{ed}</b></div></div>
  <div class="cred" style="bottom:20px">{cred}</div></section>"""
    return f"""<section class="slide capa">{img}<div class="shade"></div>{top(1,n)}
  <div class="txt"><span class="tag">{ed}</span><h1 data-max="420">{c['titulo']}</h1></div>
  <div class="assin"><img src="img/icone-white.png" alt="">{HANDLE}</div>
  <div class="cred">{cred}</div></section>"""


def interno(s, i, n, ed):
    num = f'<div class="num">{s["numero"]}</div>' if s.get("numero") else ""
    ph = f'<div class="ph"><img src="{s["img"]}" style="object-position:{s.get("foco","50% 50%")}"></div>' if s.get("img") else ""
    st = "" if s.get("img") else " st"
    return f"""<section class="slide in{st}">{top(i,n)}
  <div class="box">{num}<h2>{s['titulo']}</h2>{f"<p>{s['texto']}</p>" if s.get('texto') else ''}{ph}</div>
  <div class="rod"><span>{ed}</span><span>arrasta →</span></div></section>"""


def fim(f, n):
    return f"""<section class="slide fim">{top(n,n)}
  <div class="box"><img class="ic" src="img/icone-white.png" alt=""><h2>{f['titulo']}</h2><p>{f.get('texto','')}</p></div>
  <img class="nome" src="img/nome-white.png" alt="flamme."></section>"""


def main(arq):
    arq = os.path.abspath(arq)
    pasta = os.path.dirname(arq)
    cfg = json.load(open(arq))
    os.makedirs(os.path.join(pasta, "jpg"), exist_ok=True)
    os.makedirs(os.path.join(pasta, "img"), exist_ok=True)
    for f in ("icone-white.png", "nome-white.png"):
        d = os.path.join(pasta, "img", f)
        if not os.path.exists(d):
            os.symlink(os.path.join(AQUI, "img", f), d)
    ed = cfg["editoria"]
    ss = cfg.get("slides", [])[:8]
    n = len(ss) + 2
    partes = [capa(cfg["capa"], ed, n, cfg.get("credito", ""))]
    partes += [interno(s, i + 2, n, ed) for i, s in enumerate(ss)]
    partes.append(fim(cfg["fim"], n))
    doc = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body data-size="1080x1350">
{chr(10).join(partes)}
{FIT}</body></html>"""
    h = os.path.join(pasta, "carrossel.html")
    open(h, "w").write(doc)
    subprocess.run(["node", os.path.join(RAIZ, ".claude/skills/editor-carrossel/scripts/render.mjs"), h], check=True,
                   stdout=subprocess.DEVNULL)
    from PIL import Image
    ims = []
    for i in range(1, n + 1):
        p = os.path.join(pasta, f"slide-{i:02d}.png")
        im = Image.open(p).convert("RGB")
        im.save(os.path.join(pasta, "jpg", f"slide-{i:02d}.jpg"), quality=92)
        ims.append(im.resize((360, 450)))
    folha = Image.new("RGB", (370 * min(n, 5), 460 * ((n + 4) // 5)), "#333")
    for i, im in enumerate(ims):
        folha.paste(im, ((i % 5) * 370, (i // 5) * 460))
    folha.save(os.path.join(pasta, "folha.jpg"), quality=85)
    if cfg.get("legenda"):
        open(os.path.join(pasta, "legenda.txt"), "w").write(cfg["legenda"])
    print("OK", pasta, n, "slides")


if __name__ == "__main__":
    main(sys.argv[1])
