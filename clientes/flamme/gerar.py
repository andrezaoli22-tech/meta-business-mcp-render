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
Capa + até 4 slides + fim = no máximo 6.
Layouts internos: fundo, foto-topo, duas (imgs:[a,b]), foto-meio, foto-baixo, passos (itens:[{img,titulo,texto}]x3), texto (com numero opcional).
Capa: estilo foto | cartao | topo. Foto horizontal nunca é cortada: na capa e no "fundo" ela vai inteira no alto
(altura proporcional); em foto-topo, duas, foto-meio, foto-baixo e passos a moldura segue a proporção da foto. texto pode ser string ou lista de parágrafos.
"""
import html as H, json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
CFG = json.load(open(os.path.join(AQUI, "config.json")))
HANDLE = CFG["handle"]

CSS = """
:root{--terra:#912F12;--terraTxt:#CF5A30;--bg:#0E0E0E;--px:64px}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#222;font-family:'Inter Tight',sans-serif;color:#fff}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--bg);margin:0 auto 40px}
em{font-style:normal;color:var(--terraTxt)}
img{display:block}
.top{position:absolute;top:40px;left:var(--px);right:var(--px);display:flex;justify-content:space-between;
  font-size:21px;font-weight:600;letter-spacing:-.01em;color:rgba(255,255,255,.92);z-index:5;text-shadow:0 1px 8px rgba(0,0,0,.35)}
.top .pg{font-weight:500;color:rgba(255,255,255,.7)}
.bg{position:absolute;inset:0}
.bg img{width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,14,.55) 0%,rgba(14,14,14,0) 16%,rgba(14,14,14,0) 40%,rgba(14,14,14,.86) 62%,#0E0E0E 84%)}
.tag{display:inline-block;background:var(--terra);color:#fff;font-weight:600;font-size:25px;letter-spacing:-.01em;padding:11px 24px 12px;border-radius:40px}
h1,h2{font-weight:800;letter-spacing:-.045em;line-height:1.03}
.capa .txt{position:absolute;left:var(--px);right:var(--px);bottom:148px}
.capa h1{font-size:64px;margin-top:24px}
.assin{position:absolute;left:var(--px);bottom:62px;display:flex;align-items:center;gap:14px;font-size:24px;font-weight:600}
.assin img{width:46px;height:46px}
.card{position:absolute;left:44px;right:44px;bottom:52px;background:#151515;border-radius:26px;padding:48px 50px 28px}
.card h1{font-size:58px}
.card .foot{margin-top:32px;padding-top:20px;border-top:1px solid rgba(255,255,255,.18);display:flex;justify-content:space-between;font-size:22px;font-weight:600}
.card .foot b{color:var(--terraTxt);letter-spacing:.12em;text-transform:uppercase;font-size:20px}
.cartao .shade{background:linear-gradient(180deg,rgba(14,14,14,.5) 0%,rgba(14,14,14,0) 20%,rgba(14,14,14,0) 50%,rgba(14,14,14,.6) 100%)}
.topo .bg{top:0;bottom:auto;height:800px}
.topo .bg:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,14,.45) 0%,rgba(14,14,14,0) 13%,rgba(14,14,14,0) 88%,#0E0E0E 100%)}
.cred{position:absolute;right:var(--px);bottom:22px;font-size:15px;color:rgba(255,255,255,.5);font-weight:500;z-index:6}
/* internos */
.in h2{font-size:62px}
.in p{font-weight:500;font-size:38px;line-height:1.3;letter-spacing:-.015em;color:rgba(255,255,255,.78);margin-top:22px}
.in p+p{margin-top:18px}
.in p b{color:#fff;font-weight:700}
.full{position:absolute;inset:0}
.full img{width:100%;height:100%;object-fit:cover}
.full:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,14,.5) 0%,rgba(14,14,14,0) 14%,rgba(14,14,14,0) 38%,rgba(14,14,14,.82) 60%,rgba(14,14,14,.96) 100%)}
.fundo .txt{position:absolute;left:var(--px);right:var(--px);bottom:84px}
.fundo p{color:rgba(255,255,255,.88)}
.ft .ph{position:absolute;left:0;right:0;top:0;height:760px;overflow:hidden}
.ft .ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,14,.45) 0%,rgba(14,14,14,0) 13%,rgba(14,14,14,0) 88%,#0E0E0E 100%)}
.ft .ph img{width:100%;height:100%;object-fit:cover}
.ft .txt{position:absolute;left:var(--px);right:var(--px);top:790px}
.box{position:absolute;left:var(--px);right:var(--px);top:118px}
.duas .row{display:flex;gap:16px;margin-top:44px;align-items:flex-start}
.duas .row div{flex:1}
.duas .row img{width:100%;height:auto;max-height:700px;object-fit:contain}
.meio .ph{margin-top:44px}
.meio .ph img{width:100%;height:auto;max-height:680px;object-fit:contain}
.meio hr{border:0;border-top:2px solid rgba(255,255,255,.85);margin:36px 0 0}
.baixo .box{bottom:0;display:flex;flex-direction:column}
.baixo .ph{margin:auto calc(-1 * var(--px)) 0;padding-top:40px}
.baixo .ph img{width:100%;height:auto;max-height:760px;object-fit:contain}
.passos .it{display:flex;gap:40px;align-items:center;margin-top:40px}
.passos .it:first-of-type{margin-top:44px}
.passos .th{width:380px;height:300px;flex:none;position:relative;overflow:hidden;background:#1d1d1d}
.passos .th img{width:100%;height:100%;object-fit:contain}
.passos .th span{position:absolute;left:0;top:0;background:var(--terra);font-weight:800;font-size:34px;width:56px;height:56px;display:flex;align-items:center;justify-content:center}
.passos .it h3{font-size:44px;font-weight:700;letter-spacing:-.035em}
.passos .it p{font-size:33px;margin-top:10px}
.st .box{top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
.st h2{font-size:84px}
.st p{font-size:44px;margin-top:38px}
.st .num{font-weight:800;font-size:220px;line-height:.9;letter-spacing:-.06em;color:var(--terraTxt);margin-bottom:24px}
.fim{background:var(--terra)}
.fim .box{top:50%;transform:translateY(-50%)}
.fim .ic{width:120px;margin-bottom:50px}
.fim h2{font-size:76px;line-height:1.0}
.fim h2 em{color:#fff;text-decoration:underline;text-decoration-thickness:6px;text-underline-offset:10px}
.fim p{font-weight:500;font-size:34px;line-height:1.3;margin-top:34px;color:rgba(255,255,255,.9)}
.fim .nome{position:absolute;left:var(--px);bottom:70px;width:230px}
"""

FIT = """<script>
document.fonts.ready.then(()=>{
 const H=1350;
 document.querySelectorAll('section.slide').forEach(s=>{
  const lim=+(s.dataset.lim||1290); const hs=[...s.querySelectorAll('h1,h2,h3,p')];
  const bot=()=>Math.max(...[...s.querySelectorAll('.txt *,.box *')].map(e=>e.getBoundingClientRect().bottom-s.getBoundingClientRect().top),0);
  let k=0; while(bot()>lim&&k<30){hs.forEach(e=>{const f=parseFloat(getComputedStyle(e).fontSize);e.style.fontSize=(f*0.96)+'px'});k++;}
 });
 document.body.dataset.pronto='1';});
</script>"""


PASTA = "."


def ar(src):
    """largura/altura da imagem (1 = quadrada, >1 = horizontal)."""
    from PIL import Image
    w, h = Image.open(os.path.join(PASTA, src)).size
    return w / h


def top(i, n):
    return f'<div class="top"><span>flamme. · {HANDLE}</span><span class="pg">{i}/{n}</span></div>'


def im(src, foco="50% 50%"):
    return f'<img src="{src}" style="object-position:{foco}" alt="">'


def paras(s):
    t = s.get("texto")
    if t is None:
        return ""
    if isinstance(t, str):
        t = [t]
    return "".join(f"<p>{x}</p>" for x in t)


def capa(c, ed, n, cred):
    img = f'<div class="bg">{im(c["img"], c.get("foco","50% 50%"))}</div>' if c.get("img") else ""
    est = c.get("estilo", "foto")
    if c.get("img") and est != "cartao" and ar(c["img"]) > 0.9:
        # foto horizontal: mostra inteira no alto, sem cortar
        hh = round(1080 / ar(c["img"]))
        img = f'<div class="bg" style="height:{hh}px">{im(c["img"])}</div>'
        est = "topo"
    if est == "cartao":
        return f"""<section class="slide capa cartao">{img}<div class="shade"></div>{top(1,n)}
  <div class="card"><h1>{c['titulo']}</h1><div class="foot"><span>{HANDLE}</span><b>{ed}</b></div></div>
  <div class="cred" style="bottom:18px">{cred}</div></section>"""
    extra = " topo" if est == "topo" else ""
    sh = "" if est == "topo" else '<div class="shade"></div>'
    return f"""<section class="slide capa{extra}">{img}{sh}{top(1,n)}
  <div class="txt"><span class="tag">{ed}</span><h1>{c['titulo']}</h1></div>
  <div class="assin"><img src="img/icone-white.png" alt="">{HANDLE}</div>
  <div class="cred">{cred}</div></section>"""


def interno(s, i, n, ed):
    L = s.get("layout") or ("fundo" if s.get("img") else "texto")
    if L == "fundo" and ar(s["img"]) > 0.9:
        L = "foto-topo"  # horizontal não ocupa a tela toda sem cortar
    t = top(i, n)
    h = f"<h2>{s['titulo']}</h2>"
    if L == "fundo":
        return f"""<section class="slide in fundo"><div class="full">{im(s['img'], s.get('foco','50% 50%'))}</div>{t}
  <div class="txt">{h}{paras(s)}</div></section>"""
    if L == "foto-topo":
        hh = min(round(1080 / ar(s["img"])), 820)
        return f"""<section class="slide in ft">{t}<div class="ph" style="height:{hh}px">{im(s['img'], s.get('foco','50% 50%'))}</div>
  <div class="txt" style="top:{hh + 34}px">{h}{paras(s)}</div></section>"""
    if L == "duas":
        a, b = s["imgs"][:2]
        return f"""<section class="slide in duas">{t}<div class="box">{h}
  <div class="row"><div>{im(a)}</div><div>{im(b)}</div></div>{paras(s)}</div></section>"""
    if L == "foto-meio":
        return f"""<section class="slide in meio">{t}<div class="box">{h}
  <div class="ph">{im(s['img'], s.get('foco','50% 50%'))}</div><hr>{paras(s)}</div></section>"""
    if L == "foto-baixo":
        return f"""<section class="slide in baixo" data-lim="99999">{t}<div class="box">{h}{paras(s)}
  <div class="ph">{im(s['img'], s.get('foco','50% 50%'))}</div></div></section>"""
    if L == "passos":
        its = "".join(f"""<div class="it"><div class="th" style="height:{min(round(380 / ar(x['img'])), 300) if x.get('img') else 300}px">{im(x['img'], x.get('foco','50% 50%')) if x.get('img') else ''}<span>{k+1}</span></div>
      <div><h3>{x['titulo']}</h3><p>{x['texto']}</p></div></div>""" for k, x in enumerate(s["itens"][:3]))
        return f"""<section class="slide in passos">{t}<div class="box">{h}{its}</div></section>"""
    num = f'<div class="num">{s["numero"]}</div>' if s.get("numero") else ""
    return f"""<section class="slide in st">{t}<div class="box">{num}{h}{paras(s)}</div></section>"""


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
    global PASTA
    PASTA = pasta
    ss = cfg.get("slides", [])[:4]
    n = len(ss) + 2
    partes = [capa(cfg["capa"], ed, n, cfg.get("credito", ""))]
    partes += [interno(s, i + 2, n, ed) for i, s in enumerate(ss)]
    partes.append(fim(cfg.get("fim") or CFG["fim"], n))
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
