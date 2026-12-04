#!/usr/bin/env bash
# Pipeline completo de entrega: PNG (+JPG) → camadas → PPTX editável → PDF → conferência do PPTX.
# Uso: bash exportar.sh designs/<projeto>/design.html [nome-do-arquivo] [--scale 2]
# Saída na pasta do HTML:
#   peca-NN.png / .jpg      artes finais
#   preview.png             todas lado a lado
#   <nome>.pptx             editável (Canva/Google Slides/PowerPoint/Keynote) — 1 por tamanho se houver vários
#   <nome>.pdf              PDF com as artes em alta (Figma, Canva, impressão)
#   conferencia/            PPTX renderizado pelo LibreOffice + comparação com o PNG original
set -euo pipefail
HTML="$1"; shift || true
NOME="${1:-}"; [[ "$NOME" == --* || -z "$NOME" ]] && NOME="$(basename "$(dirname "$HTML")")" || shift || true
SCALE="1"; [[ "${1:-}" == "--scale" ]] && SCALE="$2"
DIR="$(cd "$(dirname "$0")" && pwd)"
PASTA="$(cd "$(dirname "$HTML")" && pwd)"

echo "== 1/5 render"
node "$DIR/render.mjs" "$HTML" --scale "$SCALE" --jpg
echo "== 2/5 camadas"
node "$DIR/extract_layout.mjs" "$HTML"
echo "== 3/5 pptx"
python3 "$DIR/build_pptx.py" "$PASTA/export/layout.json" "$PASTA/$NOME.pptx"
echo "== 4/5 pdf"
python3 - "$PASTA" "$NOME" <<'EOF'
import sys, glob, os
from PIL import Image
pasta, nome = sys.argv[1], sys.argv[2]
imgs = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(pasta, "peca-*.png")))]
imgs[0].save(os.path.join(pasta, nome + ".pdf"), save_all=True, append_images=imgs[1:], resolution=144)
print("PDF salvo em", os.path.join(pasta, nome + ".pdf"))
EOF
echo "== 5/5 conferência do PPTX (LibreOffice)"
rm -rf "$PASTA/fontes"; python3 "$DIR/instalar_fontes.py" --layout "$PASTA/export/layout.json" --copiar "$PASTA/fontes" || echo "aviso: não consegui baixar as fontes"
CONF="$PASTA/conferencia"; rm -rf "$CONF"; mkdir -p "$CONF"
if command -v soffice >/dev/null; then
  for PP in "$PASTA/$NOME"*.pptx; do
    soffice --headless --convert-to pdf --outdir "$CONF" "$PP" >/dev/null 2>&1 || true
  done
  i=0
  for PDF in "$CONF"/*.pdf; do
    [ -f "$PDF" ] || continue
    pdftoppm -png -r 96 "$PDF" "$CONF/$(basename "$PDF" .pdf)-pg" 2>/dev/null || true
  done
  n=0
  for PG in $(ls "$CONF"/*-pg-*.png 2>/dev/null | sort -V); do
    n=$((n+1)); ORIG="$PASTA/peca-$(printf %02d $n).png"
    [ -f "$ORIG" ] && python3 "$DIR/comparar.py" "$ORIG" "$PG" --modo copia --rotulos "ORIGINAL (PNG),PPTX (LibreOffice)" --out "$CONF/fidelidade-$(printf %02d $n)" | head -1 | sed "s/^/peça $n PPTX vs PNG: /"
  done
  echo "abra $CONF/fidelidade-*.png para ver onde o PPTX difere (nota ≥ 85 = ótimo; fontes ausentes no LibreOffice baixam a nota)"
else
  echo "LibreOffice ausente: confira o PPTX manualmente"
fi
echo "OK → $PASTA"
