#!/usr/bin/env bash
# One-time setup for all three voices:
#  - female (base):    vendors jaywalnut310/vits, builds its Cython
#                       extension, downloads the Dragneel/nepali-vits-tts
#                       checkpoint (~420MB).
#  - female (natural):  downloads the waglesameer5/nepali-tts-v1
#                       FastPitch+HiFiGAN checkpoint (~1.6GB).
#  - male:              downloaded automatically on first run by
#                       transformers (no setup needed here).
#
# Run this with the SAME Python you'll run app.py with (the Cython
# extension is ABI-specific to that interpreter's version).
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON="${PYTHON:-.venv/bin/python3}"
command -v "$PYTHON" > /dev/null 2>&1 || PYTHON="python3"

if [ ! -d vendor/vits ]; then
  echo "==> Cloning jaywalnut310/vits..."
  git clone --depth 1 https://github.com/jaywalnut310/vits.git vendor/vits
  rm -rf vendor/vits/.git
fi

if ! compgen -G "vendor/vits/monotonic_align/monotonic_align/core*.so" > /dev/null; then
  echo "==> Building monotonic_align Cython extension..."
  "$PYTHON" -m pip show cython > /dev/null 2>&1 || "$PYTHON" -m pip install cython
  (
    cd vendor/vits/monotonic_align
    mkdir -p monotonic_align
    "$PYTHON" setup.py build_ext --inplace
  )
fi

mkdir -p models/nepali-vits-tts
(
  cd models/nepali-vits-tts
  for f in G_100000.pth nepali_base.json nepali_symbols.py nepali_cleaners.py; do
    if [ ! -f "$f" ]; then
      echo "==> Downloading $f..."
      curl -sL -o "$f" "https://huggingface.co/Dragneel/nepali-vits-tts/resolve/main/$f"
    fi
  done
)

mkdir -p models/nepali-fastpitch-v1
(
  cd models/nepali-fastpitch-v1
  for f in nepali-v1-fastpitch-checkpoint_1670000.pth nepali-v1-fastpitch-config.json \
           nepali-v1-fastpitch-speakers.pth nepali-v1-hifigan-best_model.pth nepali-v1-hifigan-config.json; do
    if [ ! -f "$f" ]; then
      echo "==> Downloading $f (this one's large)..."
      curl -sL -o "$f" "https://huggingface.co/waglesameer5/nepali-tts-v1/resolve/main/$f"
    fi
  done
)

echo "==> Done. Run the app with: $PYTHON app.py"
