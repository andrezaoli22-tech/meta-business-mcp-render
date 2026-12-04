#!/usr/bin/env python3
"""Análise forense de uma imagem de referência (o "raio-x" do designer).

Mede o que o olho estima: paleta exata com % de área, cor de fundo, luminância,
contraste entre as cores principais, proporção e formato mais próximo, margens
(onde o conteúdo começa e termina), distribuição de peso visual, densidade de
detalhe (minimalista x carregado), temperatura e saturação.

Gera numa pasta de saída:
  <nome>-analise.json   números para usar no CSS
  <nome>-paleta.png     amostras com HEX e %
  <nome>-grid.png       a referência com terços, margens detectadas, eixo central e grade de 8%
  <nome>-zoom-N.png     recortes 2x de cada quadrante (para ler detalhes finos: textura, serifas, bordas)

Uso: python3 analisar_referencia.py ref.jpg [ref2.png ...] [--out pasta] [--cores 8]
Só depende de Pillow e numpy.
"""
import argparse, colorsys, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FORMATOS = {
    "Instagram feed retrato 4:5": (1080, 1350), "Instagram/feed quadrado 1:1": (1080, 1080),
    "Story/Reels/TikTok 9:16": (1080, 1920), "Instagram grade do perfil 3:4": (1080, 1440),
    "Apresentação 16:9": (1920, 1080), "Thumbnail YouTube 16:9": (1280, 720),
    "LinkedIn/Facebook link 1.91:1": (1200, 628), "A4 retrato": (2480, 3508), "A4 paisagem": (3508, 2480),
    "Pinterest 2:3": (1000, 1500), "Banner site 3:1": (1500, 500),
}


def fonte(sz):
    for p in ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def hexa(c):
    return "#{:02X}{:02X}{:02X}".format(*[int(round(v)) for v in c])


def lum(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contraste(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def nome_cor(c):
    r, g, b = [v / 255 for v in c]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l > 0.93: return "branco"
    if l < 0.08: return "preto"
    if s < 0.12: return "cinza claro" if l > 0.6 else "cinza escuro" if l < 0.35 else "cinza"
    nomes = [(15, "vermelho"), (40, "laranja"), (65, "amarelo"), (160, "verde"), (195, "ciano"), (255, "azul"), (290, "roxo"), (335, "magenta/rosa"), (360, "vermelho")]
    hue = h * 360
    base = next(n for lim, n in nomes if hue <= lim)
    if base == "laranja" and l < 0.4: base = "marrom"
    pref = "claro " if l > 0.72 else "escuro " if l < 0.3 else ""
    return (base + " " + pref.strip()).strip()


def kmeans(px, k, it=25, seed=7):
    rng = np.random.default_rng(seed)
    # inicialização k-means++
    cent = [px[rng.integers(len(px))]]
    for _ in range(1, k):
        d = np.min(((px[:, None, :] - np.array(cent)[None]) ** 2).sum(-1), axis=1)
        cent.append(px[rng.choice(len(px), p=d / d.sum())] if d.sum() > 0 else px[rng.integers(len(px))])
    cent = np.array(cent, dtype=float)
    for _ in range(it):
        lab = np.argmin(((px[:, None, :] - cent[None]) ** 2).sum(-1), axis=1)
        new = np.array([px[lab == i].mean(0) if np.any(lab == i) else cent[i] for i in range(k)])
        if np.allclose(new, cent, atol=0.5):
            break
        cent = new
    return cent, lab


def junta_parecidas(cent, cont, lim=18.0):
    """funde clusters quase iguais (distância RGB < lim) para não repetir cor"""
    itens = sorted(zip(cent.tolist(), cont.tolist()), key=lambda x: -x[1])
    out = []
    for c, n in itens:
        for o in out:
            if np.linalg.norm(np.array(o[0]) - np.array(c)) < lim:
                tot = o[1] + n
                o[0] = ((np.array(o[0]) * o[1] + np.array(c) * n) / tot).tolist(); o[1] = tot
                break
        else:
            out.append([c, n])
    return out


def margens(gray):
    """onde o 'conteúdo' começa: primeira/última linha e coluna com variação relevante a partir da borda"""
    h, w = gray.shape
    edges = np.abs(np.diff(gray, axis=1)).astype(float)
    col = (edges > 25).mean(0)
    rows = (np.abs(np.diff(gray, axis=0)) > 25).mean(1)
    def primeiro(v, n, thr=0.01):
        idx = np.where(v > thr)[0]
        return (int(idx[0]), int(n - 1 - idx[-1])) if len(idx) else (0, 0)
    l, r = primeiro(col, w - 1)
    t, b = primeiro(rows, h - 1)
    return {"esquerda": l, "direita": r, "topo": t, "base": b}


def analisa(caminho, out, k):
    im = Image.open(caminho).convert("RGB")
    W, H = im.size
    base = os.path.splitext(os.path.basename(caminho))[0]
    small = im.copy(); small.thumbnail((220, 220))
    px = np.asarray(small).reshape(-1, 3).astype(float)
    cent, lab = kmeans(px, k)
    cont = np.bincount(lab, minlength=k)
    pal = junta_parecidas(cent, cont)
    total = sum(n for _, n in pal)
    paleta = [{"hex": hexa(c), "rgb": [int(round(v)) for v in c], "pct": round(100 * n / total, 1), "nome": nome_cor(c), "luminancia": round(lum(c), 3)} for c, n in pal]

    arr = np.asarray(im).astype(float)
    # fundo = cor mais comum nas bordas (5% externos)
    bw = max(2, int(min(W, H) * 0.04))
    borda = np.concatenate([arr[:bw].reshape(-1, 3), arr[-bw:].reshape(-1, 3), arr[:, :bw].reshape(-1, 3), arr[:, -bw:].reshape(-1, 3)])
    q = (borda // 16).astype(int)
    keys, counts = np.unique(q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2], return_counts=True)
    top = keys[np.argmax(counts)]
    msk = (q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]) == top
    fundo = borda[msk].mean(0)
    borda_uniforme = round(float(counts.max() / len(q)), 2)

    gray = np.asarray(im.convert("L")).astype(float)
    hsv = np.asarray(im.convert("HSV")).astype(float)
    sat = hsv[..., 1].mean() / 255
    r_, g_, b_ = arr[..., 0].mean(), arr[..., 1].mean(), arr[..., 2].mean()
    temp = "quente" if r_ - b_ > 12 else "fria" if b_ - r_ > 12 else "neutra"

    # densidade de detalhe e peso visual por região 3x3
    ed = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype(float)
    dens = float((ed > 40).mean())
    peso = []
    for i in range(3):
        linha = []
        for j in range(3):
            blk = ed[i * H // 3:(i + 1) * H // 3, j * W // 3:(j + 1) * W // 3]
            dk = 255 - gray[i * H // 3:(i + 1) * H // 3, j * W // 3:(j + 1) * W // 3]
            linha.append(round(float((blk > 40).mean() * 0.6 + (np.abs(dk - (255 - lum_bg(fundo))).mean() / 255) * 0.4), 3))
        peso.append(linha)
    pmax = max(max(l) for l in peso) or 1
    peso = [[round(v / pmax, 2) for v in l] for l in peso]
    regioes = ["topo-esq", "topo-centro", "topo-dir", "meio-esq", "centro", "meio-dir", "base-esq", "base-centro", "base-dir"]
    flat = [v for l in peso for v in l]
    foco = regioes[int(np.argmax(flat))]
    vazias = [regioes[i] for i, v in enumerate(flat) if v < 0.25]

    # simetria esquerda/direita
    simet = 1 - float(np.abs(gray - gray[:, ::-1]).mean() / 255)

    # contraste entre as cores principais
    princ = [p for p in paleta if p["pct"] >= 2][:6]
    pares = []
    for i in range(len(princ)):
        for j in range(i + 1, len(princ)):
            c = contraste(princ[i]["rgb"], princ[j]["rgb"])
            pares.append({"a": princ[i]["hex"], "b": princ[j]["hex"], "contraste": round(c, 2), "ok_texto": c >= 4.5, "ok_titulo": c >= 3})
    pares.sort(key=lambda x: -x["contraste"])

    ratio = W / H
    formato = min(FORMATOS.items(), key=lambda kv: abs(kv[1][0] / kv[1][1] - ratio))
    m = margens(gray)
    m_pct = {k2: round(100 * v / (W if k2 in ("esquerda", "direita") else H), 1) for k2, v in m.items()}
    escala = formato[1][0] / W

    rel = {
        "arquivo": caminho, "tamanho": [W, H], "proporcao": round(ratio, 3),
        "formato_mais_proximo": {"nome": formato[0], "px": formato[1], "fator_escala_para_formato": round(escala, 3)},
        "fundo": {"hex": hexa(fundo), "nome": nome_cor(fundo), "borda_uniforme": borda_uniforme},
        "paleta": paleta,
        "pares_de_contraste": pares[:8],
        "luminancia_media": round(float(gray.mean() / 255), 2),
        "tom_geral": "escuro" if gray.mean() < 85 else "claro" if gray.mean() > 170 else "médio",
        "saturacao_media": round(float(sat), 2),
        "estilo_de_cor": "monocromático/neutro" if sat < 0.12 else "dessaturado/sóbrio" if sat < 0.3 else "saturado/vibrante" if sat > 0.55 else "moderado",
        "temperatura": temp,
        "densidade_de_detalhe": round(dens, 3),
        "leitura_de_densidade": "minimalista (muito respiro)" if dens < 0.04 else "equilibrado" if dens < 0.12 else "carregado / fotográfico / texturizado",
        "simetria_horizontal": round(simet, 2),
        "peso_visual_3x3": peso, "ponto_focal": foco, "areas_de_respiro": vazias,
        "margens_detectadas_px": m, "margens_detectadas_pct": m_pct,
        "margens_no_formato_px": {k2: int(round(v * escala)) for k2, v in m.items()},
    }

    os.makedirs(out, exist_ok=True)
    json.dump(rel, open(os.path.join(out, f"{base}-analise.json"), "w"), ensure_ascii=False, indent=1)
    desenha_paleta(paleta, fundo, os.path.join(out, f"{base}-paleta.png"))
    desenha_grid(im, m, os.path.join(out, f"{base}-grid.png"))
    for n, (x0, y0) in enumerate([(0, 0), (W // 2, 0), (0, H // 2), (W // 2, H // 2)], 1):
        crop = im.crop((x0, y0, x0 + W // 2, y0 + H // 2)).resize((W, H), Image.LANCZOS)
        crop.save(os.path.join(out, f"{base}-zoom-{n}.png"))
    return rel


def lum_bg(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def desenha_paleta(pal, fundo, dst):
    f, fs = fonte(26), fonte(20)
    linhas = len(pal) + 1
    img = Image.new("RGB", (900, 90 * linhas + 20), "#FFFFFF")
    d = ImageDraw.Draw(img)
    itens = [{"hex": hexa(fundo), "rgb": [int(v) for v in fundo], "pct": None, "nome": "FUNDO (borda)"}] + pal
    for i, p in enumerate(itens):
        y = 10 + i * 90
        d.rounded_rectangle((10, y, 210, y + 76), 10, fill=tuple(p["rgb"]), outline="#DDDDDD")
        d.text((230, y + 6), p["hex"], fill="#111111", font=f)
        sub = p["nome"] + (f"  ·  {p['pct']}% da área" if p["pct"] is not None else "")
        d.text((230, y + 42), sub + f"  ·  rgb{tuple(p['rgb'])}", fill="#555555", font=fs)
    img.save(dst)


def desenha_grid(im, m, dst):
    W, H = im.size
    g = im.copy().convert("RGBA")
    ov = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    lw = max(1, W // 540)
    for i in range(1, 12):  # grade de 1/12 (base de grid de 12 colunas)
        x = W * i / 12; y = H * i / 12
        d.line([(x, 0), (x, H)], fill=(0, 200, 255, 50), width=1)
        d.line([(0, y), (W, y)], fill=(0, 200, 255, 50), width=1)
    for i in (1, 2):  # terços
        d.line([(W * i / 3, 0), (W * i / 3, H)], fill=(255, 0, 180, 150), width=lw)
        d.line([(0, H * i / 3), (W, H * i / 3)], fill=(255, 0, 180, 150), width=lw)
    d.line([(W / 2, 0), (W / 2, H)], fill=(255, 220, 0, 160), width=lw)  # eixo central
    d.rectangle((m["esquerda"], m["topo"], W - m["direita"], H - m["base"]), outline=(0, 255, 120, 220), width=lw * 2)
    f = fonte(max(14, W // 45))
    d.text((m["esquerda"] + 6, m["topo"] + 6), f"margens L{m['esquerda']} R{m['direita']} T{m['topo']} B{m['base']} px", fill=(0, 255, 120, 255), font=f)
    Image.alpha_composite(g, ov).convert("RGB").save(dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("imagens", nargs="+")
    ap.add_argument("--out", default=None)
    ap.add_argument("--cores", type=int, default=8)
    a = ap.parse_args()
    for img in a.imagens:
        out = a.out or os.path.join(os.path.dirname(os.path.abspath(img)), "analise")
        r = analisa(img, out, a.cores)
        print(f"\n== {img}  ({r['tamanho'][0]}x{r['tamanho'][1]}, {r['formato_mais_proximo']['nome']})")
        print(f"fundo {r['fundo']['hex']} ({r['fundo']['nome']}) · tom {r['tom_geral']} · cor {r['estilo_de_cor']} · {r['temperatura']} · {r['leitura_de_densidade']}")
        print("paleta: " + ", ".join(f"{p['hex']} {p['pct']}% ({p['nome']})" for p in r["paleta"]))
        print(f"foco: {r['ponto_focal']} · respiro: {', '.join(r['areas_de_respiro']) or '-'} · simetria {r['simetria_horizontal']}")
        print(f"margens no formato (px): {r['margens_no_formato_px']}")
        if r["pares_de_contraste"]:
            p = r["pares_de_contraste"][0]
            print(f"maior contraste: {p['a']} x {p['b']} = {p['contraste']}:1")
        print(f"arquivos em {out}")
