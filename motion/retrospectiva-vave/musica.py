"""Remix da trilha para a duração exata do vídeo (numpy puro).

A música (~139 BPM) tem 8 compassos (LOOP_A → LOOP_B) que se repetem sem emenda
aparente. O trecho é repetido quantas vezes for preciso e a música desce suave
no fim, terminando junto com o vídeo.

uso: python3 musica.py entrada.wav duracao saida.wav
"""
import sys
import wave
import numpy as np

SR = 48000
LOOP_A, LOOP_B = 40.49, 54.29      # início/fim do trecho que se repete (mesma posição no compasso)
FIM_UTIL = 59.90                   # a gravação corta seco em 59,96 s
FADE_FIM = 4.5                     # s de descida no final
XF = .05                           # crossfade de cada emenda (s)
LUFS_ALVO = -15.0


def ler(p):
    w = wave.open(p)
    a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).astype(float) / 32768
    if w.getframerate() != SR:
        raise SystemExit('esperado 48 kHz')
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def alinhar(m, a, b, janela=.02):
    """ajusta o ponto a (±20 ms) para a forma de onda casar com a do ponto b"""
    n = int(.25 * SR); ref = m[int(b * SR):int(b * SR) + n, 0]
    melhor, lag = -1e9, 0
    for d in range(-int(janela * SR), int(janela * SR), 4):
        s = m[int(a * SR) + d:int(a * SR) + d + n, 0]
        c = np.dot(s, ref) / (np.linalg.norm(s) * np.linalg.norm(ref) + 1e-9)
        if c > melhor:
            melhor, lag = c, d
    return int(a * SR) + lag, int(b * SR)


def lufs(x):
    """loudness integrada aproximada (K-weighting simplificado + gate)"""
    from numpy.fft import rfft, irfft, rfftfreq
    n = len(x); N = 1 << int(np.ceil(np.log2(n)))
    f = rfftfreq(N, 1 / SR)
    hp = 1 / np.sqrt(1 + (38 / np.maximum(f, 1)) ** 4)
    sh = 1 + (10 ** (4 / 20) - 1) / (1 + (1500 / np.maximum(f, 1)) ** 2)
    y = np.stack([irfft(rfft(x[:, c], N) * hp * sh, N)[:n] for c in range(2)], 1)
    blk = int(.4 * SR); hop = int(.1 * SR)
    ms = np.array([np.mean(y[i:i + blk] ** 2) * 2 for i in range(0, n - blk, hop)])
    l = -0.691 + 10 * np.log10(ms + 1e-12)
    g = ms[l > -70]; rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(l > -70) & (l > rel)]
    return -0.691 + 10 * np.log10(g2.mean())


def remix(m, dur):
    ia, ib = alinhar(m, LOOP_A, LOOP_B)
    alvo = int(dur * SR); xf = int(XF * SR)
    ramp = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    out = m[:ib].copy()
    while len(out) < alvo:
        falta = alvo - len(out)
        fim = ib if falta > (int(FIM_UTIL * SR) - ia) else int(FIM_UTIL * SR)
        seg = m[ia:fim].copy()
        # emenda: fim do trecho anterior cruza com o começo do novo
        cauda = m[ib:ib + xf]
        seg[:xf] = seg[:xf] * ramp + cauda * ramp[::-1]
        out = np.concatenate([out, seg])
    out = out[:alvo]
    # entrada suave (a gravação começa com a música já tocando) e descida no fim
    fi = int(.25 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]
    ff = int(FADE_FIM * SR); out[-ff:] *= (np.cos(np.linspace(0, np.pi / 2, ff)) ** 1.6)[:, None]
    out *= 10 ** ((LUFS_ALVO - lufs(out)) / 20)
    return out


if __name__ == '__main__':
    m = ler(sys.argv[1]); dur = float(sys.argv[2])
    out = remix(m, dur)
    pk = np.max(np.abs(out))
    if pk > .89: out *= .89 / pk
    w = wave.open(sys.argv[3], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    print(f'música {dur:.2f}s, {lufs(out):.1f} LUFS, pico {20*np.log10(np.max(np.abs(out))):.1f} dBFS')
