#!/usr/bin/env python3
"""Baixa do Google Fonts (TTF) as famílias usadas num design e instala no sistema.

Serve para: (1) o LibreOffice conferir o PPTX com a fonte certa; (2) entregar a pasta
fontes/ ao usuário, que pode subir os TTF no Canva (Kit de marca → Fontes) caso a fonte
não exista lá.
Uso:
  python3 instalar_fontes.py --layout designs/x/export/layout.json [--copiar designs/x/fontes]
  python3 instalar_fontes.py "Instrument Serif" "Inter" [--copiar pasta]
Fontes que não são do Google Fonts são ignoradas com aviso (use uma equivalente — veja references/tipografia.md).
"""
import argparse, json, os, re, shutil, subprocess, urllib.parse, urllib.request

DEST = os.path.expanduser("~/.local/share/fonts/designer-pro")
UA = "Mozilla/4.0"  # agente antigo → o Google devolve TTF em vez de WOFF2
GENERICAS = {"serif", "sans-serif", "monospace", "system-ui", "cursive", "fantasy", "Arial", "Helvetica", "Times New Roman", "Georgia"}


def baixa(familia):
    q = urllib.parse.quote(familia)
    url = f"https://fonts.googleapis.com/css2?family={q}:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;0,700;0,800;0,900;1,100;1,200;1,300;1,400;1,500;1,600;1,700;1,800;1,900"
    css = None
    for u in (url, f"https://fonts.googleapis.com/css2?family={q}:ital@0;1", f"https://fonts.googleapis.com/css2?family={q}"):
        try:
            css = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read().decode()
            break
        except Exception:
            continue
    if not css:
        print(f"  ✗ {familia}: não está no Google Fonts (ou sem rede)")
        return []
    arqs = []
    for bloco in re.findall(r"@font-face\s*{([^}]*)}", css):
        estilo = re.search(r"font-style:\s*(\w+)", bloco).group(1)
        peso = re.search(r"font-weight:\s*(\d+)", bloco).group(1)
        src = re.search(r"url\((https://[^)]+\.ttf)\)", bloco)
        if not src:
            continue
        nome = f"{familia.replace(' ', '')}-{peso}{'-italic' if estilo == 'italic' else ''}.ttf"
        dst = os.path.join(DEST, nome)
        if not os.path.exists(dst):
            urllib.request.urlretrieve(src.group(1), dst)
        arqs.append(dst)
    print(f"  ✓ {familia}: {len(arqs)} arquivo(s)")
    return arqs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("familias", nargs="*")
    ap.add_argument("--layout")
    ap.add_argument("--copiar")
    a = ap.parse_args()
    fams = set(a.familias)
    usados = set()  # (família, peso, itálico) realmente usados → só esses vão para a pasta do projeto
    if a.layout:
        data = json.load(open(a.layout))
        for p in data["pecas"]:
            for it in p["items"]:
                if it["tipo"] != "texto":
                    continue
                for r in it["runs"]:
                    if not r.get("br"):
                        fams.add(r["font"]); usados.add((r["font"], int(round(r["weight"] / 100.0)) * 100, bool(r.get("italic"))))
    fams -= GENERICAS
    os.makedirs(DEST, exist_ok=True)
    todos = []
    for f in sorted(fams):
        todos += baixa(f)
    subprocess.run(["fc-cache", "-f", DEST], capture_output=True)
    if a.copiar and todos:
        os.makedirs(a.copiar, exist_ok=True)
        escolhidos = set(todos)
        if usados:
            escolhidos = set()
            for fam, peso, ital in usados:
                cands = [t for t in todos if os.path.basename(t).startswith(fam.replace(" ", "") + "-") and t.endswith("-italic.ttf") == ital] or \
                        [t for t in todos if os.path.basename(t).startswith(fam.replace(" ", "") + "-")]
                if cands:
                    escolhidos.add(min(cands, key=lambda t: abs(int(re.search(r"-(\d+)", os.path.basename(t)).group(1)) - peso)))
        for t in escolhidos:
            shutil.copy(t, a.copiar)
        print(f"fontes copiadas para {a.copiar}")


if __name__ == "__main__":
    main()
