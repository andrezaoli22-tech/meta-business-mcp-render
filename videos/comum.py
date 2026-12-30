"""Atalhos para escrever roteiros por dia. Uso: from comum import *; ... gravar(V, mover)"""
import json, pathlib
def I(tipo, texto, top, **k): return {"tipo":tipo,"texto":texto,"top":top,**k}
def T(x, top=340, **k): return I("titulo",x,top,**k)
def S(x, top=250, **k): return I("selo",x,top,**k)
def N(x, top, **k): return I("numero",x,top,**k)
def C(nome, x, top, nosso=False, **k): return {**I("card",x,top,**k),"nome":nome,"nosso":nosso}
def L(linhas, palavras, top=540, **k): return {"tipo":"lista","linhas":linhas,"palavras":palavras,"palavra":palavras[0],"mais":-.3,"top":top,**k}
def K(p, top=800): return {"tipo":"confete","palavra":p,"top":top}
def c(i, fala, *v): return {"id":i,"fala":fala,"visual":list(v)}
def cta(fala, palavra, pergunta): return {"id":"cta","fala":fala,"fim":{"palavra":palavra,"pergunta":pergunta}}
def gravar(V):
    raiz = pathlib.Path(__file__).parent
    for slug,(mundo,titulo,cenas,legenda) in V.items():
        d = raiz/slug; d.mkdir(exist_ok=True)
        (d/"roteiro.json").write_text(json.dumps({"titulo":titulo,"arroba":"@flamme_mkt","mundo":mundo,"velocidade":1.50,"legenda":legenda,"cenas":cenas},ensure_ascii=False,indent=1))
        print(slug, sum(len(x["fala"].split()) for x in cenas))
