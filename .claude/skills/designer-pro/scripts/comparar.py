#!/usr/bin/env python3
"""Compara a peça criada com a referência: lado a lado, sobreposição e notas objetivas.

Gera <saida>.png com 4 painéis: referência | criada | sobreposição 50% | mapa de diferença
de estrutura (bordas: magenta = só na referência, verde = só na criada, branco = coincidem).
Imprime e salva <saida>.json com:
  - paleta: para cada cor importante da referência, a cor mais próxima na peça e o ΔE (CIE76)
           ΔE < 5 imperceptível · 5–12 próxima · > 12 diferente
  - estrutura: correlação das bordas em baixa resolução (0–1) → layout/posicionamento
  - luminancia: diferença do brilho médio e do contraste
  - peso visual 3x3: onde cada uma concentra massa
Notas ajudam a enxergar o que corrigir; o olho continua mandando.

Uso: python3 comparar.py referencia.jpg criada.png [--out comparacao] [--modo estilo|copia]
  --modo copia  : a peça deve ficar quase idêntica (mesma composição) → estrutura pesa mais
  --modo estilo : (padrão) mesmo estilo com conteúdo novo → paleta/luz pesam mais
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def fonte(sz):
    for p in ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def to_lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def paleta(im, k=8):
    """paleta por k-means (mesmo método do analisar_referencia.py), cores parecidas fundidas"""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from analisar_referencia import kmeans, junta_parecidas
    s = im.copy(); s.thumbnail((160, 160))
    px = np.asarray(s).reshape(-1, 3).astype(float)
    cent, lab = kmeans(px, k)
    pal = junta_parecidas(cent, np.bincount(lab, minlength=k))
    tot = sum(n for _, n in pal)
    return [(np.array(c), n / tot) for c, n in pal]


def bordas(im, size=(96, 120)):
    g = im.convert("L").resize(size, Image.LANCZOS).filter(ImageFilter.FIND_EDGES)
    return np.asarray(g).astype(float)


def peso(im):
    g = np.asarray(im.convert("L").resize((90, 90))).astype(float)
    e = np.asarray(im.convert("L").resize((90, 90)).filter(ImageFilter.FIND_EDGES)).astype(float)
    m = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            m[i, j] = (e[i*30:(i+1)*30, j*30:(j+1)*30] > 40).mean() + np.abs(g[i*30:(i+1)*30, j*30:(j+1)*30] - np.median(g)).mean() / 255
    return m / (m.max() or 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref"); ap.add_argument("nova")
    ap.add_argument("--out", default=None)
    ap.add_argument("--modo", default="estilo", choices=["estilo", "copia"])
    ap.add_argument("--rotulos", default="REFERÊNCIA,CRIADA", help="nomes dos 2 primeiros painéis")
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.nova)[0] + "-comparacao"
    R = Image.open(a.ref).convert("RGB"); N = Image.open(a.nova).convert("RGB")
    H = 900
    r = R.resize((int(R.width * H / R.height), H), Image.LANCZOS)
    n = N.resize((int(N.width * H / N.height), H), Image.LANCZOS)
    n_on_r = N.resize(r.size, Image.LANCZOS)
    over = Image.blend(r, n_on_r, 0.5)
    er, en = bordas(r, r.size) > 40, bordas(n_on_r, r.size) > 40
    diff = np.zeros((H, r.width, 3), np.uint8)
    diff[er & ~en] = (255, 0, 200); diff[en & ~er] = (0, 230, 120); diff[er & en] = (255, 255, 255)
    diff = Image.fromarray(diff)

    gap, top = 20, 100
    W = r.width * 2 + n.width + diff.width + gap * 5
    board = Image.new("RGB", (W, H + top + gap), "#161616")
    d = ImageDraw.Draw(board); f = fonte(28)
    x = gap
    rot = a.rotulos.split(",")
    for img, t in [(r, rot[0]), (n, rot[1]), (over, "SOBREPOSIÇÃO 50%"), (diff, "ESTRUTURA (magenta=ref, verde=nova)")]:
        board.paste(img, (x, top)); d.text((x, 16), t, fill="#EEEEEE", font=f); x += img.width + gap

    # paleta
    pr, pn = paleta(R), paleta(N)
    labs_n = to_lab(np.array([c for c, _ in pn]))
    cores = []
    for c, p in pr:
        if p < 0.015:
            continue
        de = np.linalg.norm(labs_n - to_lab(c), axis=1)
        j = int(np.argmin(de))
        cores.append({"ref": "#%02X%02X%02X" % tuple(int(v) for v in c), "area_ref_pct": round(p * 100, 1),
                      "mais_proxima_na_criada": "#%02X%02X%02X" % tuple(int(v) for v in pn[j][0]),
                      "deltaE": round(float(de[j]), 1),
                      "veredito": "igual" if de[j] < 5 else "próxima" if de[j] < 12 else "DIFERENTE"})
    pesos = [c["area_ref_pct"] for c in cores] or [1]
    nota_paleta = float(np.average([max(0, 1 - c["deltaE"] / 30) for c in cores], weights=pesos)) if cores else 0

    br, bn = bordas(R).ravel(), bordas(N.resize(R.size)).ravel()
    estrutura = float(np.corrcoef(br, bn)[0, 1]) if br.std() and bn.std() else 0.0
    gr, gn = np.asarray(R.convert("L")).astype(float), np.asarray(N.convert("L")).astype(float)
    lum = {"ref_media": round(gr.mean() / 255, 2), "nova_media": round(gn.mean() / 255, 2),
           "ref_contraste": round(gr.std() / 255, 2), "nova_contraste": round(gn.std() / 255, 2)}
    nota_lum = max(0, 1 - abs(gr.mean() - gn.mean()) / 80) * 0.6 + max(0, 1 - abs(gr.std() - gn.std()) / 50) * 0.4
    pw_r, pw_n = peso(R), peso(N)
    nota_peso = float(max(0, 1 - np.abs(pw_r - pw_n).mean() * 2))
    w = {"estilo": (0.45, 0.15, 0.25, 0.15), "copia": (0.25, 0.40, 0.15, 0.20)}[a.modo]
    total = w[0] * nota_paleta + w[1] * max(0, estrutura) + w[2] * nota_lum + w[3] * nota_peso

    rel = {"modo": a.modo, "nota_geral_0a100": round(total * 100),
           "notas": {"paleta": round(nota_paleta * 100), "estrutura_layout": round(max(0, estrutura) * 100), "luz_e_contraste": round(nota_lum * 100), "peso_visual": round(nota_peso * 100)},
           "cores": cores, "luminancia": lum,
           "peso_visual_ref": np.round(pw_r, 2).tolist(), "peso_visual_nova": np.round(pw_n, 2).tolist(),
           "proporcao": {"ref": round(R.width / R.height, 3), "nova": round(N.width / N.height, 3)}}
    d.text((gap, 56), f"nota {rel['nota_geral_0a100']}/100 ({a.modo})  ·  " + "  ·  ".join(f"{k} {v}" for k, v in rel["notas"].items()), fill="#7CFFB2", font=f)
    board.save(out + ".png")
    json.dump(rel, open(out + ".json", "w"), ensure_ascii=False, indent=1)
    print(f"nota geral {rel['nota_geral_0a100']}/100  ·  " + "  ·  ".join(f"{k} {v}" for k, v in rel["notas"].items()))
    for c in cores:
        print(f"  {c['ref']} ({c['area_ref_pct']}%) → {c['mais_proxima_na_criada']}  ΔE {c['deltaE']}  {c['veredito']}")
    print(f"  luz: ref {lum['ref_media']}/{lum['ref_contraste']}  nova {lum['nova_media']}/{lum['nova_contraste']} (média/contraste)")
    if abs(rel["proporcao"]["ref"] - rel["proporcao"]["nova"]) > 0.02:
        print("  ATENÇÃO: proporções diferentes")
    print(f"painel: {out}.png")


if __name__ == "__main__":
    main()
