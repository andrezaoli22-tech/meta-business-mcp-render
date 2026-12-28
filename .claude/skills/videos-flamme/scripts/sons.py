"""Efeitos sonoros sintetizados (nenhum áudio de terceiros)."""
import numpy as np
SR = 44100
rng = np.random.default_rng(11)

def _t(d): return np.arange(int(d * SR)) / SR
def _suavizar(x, n): return np.convolve(x, np.ones(n) / n, mode="same")
def _nota(f, d, queda): u = _t(d); return np.sin(2*np.pi*f*u) * np.exp(-u*queda) * np.minimum(1, u/0.003)
def _somar(partes):
    n = max(int(i*SR) + len(x) for i, x in partes); y = np.zeros(n)
    for i, x in partes: a = int(i*SR); y[a:a+len(x)] += x
    return y

def whoosh():   # troca de cena / movimento de câmera
    u = _t(0.45); r = _suavizar(rng.standard_normal(len(u)), 24)
    return 0.9 * r * np.sin(np.pi*u/0.45)**2
def pop():      # cartão ou selo entrando
    u = _t(0.12); return 0.32*np.sin(2*np.pi*(500+2200*u)*u)*np.exp(-u*30)
def clique():   # itens em sequência
    u = _t(0.05); return 0.25*np.sin(2*np.pi*1700*u)*np.exp(-u*90)
def tecla():    # digitação do comentário
    u = _t(0.035); return 0.3*_suavizar(rng.standard_normal(len(u)), 4)*np.exp(-u*130)
def ding():     # acerto
    return _somar([(0, 0.22*_nota(1318.5, 0.7, 6)), (0.08, 0.22*_nota(1975.5, 0.7, 6))])
def erro():     # algo deu errado
    return _somar([(0, 0.3*_nota(311, 0.18, 9)), (0.13, 0.3*_nota(233, 0.3, 8))])
def impacto():  # frase forte
    u = _t(0.55); grave = np.sin(2*np.pi*(95*u - 55*u*u))*np.exp(-u*7)
    return 0.6*grave + 0.12*_suavizar(rng.standard_normal(len(u)), 60)*np.exp(-u*14)*6
def subida():   # tensão antes da revelação
    u = _t(0.9); r = _suavizar(rng.standard_normal(len(u)), 10)
    return (0.35*r + 0.1*np.sin(2*np.pi*(220*u + 420*u*u))) * (u/0.9)**2
def moeda():    # venda
    return _somar([(0, 0.2*_nota(988, 0.09, 18)), (0.07, 0.25*_nota(1319, 0.55, 7)), (0.07, 0.1*_nota(2637, 0.4, 10))])
def brilho():   # descoberta / segredo
    return _somar([(i*0.06, 0.12*_nota(f, 0.4, 9)) for i, f in enumerate([1047, 1319, 1568, 2093, 2637])])

SONS = {f.__name__: f for f in (whoosh, pop, clique, tecla, ding, erro, impacto, subida, moeda, brilho)}
