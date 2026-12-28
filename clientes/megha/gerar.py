#!/usr/bin/env python3
"""Gera os 5 stories diários da Megha Veículos a partir de um JSON de textos.

Uso:
  python3 clientes/megha/gerar.py clientes/megha/dias/AAAA-MM-DD.json

Saída em carrosseis/megha-diario/AAAA-MM-DD/: stories.html, slide-0N.png, jpg/story-0N.jpg
e checagem.json (texto vazando ou encostando). Layouts = os 5 aprovados pela cliente.

Formato do JSON (texto aceita <br> e <b>…</b> para destaque vermelho):
{
  "data": "2026-12-30",
  "stories": [
    {"layout": "manchete", "kicker": "Bom dia!", "titulo": "...", "texto": "...", "botao": "Chama no WhatsApp"},
    {"layout": "lista", "titulo": "...", "itens": ["...", "...", "..."], "botao": "Faça sua simulação"},
    {"layout": "whatsapp", "titulo": "...", "subtitulo": "Atendimento no WhatsApp", "texto": "..."},
    {"layout": "empilhado", "palavras": ["Hatch", "Compacto", "Aventureiro"], "frase": "...", "texto": "..."},
    {"layout": "destaque", "grande": "20<span>27</span>", "titulo": "<span class='hl'>...</span> ...",
     "riscados": ["...", "..."], "final": "...", "chamada": "..."}
  ]
}
O 1º story é sempre o bom dia (layout manchete). A ordem dos outros pode variar.
"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
CSS = open(os.path.join(AQUI, "modelo.css")).read()
WA = open(os.path.join(AQUI, "whatsapp.svg")).read()

EXTRA = """
  .box{position:absolute;left:var(--px);right:var(--px)}
  .box .t,.box .s{position:static;left:auto;right:auto}
  .box .cta{position:static;transform:none;display:inline-flex}
  .box .list{position:static;margin-top:44px}
  .glowR{right:-760px;top:-600px}
"""

FIT = """
<script>
document.fonts.ready.then(()=>{
  document.querySelectorAll('[data-fit]').forEach(el=>{
    const max=+el.dataset.fit; let fs=parseFloat(getComputedStyle(el).fontSize);
    while((el.scrollHeight>max||el.scrollWidth>el.clientWidth+2)&&fs>30){fs-=2;el.style.fontSize=fs+'px';}
  });
  document.body.dataset.pronto='1';
});
</script>
"""

LOGO = '<img class="logo" src="img/logo-white.png" alt="Megha Veículos">'
FUNDO = '<div class="glow"{st}></div>\n  <div class="wm">MEGHA</div>\n  ' + LOGO


def manchete(d):
    k = d.get("kicker", "Bom dia!")
    return f"""<section class="slide s1">
  {FUNDO.format(st=' style="right:-760px;top:-600px"')}
  <div class="box" style="top:600px">
    <div style="font-weight:600;font-size:40px;letter-spacing:-.01em;color:rgba(255,255,255,.85)">{k}</div>
    <div class="t" data-fit="470" style="font-size:100px;line-height:1.02;text-align:left;margin-top:14px;max-height:none">{d['titulo']}</div>
    <div class="s" style="text-align:left;margin-top:40px">{d.get('texto','')}</div>
    <div style="margin-top:60px"><span class="cta">{WA}{d.get('botao','Chama no WhatsApp')}</span></div>
  </div>
</section>"""


def lista(d):
    itens = "".join(f'<div class="it"><i></i>{x}</div>' for x in d["itens"][:3])
    return f"""<section class="slide s3">
  {FUNDO.format(st='')}
  <div class="box" style="top:560px">
    <div class="t" data-fit="340" style="font-size:96px;line-height:1.02;text-align:left">{d['titulo']}</div>
    <div class="list">{itens}</div>
    <div style="margin-top:56px"><span class="cta">{WA}{d.get('botao','Faça sua simulação')}</span></div>
  </div>
</section>"""


def whatsapp(d):
    return f"""<section class="slide s4">
  {FUNDO.format(st='')}
  <div class="box" style="top:520px"><div class="t" data-fit="240" style="font-size:68px">{d['titulo']}</div></div>
  <div class="wa">{WA}</div>
  <div class="box" style="top:1300px">
    <div class="t" style="font-size:44px">{d.get('subtitulo','Atendimento no WhatsApp')}</div>
    <div class="s" style="margin-top:18px">{d.get('texto','')}</div>
  </div>
</section>"""


def empilhado(d):
    pal = "<br>".join(f"{p}<b>.</b>" for p in d["palavras"][:3])
    return f"""<section class="slide s5">
  {FUNDO.format(st=' style="left:auto;margin-left:0;right:-800px;top:200px"')}
  <div class="box" style="top:560px">
    <div class="stack" data-fit="420" style="position:static">{pal}</div>
    <div class="t" style="font-size:64px;text-align:left;margin-top:40px">{d['frase']}</div>
    <div class="s" style="text-align:left;margin-top:30px">{d.get('texto','')}</div>
  </div>
</section>"""


def destaque(d):
    risc = "<br>".join(f"<s>{x}</s>" for x in d.get("riscados", [])[:3])
    fim = f"<br><b>{d['final']}</b>" if d.get("final") else ""
    return f"""<section class="slide mt">
  <div class="media"><img src="img/onix-painel2.jpg" alt=""></div>
  <div class="bar"></div>
  <div class="head">
    <div class="yr" data-fit="260">{d['grande']}</div>
    <div class="h">{d['titulo']}</div>
  </div>
  <div class="lista">{risc}{fim}</div>
  <div class="ask">{d.get('chamada','Chama a Megha no WhatsApp.')}</div>
  <img class="lg" src="img/logo-white.png" alt="Megha Veículos">
</section>"""


LAYOUTS = dict(manchete=manchete, lista=lista, whatsapp=whatsapp, empilhado=empilhado, destaque=destaque)


def main(arq):
    cfg = json.load(open(arq))
    dia = cfg["data"]
    out = os.path.join(RAIZ, "carrosseis", "megha-diario", dia)
    os.makedirs(os.path.join(out, "jpg"), exist_ok=True)
    img = os.path.join(out, "img")
    if not os.path.exists(img):
        os.symlink(os.path.join(AQUI, "img"), img)
    secs = "\n\n".join(LAYOUTS[s["layout"]](s) for s in cfg["stories"])
    html = f"""<!doctype html>
<!-- Megha Veículos · stories do dia {dia} (gerado por clientes/megha/gerar.py) -->
<html lang="pt-BR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA}</style></head>
<body data-size="1080x1920">
{secs}
{FIT}
</body></html>"""
    h = os.path.join(out, "stories.html")
    open(h, "w").write(html)
    subprocess.run(["node", os.path.join(RAIZ, ".claude/skills/editor-carrossel/scripts/render.mjs"), h], check=True,
                   stdout=subprocess.DEVNULL)
    # checagem: nenhum texto pode passar de y=1660 nem sair pelas laterais
    chk = subprocess.run(["node", "-e", r"""
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1400}});
await p.goto('file://'+process.argv[1],{waitUntil:'networkidle'});await p.waitForFunction(()=>document.body.dataset.pronto==='1');
const r=await p.$$eval('section.slide',ss=>ss.map((s,i)=>{const R=s.getBoundingClientRect();const bad=[];
s.querySelectorAll('.t,.s,.it,.cta,.stack,.h,.lista,.ask,.yr').forEach(e=>{const b=e.getBoundingClientRect();
if(b.bottom-R.top>1660||b.left-R.left<60||R.right-b.right<20)bad.push((e.className||'')+':'+e.textContent.trim().slice(0,30))});return{story:i+1,problemas:bad}}));
console.log(JSON.stringify(r));await b.close()})()""", h], capture_output=True, text=True, cwd=RAIZ)
    open(os.path.join(out, "checagem.json"), "w").write(chk.stdout or chk.stderr)
    from PIL import Image
    n = len(cfg["stories"])
    for i in range(1, n + 1):
        Image.open(os.path.join(out, f"slide-0{i}.png")).convert("RGB").save(os.path.join(out, "jpg", f"story-0{i}.jpg"), quality=92)
    # folha de contato para revisão visual
    ims = [Image.open(os.path.join(out, f"slide-0{i}.png")).convert("RGB").resize((432, 768)) for i in range(1, n + 1)]
    folha = Image.new("RGB", (442 * n, 768), "#333")
    for i, im in enumerate(ims):
        folha.paste(im, (i * 442, 0))
    folha.save(os.path.join(out, "folha.jpg"), quality=85)
    json.dump(cfg, open(os.path.join(out, "textos.json"), "w"), ensure_ascii=False, indent=1)
    print("OK", out)
    print("checagem:", chk.stdout.strip() or chk.stderr.strip())


if __name__ == "__main__":
    main(sys.argv[1])
