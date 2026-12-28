#!/usr/bin/env python3
"""roteiro.json -> narração masculina + trilha original + efeitos sincronizados + tempos.json
Uso: python3 audio.py <pasta_do_video>
Se existir <pasta>/voz/<id_da_cena>.wav (gravação humana ou outra IA), ela é usada no lugar da voz local."""
import json, re, sys, subprocess, pathlib
import numpy as np, soundfile as sf
from sons import SONS

BASE = pathlib.Path(__file__).resolve().parent.parent
video = pathlib.Path(sys.argv[1]).resolve()
saida = video / "saida"; saida.mkdir(exist_ok=True)
rot = json.loads((video / "roteiro.json").read_text())
SR = 44100
_tts = None

def tts():
    global _tts
    if _tts is None:
        import sherpa_onnx as so
        d = BASE / ".voz/vits-piper-pt_BR-jeff-medium"
        _tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
            vits=so.OfflineTtsVitsModelConfig(model=str(d / "pt_BR-jeff-medium.onnx"),
                tokens=str(d / "tokens.txt"), data_dir=str(d / "espeak-ng-data"),
                noise_scale=0.85, noise_scale_w=0.9), num_threads=4)))
    return _tts

def reamostrar(x, sr):
    return np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)

def aparar(x):
    i = np.where(np.abs(x) > 0.01)[0]
    return x[max(i[0] - 500, 0): i[-1] + 2000] if len(i) else x

def encurtar(x, maximo=0.09):
    """corta silêncios internos longos: a narração da Flamme não tem pausas arrastadas"""
    j = SR // 100; q = 0; out = []
    for k in range(0, len(x), j):
        q = 0 if np.abs(x[k:k+j]).max() > 0.02 else q + 1
        if q * 0.01 <= maximo: out.append(x[k:k+j])
    return np.concatenate(out)

def sintetizar(texto):
    a = tts().generate(texto, sid=0, speed=rot.get("velocidade", 1.40))
    x = np.array(a.samples, dtype=np.float32)
    return encurtar(aparar(reamostrar(x / max(np.abs(x).max(), 1e-6) * 0.9, a.sample_rate)))

def frases(texto):
    return [f for f in re.split(r"(?<=[.?!…])\s+", texto.strip()) if f]

def falar(cena):
    """devolve o áudio da cena e [(texto, início, duração)] de cada frase, para sincronizar a legenda"""
    gravada = video / "voz" / f"{cena['id']}.wav"
    if gravada.exists():
        x, sr = sf.read(gravada, dtype="float32")
        if x.ndim > 1: x = x.mean(axis=1)
        x = aparar(reamostrar(x, sr))
        return x, [(cena["fala"], 0.0, len(x) / SR)]
    # "dito" permite escrever a pronúncia (ex.: "Flâmi") sem mudar a legenda
    legendas, ditas = frases(cena["fala"]), frases(cena.get("dito", cena["fala"]))
    if len(legendas) != len(ditas): legendas, ditas = [cena["fala"]], [cena.get("dito", cena["fala"])]
    partes, marcas, pos = [], [], 0.0
    for leg, dita in zip(legendas, ditas):
        x = sintetizar(dita)
        marcas.append((leg, pos, len(x) / SR))
        partes += [x, np.zeros(int(0.12 * SR), np.float32)]
        pos += len(x) / SR + 0.12
    return np.concatenate(partes[:-1]), marcas

def peso(p):
    return len(p) + 2 + (5 if p[-1] in ".?!…" else 3 if p[-1] in ",:;" else 0)

pedacos, cenas, palavras, t = [], [], [], 0.0
for n, c in enumerate(rot["cenas"]):
    x, marcas = falar(c)
    antes, depois = c.get("pausa_antes", 0.04), c.get("pausa_depois", 0.14)
    dur = len(x) / SR
    for texto, pos, d in marcas:
        ws = texto.split()
        total = sum(map(peso, ws)); ac = 0
        for w in ws:
            ini = t + antes + pos + d * ac / total; ac += peso(w)
            palavras.append({"p": w, "ini": round(ini, 3), "fim": round(t + antes + pos + d * ac / total, 3), "cena": c["id"]})
    fim = t + antes + dur + depois
    if n == len(rot["cenas"]) - 1: fim += rot.get("respiro_final", 1.8)
    cenas.append({"id": c["id"], "ini": round(t, 3), "fim": round(fim, 3)})
    pedacos.append((int((t + antes) * SR), x))
    t = fim

N = int(t * SR) + SR // 10
voz = np.zeros(N, np.float32)
for i, x in pedacos:
    x = x[: N - i]; voz[i:i + len(x)] += x
voz /= max(np.abs(voz).max(), 1e-6) / 0.9
# presença e compressão da voz (som aprovado pela Flamme)
sf.write(saida / "voz_bruta.wav", voz, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(saida / "voz_bruta.wav"), "-af",
    f"rubberband=pitch={2**(rot.get('tom', 1.0)/12)}:formant=preserved,highpass=f=70,equalizer=f=3200:t=q:w=1:g=3,treble=g=2:f=7000,acompressor=threshold=-20dB:ratio=3:attack=4:release=100",
    "-ar", str(SR), str(saida / "voz_tratada.wav")], check=True)
voz = np.zeros(N, np.float32); y = sf.read(saida / "voz_tratada.wav", dtype="float32")[0][:N]; voz[:len(y)] = y

# Trilha animada sintetizada aqui (sem direito autoral de terceiros): acordes maiores, 124 bpm.
rng = np.random.default_rng(7)
tempo = np.arange(N) / SR
trilha = np.zeros(N, np.float32)
BPM = rot.get("bpm", 124); BEAT = 60 / BPM
def toca(quando, x):
    i = int(quando * SR)
    if 0 <= i < N: trilha[i:i+len(x[:N-i])] += x[:N-i]
def u_(d): return np.arange(int(d*SR)) / SR
u = u_(0.22); bumbo = 0.55*np.sin(2*np.pi*(52*u + 90/28*(1-np.exp(-u*28))))*np.exp(-u*13)
u = u_(0.14); r = rng.standard_normal(len(u)); palma = 0.16*(r - np.convolve(r, np.ones(12)/12, mode="same"))*np.exp(-u*30)
u = u_(0.045); r = rng.standard_normal(len(u)); chimbal = 0.07*np.diff(r, prepend=0)*np.exp(-u*90)
def pluck(f, d=0.2, q=16):
    u = u_(d); return (np.sin(2*np.pi*f*u) + 0.4*np.sin(4*np.pi*f*u) + 0.15*np.sin(6*np.pi*f*u))*np.exp(-u*q)*np.minimum(1, u/0.004)
# C - G - Am - F
acordes = [(65.41, [523.25, 659.25, 783.99]), (98.00, [493.88, 587.33, 783.99]),
           (110.0, [523.25, 659.25, 880.0]), (87.31, [523.25, 698.46, 880.0])]
melodia = [0, None, 1, 2, None, 1, 2, 1]
for b in range(int(t / BEAT) + 1):
    q = b * BEAT; grave, notas = acordes[(b // 4) % 4]
    toca(q, bumbo); toca(q + BEAT/2, chimbal); toca(q + BEAT*0.75, chimbal*0.6)
    if b % 2: toca(q, palma)
    toca(q, 0.2*pluck(grave*2, 0.22, 10)); toca(q + BEAT/2, 0.16*pluck(grave*4, 0.18, 14))
    for k in range(2):
        n = melodia[(b*2 + k) % 8]
        if n is not None: toca(q + k*BEAT/2, 0.07*pluck(notas[n]))
    if b % 2 == 0:
        for f in notas: toca(q + BEAT/2, 0.028*pluck(f/2, 0.3, 9))
# abaixa a música enquanto a voz fala
env = np.convolve(np.abs(voz), np.ones(2205)/2205, mode="same") if N < 2e6 else np.interp(
    np.arange(N), np.arange(0, N, 441), [np.abs(voz[i:i+2205]).mean() for i in range(0, N, 441)])
trilha *= 1 - 0.45*np.clip(env/0.08, 0, 1)

efeitos = np.zeros(N, np.float32)
def por(nome, quando, volume=1.0):
    i = max(int(quando*SR), 0); x = SONS[nome]().astype(np.float32)[:N-i] * volume; efeitos[i:i+len(x)] += x

limpa = lambda w: re.sub(r"[^\w]", "", w.lower())
for c, cr in zip(cenas, rot["cenas"]):
    if c["ini"] > 0: por("whoosh", c["ini"] - 0.2)
    for q in cr.get("pops", []): por("pop", c["ini"] + q)
    # "efeitos": [{"som":"ding","palavra":"fila","mais":0,"n":0,"vezes":1,"cada":0.2,"volume":1}] ou {"som":..,"t":segundos na cena}
    for e in cr.get("efeitos", []):
        if "palavra" in e:
            achadas = [p for p in palavras if p["cena"] == c["id"] and limpa(p["p"]) == limpa(e["palavra"])]
            if len(achadas) <= e.get("n", 0): sys.exit(f"efeito: palavra {e['palavra']!r} não está na cena {c['id']}")
            base = achadas[e.get("n", 0)]["ini"]
        else:
            base = c["ini"] + e.get("t", 0)
        for k in range(e.get("vezes", 1)):
            por(e["som"], base + e.get("mais", 0) + k*e.get("cada", 0.2), e.get("volume", 1.0))

fade = np.minimum(1, (N/SR - tempo) / 2.0)
mix = voz + trilha * rot.get("volume_trilha", 0.7) * fade + efeitos * rot.get("volume_efeitos", 0.6)
mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write(saida / "mix_bruto.wav", mix, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(saida / "mix_bruto.wav"),
    "-af", "equalizer=f=3200:t=q:w=1:g=2,loudnorm=I=-15:TP=-1.5:LRA=7", "-ar", "48000", str(saida / "audio.wav")], check=True)
(saida / "tempos.json").write_text(json.dumps({"duracao": round(t, 3), "cenas": cenas, "palavras": palavras}, ensure_ascii=False))
print(f"duração: {t:.1f}s")
for c in cenas: print(f"  {c['id']:14s} {c['ini']:6.2f} -> {c['fim']:6.2f}")
if not 55 <= t <= 66: print("ATENÇÃO: o alvo é 60s. Ajuste o texto (cerca de 240 palavras) ou 'velocidade'.")
