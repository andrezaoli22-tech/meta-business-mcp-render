"""Confere se toda palavra de sincronização do roteiro é falada na cena."""
import json, re, sys, pathlib
limpa = lambda x: re.sub(r"[\W_]", "", x.lower())
for d in sys.argv[1:]:
    d = pathlib.Path(d)
    for c in json.loads((d/"roteiro.json").read_text())["cenas"]:
        falas = [limpa(w) for w in c["fala"].split()]
        for v in c.get("visual", []):
            for w in [v.get("palavra"), v.get("ate")] + v.get("palavras", []):
                if w and limpa(w) not in falas: print(d.name, c["id"], "falta:", w)
