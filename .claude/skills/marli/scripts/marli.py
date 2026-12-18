#!/usr/bin/env python3
"""Legendas no formato Marli: frase pequena + 1 palavra gigante por bloco, telas de cor cheia.

Subcomandos:
  blocos   palavras.json -> blocos.json (agrupa frases e escolhe a ênfase de cada uma)
  render   blocos.json -> leg.mov (camada transparente; as telas de cor saem opacas nela)
  audio    blocos.json -> sfx.json com a subida grave de cada tela (+ trilha cortada nas telas)
  sons     gera os sons da skill (subida_grave, entrada_tela, sopro_1..4, clique_1..4, clique_forte)

Exemplos:
  python3 marli.py blocos trabalho/palavras.json --rostos trabalho/rostos.json --saida trabalho/blocos.json
  python3 marli.py render trabalho/blocos.json --previa 1.0,3.8 --fundo-video video.mp4 --saida trabalho/leg.mov
  python3 marli.py render trabalho/blocos.json --fps 30 --escala 2 --saida trabalho/leg.mov
  python3 marli.py audio trabalho/blocos.json --saida trabalho/sfx.json [--trilha trilha.wav]

blocos.json:
{
  "duracao": 43.2,
  "config": {"y": 0.60},
  "blocos": [
    {"inicio": 0.3, "fim": 1.4,
     "antes":  [{"texto": "a", "inicio": 0.3, "fim": 0.4}, ...],   # linha pequena em cima
     "enfase": {"texto": "medo", "inicio": 0.9, "fim": 1.3, "fonte": "sans"},  # sans | serif
     "depois": [],                                                   # linha pequena embaixo
     "y": 0.60, "x": 0.5,
     "tela": "#DC1A1B"}          # opcional: bloco vira tela de cor cheia (usar 1–2x por vídeo)
  ]
}
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import ASSETS, erro, ler_json, salvar_json  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE_FONTES = os.path.expanduser("~/.cache/edicao-reels/fontes")
GOOGLE = ["Inter:wght@700;800;900", "Playfair Display:ital,wght@1,800;1,900"]
CORES_TELA = {"vermelho": "#DC1A1B", "preto": "#0E0E0E", "dourado": "#B8893A", "azul": "#1240C8",
              "vinho": "#5A1418", "branco": "#ECEAEA"}

# palavras que nunca viram ênfase
VAZIAS = set("""a o e é as os um uma uns umas de da do das dos no na nos nas em por pra pras pro pros para
com sem que se eu tu ele ela nós vós eles elas você vocês me te lhe nos vos meu minha seu sua seus suas teu
tua mas ou nem porque pois então já não sim tá tô vai vão foi ser ter tem têm isso isto aquilo esse essa
este esta aquele aquela lá aqui ali cara né tipo assim muito mais menos bem só também quando onde como
quem qual quais ao aos à às num numa pelo pela pelos pelas até ainda sobre entre dele dela deles delas""".split())


def limpo(t):
    return re.sub(r"[^\wà-ü]", "", t.lower())


def frases(palavras, pausa, max_pal):
    grupos, atual = [], []
    for i, p in enumerate(palavras):
        atual.append(p)
        prox = palavras[i + 1] if i + 1 < len(palavras) else None
        fim_frase = re.search(r"[.!?,;:]$", p["texto"]) and len(atual) >= 3
        if (prox is None or prox["inicio"] - p["fim"] > pausa or fim_frase or len(atual) >= max_pal):
            grupos.append(atual)
            atual = []
    return grupos


def escolher_enfase(g, forcadas):
    for k, p in enumerate(g):
        if p.get("i") in forcadas:
            return k
    cands = [(len(limpo(p["texto"])), k) for k, p in enumerate(g) if limpo(p["texto"]) not in VAZIAS]
    if not cands:
        return len(g) - 1
    # prefere a palavra longa mais perto do fim (é onde a fala pesa)
    return max(cands, key=lambda c: (c[0] >= 4, c[1] + min(c[0], 9) * 0.15))[1]


def caixa_rosto(rostos, ini, fim):
    if not rostos:
        return None
    fps, qs = rostos["fps"], rostos["quadros"]
    caixas = [q for q in qs[int(ini * fps):int(fim * fps) + 1] if "y1" in q]
    return max(caixas, key=lambda q: q["y1"]) if caixas else None


def blocos(a):
    d = ler_json(a.palavras)
    pal = d["palavras"]
    for p in pal:
        if not a.manter_pontuacao:
            p["texto"] = p["texto"].strip().rstrip(",;:") if not p["texto"].strip().endswith("...") else p["texto"].strip()
        p["texto"] = p["texto"].strip()
        if not a.manter_maiusculas:
            p["texto"] = p["texto"].lower()
    forcadas = {int(x) for x in a.enfases.split(",") if x.strip()}
    rostos = ler_json(a.rostos) if a.rostos else None
    saida, fonte = [], 0
    for g in frases(pal, a.pausa, a.max_palavras):
        k = escolher_enfase(g, forcadas)
        enf = dict(texto=g[k]["texto"].rstrip(",.?!;:"), inicio=g[k]["inicio"], fim=g[k]["fim"])
        enf["fonte"] = "serif" if fonte % 2 else "sans"
        fonte += 1
        b = {"inicio": g[0]["inicio"], "fim": g[-1]["fim"],
             "antes": [dict(texto=p["texto"], inicio=p["inicio"], fim=p["fim"]) for p in g[:k]],
             "enfase": enf,
             "depois": [dict(texto=p["texto"], inicio=p["inicio"], fim=p["fim"]) for p in g[k + 1:]]}
        y = a.y
        r = caixa_rosto(rostos, b["inicio"] - 0.05, b["fim"] + 0.35)
        if r:
            # âncora no topo: a frase de cima começa 1,2% abaixo do ponto mais baixo do queixo no bloco;
            # se o bloco desceria demais (fundo > 84,5%), a palavra grande diminui (até 74%)
            topo = r["y1"] + 0.012
            altura = 0.158 * (1.11 if b["depois"] else 1)
            tam = 1.0
            while topo + altura * (0.15 + 0.85 * tam) > 0.845 and tam > 0.74:
                tam -= 0.02
            b["ancora"], y = "topo", topo
            b["enfase"]["tamanho"] = round(tam, 2)
        b["y"] = round(y, 3)
        saida.append(b)
    for idx in [int(x) for x in a.telas.split(",") if x.strip()]:
        if 0 <= idx < len(saida):
            saida[idx]["tela"] = CORES_TELA.get(a.cor_tela, a.cor_tela)
            saida[idx]["y"] = 0.47
            # na tela a ênfase fecha a frase com ponto final ("que falem.")
            saida[idx]["enfase"]["texto"] = saida[idx]["enfase"]["texto"].rstrip(".") + "."
    salvar_json({"duracao": d["duracao"], "config": {"y": a.y}, "blocos": saida}, a.saida)
    txt = os.path.splitext(a.saida)[0] + ".txt"
    with open(txt, "w", encoding="utf-8") as f:
        for i, b in enumerate(saida):
            f.write(f"[{i:02d}] {b['inicio']:6.2f}  {' '.join(p['texto'] for p in b['antes'])} "
                    f"«{b['enfase']['texto']}»({b['enfase']['fonte']}) "
                    f"{' '.join(p['texto'] for p in b['depois'])}{'  [TELA]' if b.get('tela') else ''}\n")
    print(f"{len(saida)} blocos → {a.saida}  (revise em {txt})")


# ---------------------------------------------------------------- fontes
def baixar_google(familias):
    os.makedirs(CACHE_FONTES, exist_ok=True)
    css_total = []
    for fam in familias:
        chave = hashlib.md5(fam.encode()).hexdigest()[:10]
        css_cache = os.path.join(CACHE_FONTES, f"{chave}.css")
        if not os.path.exists(css_cache):
            url = "https://fonts.googleapis.com/css2?family=" + fam.replace(" ", "+") + "&display=block"
            ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
            p = subprocess.run(["curl", "-sSfL", "-A", ua, url], capture_output=True, text=True)
            if p.returncode != 0:
                print(f"aviso: não consegui baixar '{fam}'; usando fonte de reserva.", file=sys.stderr)
                continue
            css = p.stdout
            for u in set(re.findall(r"url\((https://[^)]+)\)", css)):
                destino = os.path.join(CACHE_FONTES, hashlib.md5(u.encode()).hexdigest()[:16] + os.path.splitext(u)[1])
                if not os.path.exists(destino):
                    subprocess.run(["curl", "-sSfL", "-o", destino, u], check=False)
                css = css.replace(u, "file://" + destino)
            with open(css_cache, "w") as f:
                f.write(css)
        css_total.append(open(css_cache).read())
    return "\n".join(css_total)


def montar_html(dados, extra_cfg, cor_texto=None):
    css = baixar_google(GOOGLE)
    if cor_texto:
        css += f"\nhtml:root{{--cor-texto:{cor_texto}}}"
    tpl = open(os.path.join(ASSETS, "legendas", "marli.html"), encoding="utf-8").read()
    payload = json.dumps({"duracao": dados["duracao"], "blocos": dados["blocos"],
                          "config": {**dados.get("config", {}), **extra_cfg}}, ensure_ascii=False)
    return tpl.replace("/*__FONTES__*/", css).replace("/*__DADOS__*/null", payload)


def render(a):
    dados = ler_json(a.blocos)
    pasta = tempfile.mkdtemp(prefix="marli_")
    arq = os.path.join(pasta, "marli.html")
    with open(arq, "w", encoding="utf-8") as f:
        f.write(montar_html(dados, {}, a.cor_texto))
    base = os.path.splitext(a.saida)[0]
    if a.previa:
        tempos = [float(x) for x in a.previa.split(",") if x.strip()]
        js = os.path.join(pasta, "previa.js")
        with open(js, "w") as f:
            f.write(f"""const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch({{ args: ['--allow-file-access-from-files'] }});
  const p = await b.newPage({{ viewport: {{ width: {a.largura}, height: {a.altura} }} }});
  await p.goto('file://{arq}'); await p.evaluate(() => window.PRONTO);
  for (const t of {json.dumps(tempos)}) {{
    await p.evaluate(t => window.renderFrame(t), t);
    await p.screenshot({{ path: '{base}_previa_' + t.toFixed(2) + '.png', omitBackground: true }});
  }}
  await b.close();
}})();""")
        subprocess.run(["node", js], check=True)
        for t in tempos:
            png = f"{base}_previa_{t:.2f}.png"
            if a.fundo_video:
                comp = f"{base}_previa_{t:.2f}_comp.png"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", a.fundo_video,
                                "-i", png, "-frames:v", "1", "-filter_complex",
                                f"[0:v]scale={a.largura}:{a.altura}[b];[b][1:v]overlay,scale=540:-2", comp],
                               check=True)
                png = comp
            print(png)
        return
    subprocess.run(["node", os.path.join(AQUI, "render_html.cjs"), "--html", arq, "--saida", a.saida,
                    "--largura", str(a.largura), "--altura", str(a.altura), "--fps", str(a.fps),
                    "--duracao", str(dados["duracao"]), "--escala", str(a.escala)], check=True)


# ---------------------------------------------------------------- áudio
def janelas_tela(dados, antecip=0.04):
    B = dados["blocos"]
    out = []
    for i, b in enumerate(B):
        if not b.get("tela"):
            continue
        ini = max(0, (b["antes"][0] if b["antes"] else b["enfase"])["inicio"] - antecip)
        prox = B[i + 1] if i + 1 < len(B) else None
        fim = min((prox["antes"][0] if prox["antes"] else prox["enfase"])["inicio"] - antecip if prox else 1e9,
                  b["fim"] + b.get("segurar", 0.35))
        out.append((round(ini, 3), round(fim, 3)))
    return out


def audio(a):
    dados = ler_json(a.blocos)
    jan = janelas_tela(dados)
    som = os.path.join(ASSETS, "sfx", "subida_grave.wav")
    lista = []
    for ini, fim in jan:
        if a.clique:
            # tudo em clique: clique forte no corte para a cor e no corte de volta
            for t0 in (ini, fim):
                lista.append({"arquivo": os.path.join(ASSETS, "sfx", "clique_forte.wav"), "em": round(t0, 3),
                              "db": a.db_clique + 2})
            continue
        lista.append({"arquivo": os.path.join(ASSETS, "sfx", "entrada_tela.wav"), "em": round(ini, 3),
                      "db": a.db - 2})
        lista.append({"arquivo": som, "termina_em": round(fim + 0.02, 3), "db": a.db})
    print(f"{len(jan)} telas: " + ("clique forte na entrada e na saída" if a.clique else
                                   "baque na entrada + subida grave na saída"))
    if a.clique:
        n = 0
        for b in dados["blocos"]:
            if b.get("tela") or b.get("sem_som"):
                continue
            # o clique cai quando a palavra grande assenta (fim do desfoque)
            lista.append({"arquivo": os.path.join(ASSETS, "sfx", f"clique_{n % 4 + 1}.wav"),
                          "em": round(max(0, b["enfase"]["inicio"] + 0.06), 3), "db": a.db_clique})
            n += 1
        print(f"{n} cliques nas ênfases")
    elif a.sopro:
        # opcional (a referência não tem): ar bem leve acompanhando o desfoque de cada ênfase,
        # 4 variações em rodízio para nunca soar igual duas vezes seguidas
        n = 0
        for b in dados["blocos"]:
            if b.get("tela") or b.get("sem_som"):
                continue
            lista.append({"arquivo": os.path.join(ASSETS, "sfx", f"sopro_{n % 4 + 1}.wav"),
                          "em": round(max(0, b["enfase"]["inicio"] - 0.10), 3), "db": a.db_sopro})
            n += 1
        print(f"{n} sopros leves nas ênfases")
    else:
        print("Sem efeito nas legendas: no formato Marli as palavras entram em silêncio (--sopro adiciona).")
    salvar_json(lista, a.saida)
    print(f"→ {a.saida}")
    if a.trilha:
        # trilha some durante a tela (silêncio = destaque) e volta no corte de saída
        expr = "*".join(f"(1-between(t,{i:.3f},{f:.3f}))" for i, f in jan) or "1"
        destino = os.path.splitext(a.saida)[0] + "_trilha.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.trilha, "-af",
                        f"volume='{expr}':eval=frame,afade=t=in:d=0.01", destino], check=True)
        print(f"trilha com silêncio nas telas → {destino} (use em mixar.py --musica)")
    for i, f in jan:
        print(f"  tela {i:.2f}–{f:.2f}s")


def _salvar_wav(y, nome, sr=48000):
    import wave
    import numpy as np
    destino = os.path.join(ASSETS, "sfx", nome)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    y = np.asarray(y, dtype=float)
    y = 0.85 * y / max(1e-9, np.abs(y).max())
    with wave.open(destino, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    print(destino)


def _passa_faixa(x, sr, f_ini, f_fim):
    """Filtro passa-faixa que varre de f_ini a f_fim (ressonador de 2 polos, quadro a quadro)."""
    import numpy as np
    y = np.zeros_like(x)
    y1 = y2 = 0.0
    n = len(x)
    for i in range(n):
        f = f_ini * (f_fim / f_ini) ** (i / n)
        r = 0.985
        c = 2 * r * np.cos(2 * np.pi * f / sr)
        v = x[i] * (1 - r) + c * y1 - r * r * y2
        y2, y1 = y1, v
        y[i] = v
    return y


def sons(a):
    import numpy as np
    sr = 48000
    rng = np.random.default_rng(3)
    # subida grave (fim da tela de cor): 70 → 210 Hz, termina seca no corte
    d = 0.42
    t = np.arange(int(sr * d)) / sr
    f = 70 * (210 / 70) ** (t / d) ** 1.6
    fase = 2 * np.pi * np.cumsum(f) / sr
    x = np.sin(fase) + 0.35 * np.sin(2 * fase) + 0.12 * np.sin(3 * fase)
    ruido = np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40, "same") * 0.25
    env = (t / d) ** 2.2
    env[-int(sr * 0.012):] *= np.linspace(1, 0, int(sr * 0.012))
    _salvar_wav((x + ruido * (t / d)) * env, "subida_grave.wav")
    # entrada da tela: baque grave seco + estalo curto (o corte para a cor)
    d = 0.34
    t = np.arange(int(sr * d)) / sr
    f = 48 + 70 * np.exp(-t * 38)
    corpo = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 13)
    clique = rng.standard_normal(len(t)) * np.exp(-t * 260) * 0.35
    clique = np.convolve(clique, np.ones(6) / 6, "same")
    _salvar_wav(corpo + clique, "entrada_tela.wav")
    # sopros: ar curto que acompanha o desfoque de entrada da palavra grande (4 variações)
    for k, (f0, f1, d) in enumerate([(900, 3800, 0.22), (1400, 5200, 0.19), (700, 3000, 0.24), (1100, 4500, 0.20)]):
        t = np.arange(int(sr * d)) / sr
        x = rng.standard_normal(len(t))
        y = _passa_faixa(x, sr, f0, f1)
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5 * np.exp(-t * 4)
        pico = int(len(t) * 0.38)
        env[:pico] *= np.linspace(0.2, 1, pico)
        _salvar_wav(y * env, f"sopro_{k + 1}.wav")
    # cliques: estalo curto e seco (transiente + corpo tonal de poucos ms), 4 variações de timbre
    for k, (f0, corpo, d) in enumerate([(3200, 1800, 0.045), (2600, 1500, 0.05), (3800, 2100, 0.04), (2900, 1300, 0.055)]):
        t = np.arange(int(sr * d)) / sr
        estalo = rng.standard_normal(len(t)) * np.exp(-t * 900)
        estalo = _passa_faixa(estalo, sr, f0, f0 * 0.8) * 6
        tom = np.sin(2 * np.pi * corpo * t) * np.exp(-t * 160) * 0.5
        y = estalo + tom
        y[:int(sr * 0.0005)] *= np.linspace(0, 1, int(sr * 0.0005))
        _salvar_wav(y, f"clique_{k + 1}.wav")
    # clique forte (tela de cor): clique mais encorpado, com um grave curto por baixo
    d = 0.09
    t = np.arange(int(sr * d)) / sr
    estalo = _passa_faixa(rng.standard_normal(len(t)) * np.exp(-t * 700), sr, 2400, 1900) * 6
    grave = np.sin(2 * np.pi * (140 * np.exp(-t * 20) + 60) * t) * np.exp(-t * 45) * 0.8
    _salvar_wav(estalo + grave, "clique_forte.wav")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    g = s.add_parser("blocos")
    g.add_argument("palavras")
    g.add_argument("--saida", default="blocos.json")
    g.add_argument("--rostos", help="rostos.json do queixo.py (preferido) ou rostos.py: bloco abaixo do queixo")
    g.add_argument("--pausa", type=float, default=0.38, help="pausa (s) que fecha uma frase")
    g.add_argument("--max-palavras", type=int, default=6)
    g.add_argument("--enfases", default="", help="índices de palavras (palavras.txt) que devem ser a ênfase")
    g.add_argument("--telas", default="", help="índices de BLOCOS que viram tela de cor cheia, ex.: 2")
    g.add_argument("--cor-tela", default="vermelho", help=f"{', '.join(CORES_TELA)} ou #hex")
    g.add_argument("--y", type=float, default=0.60, help="centro vertical do bloco (fração da altura)")
    g.add_argument("--manter-pontuacao", action="store_true")
    g.add_argument("--manter-maiusculas", action="store_true")
    r = s.add_parser("render")
    r.add_argument("blocos")
    r.add_argument("--saida", default="leg.mov")
    r.add_argument("--largura", type=int, default=1080)
    r.add_argument("--altura", type=int, default=1920)
    r.add_argument("--fps", type=float, default=30)
    r.add_argument("--escala", type=float, default=1.0, help="2 = texto nativo em 4K")
    r.add_argument("--cor-texto", help="padrão #ECEAEA (branco gelo)")
    r.add_argument("--previa", default="")
    r.add_argument("--fundo-video", default="")
    x = s.add_parser("audio")
    x.add_argument("blocos")
    x.add_argument("--saida", default="sfx.json")
    x.add_argument("--db", type=float, default=-14)
    x.add_argument("--sopro", action="store_true", help="ar leve em cada ênfase (quando pedirem efeitos)")
    x.add_argument("--db-sopro", type=float, default=-24)
    x.add_argument("--clique", action="store_true", help="cliques secos nas ênfases e nas telas (no lugar de sopro/baque)")
    x.add_argument("--db-clique", type=float, default=-16)
    x.add_argument("--trilha", help="trilha separada: gera versão que silencia durante as telas")
    s.add_parser("sons")
    a = ap.parse_args()
    {"blocos": blocos, "render": render, "audio": audio, "sons": sons}[a.cmd](a)


if __name__ == "__main__":
    main()
