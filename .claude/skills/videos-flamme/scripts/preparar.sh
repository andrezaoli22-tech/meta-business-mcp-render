#!/usr/bin/env bash
# Instala o que o motor precisa (uma vez por máquina/sessão).
set -euo pipefail
cd "$(dirname "$0")/.."
npm install --silent
pip install -q "sherpa-onnx==1.13.8" soundfile numpy
if [ ! -d .voz/vits-piper-pt_BR-faber-medium ]; then
  mkdir -p .voz
  curl -sSfL https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-faber-medium.tar.bz2 | tar xj -C .voz
fi
command -v ffmpeg >/dev/null || { echo "Falta o ffmpeg"; exit 1; }
node -e "require.resolve('playwright')" 2>/dev/null || NODE_PATH="$(npm root -g)" node -e "require('playwright')"
echo "pronto"
