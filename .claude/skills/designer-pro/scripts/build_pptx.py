#!/usr/bin/env python3
"""Monta .pptx editável(is) a partir de export/layout.json (gerado por extract_layout.mjs).

Cada peça vira um slide com as camadas na ordem de pintura do HTML:
blocos de cor (retângulos com raio, opacidade e contorno), figuras (fotos/efeitos trocáveis)
e caixas de texto editáveis com trechos formatados.
Peças de tamanhos diferentes geram um PPTX por tamanho (nome-1080x1350.pptx, nome-1080x1920.pptx…),
porque um arquivo PPTX tem um único tamanho de slide.

Abre no Canva (Criar design → Importar arquivo), Google Slides, PowerPoint e Keynote.
Uso: python3 build_pptx.py caminho/export/layout.json saida.pptx
"""
import json, os, re, sys
from collections import OrderedDict
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn

PX = 9525  # EMU por pixel CSS (96 dpi)


def E(v):
    return Emu(int(round(v * PX)))


def rgba(c):
    n = [float(x) for x in re.findall(r"[\d.]+", c or "rgba(0,0,0,0)")]
    return (int(n[0]), int(n[1]), int(n[2]), n[3] if len(n) > 3 else 1.0)


def alpha(shape, a):
    if a >= 0.999:
        return
    srgb = shape.fill._xPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
    srgb.append(srgb.makeelement(qn("a:alpha"), {"val": str(int(a * 100000))}))


def bloco(slide, it):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if it.get("radius") else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(kind, E(it["x"]), E(it["y"]), E(max(it["w"], 0.5)), E(max(it["h"], 0.5)))
    r, g, b, a = rgba(it["cor"])
    a *= it.get("opacidade", 1)
    if a <= 0.001:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = RGBColor(r, g, b); alpha(s, a)
    if it.get("borda"):
        br, bg, bb, _ = rgba(it["borda"]["cor"])
        s.line.color.rgb = RGBColor(br, bg, bb); s.line.width = Pt(it["borda"]["w"] * 0.75)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if it.get("radius"):
        s.adjustments[0] = min(0.5, it["radius"] / max(1, min(it["w"], it["h"])))
    s.name = "Linha" if min(it["w"], it["h"]) <= 6 else "Bloco de cor"
    if s.has_text_frame:
        s.text_frame.text = ""


def texto(slide, it):
    pad = 4  # folga: fontes substitutas costumam ser um pouco mais largas
    size0 = max((r.get("size", 0) for r in it["runs"] if not r.get("br")), default=16)
    x, w = it["x"] - pad, it["w"] + pad * 2
    if it.get("linhas", 1) == 1:  # uma linha: espaço extra do lado oposto ao alinhamento para não quebrar
        extra = max(40, w * 0.25)
        if it["align"] == "right":
            x -= extra
        elif it["align"] == "center":
            x -= extra / 2
        w += extra
    lh_px = size0 * it["lineHeight"]
    # o navegador centraliza o texto na entrelinha; compensa a meia-entrelinha
    area = it.get("areaLinha") or size0 * 1.2
    if lh_px < area:  # entrelinha apertada: PowerPoint/Canva sobem a 1ª linha → desce a caixa
        y = it["y"] + (area - lh_px) * 0.9
    else:  # entrelinha folgada: o navegador põe meia-entrelinha acima
        y = it["y"] - (lh_px - area) / 2
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(it["h"] + 4))
    tb.name = "Texto " + it.get("nome", "")
    tf = tb.text_frame
    tf.word_wrap = it.get("linhas", 1) > 1  # 1 linha nunca quebra, mesmo com fonte substituta
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = E(pad); tf.margin_right = E(pad); tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    al = {"right": PP_ALIGN.RIGHT, "center": PP_ALIGN.CENTER}.get(it["align"], PP_ALIGN.LEFT)
    p = tf.paragraphs[0]; p.alignment = al; p.line_spacing = Pt(lh_px * 0.75)
    for run in it["runs"]:
        if run.get("br"):
            p = tf.add_paragraph(); p.alignment = al; p.line_spacing = Pt(lh_px * 0.75)
            continue
        t = run["text"]
        if not p.runs:
            t = t.lstrip()
        if not t:
            continue
        if run.get("upper"):
            t = t.upper()
        rr = p.add_run(); rr.text = t
        f = rr.font
        f.name = run["font"]; f.size = Pt(run["size"] * 0.75)
        f.bold = run["weight"] >= 600; f.italic = bool(run.get("italic")); f.underline = bool(run.get("underline"))
        cr, cg, cb, ca = rgba(run["color"])
        f.color.rgb = RGBColor(cr, cg, cb)
        rPr = rr._r.get_or_add_rPr()
        if run.get("spacing"):
            rPr.set("spc", str(int(run["spacing"] * 0.75 * 100)))
        a = ca * it.get("opacidade", 1)
        if a < 0.999:
            srgb = rPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
            srgb.append(srgb.makeelement(qn("a:alpha"), {"val": str(int(a * 100000))}))
        if run.get("hl"):  # marca-texto
            hr, hg, hb, _ = rgba(run["hl"])
            h = rPr.makeelement(qn("a:highlight"), {})
            h.append(h.makeelement(qn("a:srgbClr"), {"val": "%02X%02X%02X" % (hr, hg, hb)}))
            rPr.append(h)


def monta(pecas, base, dst):
    prs = Presentation()
    prs.slide_width, prs.slide_height = E(pecas[0]["w"]), E(pecas[0]["h"])
    for pc in pecas:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        r, g, b, a = rgba(pc["bg"])
        if a > 0:
            slide.background.fill.solid(); slide.background.fill.fore_color.rgb = RGBColor(r, g, b)
        for it in pc["items"]:
            if it["tipo"] == "bloco":
                bloco(slide, it)
            elif it["tipo"] == "fig":
                pic = slide.shapes.add_picture(os.path.join(base, it["arquivo"]), E(it["x"]), E(it["y"]), E(it["w"]), E(it["h"]))
                pic.name = it.get("nome", "Imagem")
            elif it["tipo"] == "texto":
                texto(slide, it)
    prs.save(dst)
    return dst


def main(src, dst):
    data = json.load(open(src))
    base = os.path.dirname(src)
    grupos = OrderedDict()
    for pc in data["pecas"]:
        grupos.setdefault(f"{pc['w']}x{pc['h']}", []).append(pc)
    saidas = []
    for tam, pecas in grupos.items():
        alvo = dst if len(grupos) == 1 else re.sub(r"\.pptx$", f"-{tam}.pptx", dst)
        saidas.append(monta(pecas, base, alvo))
        print(f"PPTX salvo em {alvo} ({len(pecas)} slide(s) {tam})")
    fontes = sorted({r["font"] for pc in data["pecas"] for it in pc["items"] if it["tipo"] == "texto" for r in it["runs"] if not r.get("br")})
    print("fontes usadas (instale/escolha as mesmas no Canva se ele trocar):", ", ".join(fontes))
    return saidas


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
