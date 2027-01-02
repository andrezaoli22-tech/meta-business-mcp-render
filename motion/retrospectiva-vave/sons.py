#!/usr/bin/env python3
"""Efeitos sonoros do motion da Retrospectiva IVAV.

Lê a lista de eventos que o index.html gera (window.SONS → sons.json) e monta
uma faixa estéreo 48 kHz com cada efeito no instante exato do motion.
Todos os sons são sintetizados aqui (sem bancos de terceiros): whooshes de
ruído filtrado, cliques secos, um riser antes da tela branca, impactos graves.

Uso: python3 sons.py sons.json DURACAO saida.wav
"""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def env_ad(n, pico=0.5, curva=2.0):
    """envelope que sobe até `pico` (fração) e desce."""
    x = np.linspace(0, 1, n)
    a = np.where(x < pico, (x / pico) ** curva, ((1 - x) / (1 - pico)) ** (curva * .8))
    return a


def ruido_filtrado(d, f0, f1, bw=0.6, n_fft=2048):
    """ruído com banda passante que varre de f0 até f1 (log), via STFT."""
    n = int(d * SR) + n_fft
    x = rng.standard_normal(n)
    hop = n_fft // 4
    win = np.hanning(n_fft)
    out = np.zeros(n)
    norm = np.zeros(n)
    freqs = np.fft.rfftfreq(n_fft, 1 / SR)
    frames = range(0, n - n_fft, hop)
    tot = max(1, len(frames) - 1)
    for k, i in enumerate(frames):
        u = k / tot
        fc = f0 * (f1 / f0) ** u
        spec = np.fft.rfft(x[i:i + n_fft] * win)
        g = np.exp(-0.5 * (np.log2(np.maximum(freqs, 1) / fc) / bw) ** 2)
        out[i:i + n_fft] += np.fft.irfft(spec * g) * win
        norm[i:i + n_fft] += win ** 2
    out = out / np.maximum(norm, 1e-6)
    out = out[:int(d * SR)]
    return out / (np.max(np.abs(out)) + 1e-9)


def seno(d, f0, f1=None, dec=None):
    t = np.arange(int(d * SR)) / SR
    f1 = f0 if f1 is None else f1
    fase = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR
    s = np.sin(fase)
    if dec:
        s *= np.exp(-t / dec)
    return s


def estereo(m, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([m * l * 1.41, m * r * 1.41], 1)


def varre_pan(m, p0, p1):
    p = np.linspace(p0, p1, len(m))
    l = np.cos((p + 1) * np.pi / 4)
    r = np.sin((p + 1) * np.pi / 4)
    return np.stack([m * l * 1.41, m * r * 1.41], 1)


def db(x):
    return 10 ** (x / 20)


# ---------------- biblioteca ----------------
def s_whoosh(d=0.5, f0=400, f1=2600, pico=.55, pan=(-.3, .3)):
    m = ruido_filtrado(d, f0, f1, bw=.7) * env_ad(int(d * SR), pico, 2.2)
    return varre_pan(m, *pan)


def s_clique(f=3200, d=.035):
    n = int(d * SR)
    t = np.arange(n) / SR
    m = ruido_filtrado(d, f, f, bw=.5) * np.exp(-t / .004)
    m += .5 * np.sin(2 * np.pi * f * .6 * t) * np.exp(-t / .008)
    return estereo(m / np.max(np.abs(m)))


def s_tick(f=2400):
    return s_clique(f, .02) * .7


def s_thud(f0=120, f1=60, d=.25):
    m = seno(d, f0, f1, dec=.06)
    n = int(.03 * SR)
    m[:n] += ruido_filtrado(.03, 900, 300, bw=1.0) * np.linspace(1, 0, n) * .5
    return estereo(m / np.max(np.abs(m)))


def s_impacto(d=2.2):
    n = int(d * SR)
    t = np.arange(n) / SR
    sub = seno(d, 70, 32, dec=.55)
    corpo = ruido_filtrado(d, 260, 90, bw=1.2) * np.exp(-t / .18)
    ar = ruido_filtrado(d, 5000, 2500, bw=1.0) * np.exp(-t / .5) * .18
    m = sub * 1.0 + corpo * .55 + ar
    m[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))
    st = estereo(m / np.max(np.abs(m)))
    # cauda larga: decorrelação leve entre os canais
    cauda = ruido_filtrado(d, 1800, 600, bw=1.4) * np.exp(-t / .7) * .08
    st[:, 0] += cauda
    st[:, 1] += np.roll(cauda, 900)
    return st


def s_riser(d=.9):
    n = int(d * SR)
    x = np.linspace(0, 1, n)
    m = ruido_filtrado(d, 300, 7000, bw=.6) * x ** 2.6
    m += seno(d, 110, 440) * x ** 3 * .25
    m[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR))
    return varre_pan(m / np.max(np.abs(m)), -.4, .4)


def s_sel():
    """seleção: clique seco + tom curto + baque leve (o 'parou' da roleta)."""
    n = int(.4 * SR)
    t = np.arange(n) / SR
    tom = np.sin(2 * np.pi * 660 * t) * np.exp(-t / .07) * .35 + np.sin(2 * np.pi * 1320 * t) * np.exp(-t / .04) * .12
    out = estereo(tom)
    c = s_clique(2800, .04)
    out[:len(c)] += c
    th = s_thud(140, 80, .35) * .45
    out[:len(th)] += th
    return out


def s_odo(d=1.8, n=5):
    """dígitos girando: ticks que vão espaçando junto com o odômetro, e um clique quando para."""
    out = np.zeros((int((d + .3) * SR), 2))
    passos = 14
    for k in range(passos):
        tt = d * .9 * (1 - (1 - k / passos) ** .55)
        i = int(tt * SR)
        tk = s_tick(2200 + 300 * (k % 3)) * (1 - .5 * k / passos)
        out[i:i + len(tk)] += tk[:len(out) - i]
    fim = s_clique(2600, .05) * 1.1
    i = int(d * .92 * SR)
    out[i:i + len(fim)] += fim[:len(out) - i]
    return out


def s_foto():
    """foto pousando: 'clac' de obturador curto + baque leve de papel."""
    a = s_clique(4200, .03)
    b = s_clique(3000, .03) * .7
    out = np.zeros((int(.3 * SR), 2))
    out[:len(a)] += a
    out[int(.045 * SR):int(.045 * SR) + len(b)] += b
    th = s_thud(180, 90, .2) * .5
    out[int(.05 * SR):int(.05 * SR) + len(th)] += th
    return out


def s_tok():
    """tique macio e grave (madeira abafada) — troca de ano"""
    d = .07
    m = seno(d, 520, 380, dec=.018) * .8 + seno(d, 1040, 760, dec=.008) * .15
    return estereo(m, 0)


def s_sino():
    """nota suave e redonda — ano escolhido"""
    d = 1.4
    m = seno(d, 660, dec=.45) * .6 + seno(d, 990, dec=.3) * .18 + seno(d, 1320, dec=.18) * .06
    n = len(m); a = int(.008 * SR); m[:a] *= np.linspace(0, 1, a)
    return estereo(m, 0)


def s_ar(d=.6):
    """sopro de ar bem filtrado (sem chiado agudo)"""
    return s_whoosh(d, 250, 900, .5, (-.12, .12))


def s_swell(d=.9):
    """ondulação grave que cresce e some — expansão do 2026"""
    return s_whoosh(d, 120, 700, .8, (-.08, .08)) * .9


SONS = {
    'tok': lambda e: s_tok(),
    'sel': lambda e: s_sino(),
    'ar': lambda e: s_ar(),
    'swell': lambda e: s_swell(e.get('dur', .9)),
}

# volume de cada tipo (dB) — tudo leve, só para dar movimento
NIVEL = {'tok': -10, 'sel': -12, 'ar': -9, 'swell': -6}
PICO_FINAL = -18   # dBFS: o efeito mais alto fica baixinho
PICO_COM_MUSICA = -15   # com trilha: efeitos por baixo da música, só um toque


def main():
    eventos = json.load(open(sys.argv[1]))
    dur = float(sys.argv[2])
    saida = sys.argv[3]
    bus = np.zeros((int((dur + 3) * SR), 2))
    cache = {}
    for e in eventos:
        tipo = e['tipo']
        chave = (tipo, e.get('dur'), e.get('n'))
        if chave not in cache:
            cache[chave] = SONS[tipo](e)
        s = cache[chave] * db(NIVEL.get(tipo, -14)) * e.get('g', 1)
        i = int(e['t'] * SR)
        j = min(len(bus), i + len(s))
        bus[i:j] += s[:j - i]
    # reverb curto (sala) para colar tudo
    n_ir = int(1.1 * SR)
    t = np.arange(n_ir) / SR
    ir_l = rng.standard_normal(n_ir) * np.exp(-t / .28)
    ir_r = rng.standard_normal(n_ir) * np.exp(-t / .28)
    ir_l[:int(.012 * SR)] = 0
    ir_r[:int(.017 * SR)] = 0
    nfft = 1 << int(np.ceil(np.log2(len(bus) + n_ir)))
    wet = np.stack([np.fft.irfft(np.fft.rfft(bus[:, 0], nfft) * np.fft.rfft(ir_l, nfft), nfft)[:len(bus)],
                    np.fft.irfft(np.fft.rfft(bus[:, 1], nfft) * np.fft.rfft(ir_r, nfft), nfft)[:len(bus)]], 1)
    wet *= np.max(np.abs(bus)) / (np.max(np.abs(wet)) + 1e-9)
    mix = bus + wet * .22
    mix = mix[:int(dur * SR)]
    pico = np.max(np.abs(mix))
    musica = sys.argv[4] if len(sys.argv) > 4 else None
    mix *= db(PICO_FINAL if not musica else PICO_COM_MUSICA) / (pico + 1e-9)
    if musica:   # trilha já remixada na duração do vídeo (musica.py)
        w = wave.open(musica)
        mus = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(float) / 32768
        n = min(len(mix), len(mus)); mix = mix[:n] + mus[:n]
        pk = np.max(np.abs(mix))
        if pk > db(-1): mix *= db(-1) / pk
    pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open(saida, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f'{len(eventos)} efeitos, pico {20*np.log10(np.max(np.abs(mix))+1e-9):.1f} dBFS → {saida}')


if __name__ == '__main__':
    main()
