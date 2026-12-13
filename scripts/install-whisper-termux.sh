#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PREFIX="$HOME/.local"
SRC="$PREFIX/src/whisper.cpp"
MODEL_DIR="$ROOT/models"
echo "== Cyn / whisper.cpp setup for Termux =="
mkdir -p "$PREFIX/src" "$MODEL_DIR"
if [ ! -d "$SRC/.git" ]; then
  git clone https://github.com/ggml-org/whisper.cpp.git "$SRC"
else
  git -C "$SRC" pull --ff-only
fi
cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_TESTS=OFF -DWHISPER_BUILD_EXAMPLES=ON
cmake --build "$SRC/build" --config Release -j2
if [ ! -f "$MODEL_DIR/ggml-tiny-q5_1.bin" ]; then
  bash "$SRC/models/download-ggml-model.sh" tiny-q5_1 "$MODEL_DIR"
fi
ENV_FILE="$ROOT/.env"
if [ -f "$ENV_FILE" ]; then
  sed -i '/^WHISPER_CPP_PATH=/d; /^WHISPER_MODEL_PATH=/d' "$ENV_FILE"
  printf "\nWHISPER_CPP_PATH=%s\nWHISPER_MODEL_PATH=%s\n" "$SRC/build/bin/whisper-cli" "$MODEL_DIR/ggml-tiny-q5_1.bin" >> "$ENV_FILE"
  echo "Whisper paths saved in .env."
else
  echo "No .env file yet. Copy .env.example to .env, then add these lines:"
  printf "WHISPER_CPP_PATH=%s\nWHISPER_MODEL_PATH=%s\n" "$SRC/build/bin/whisper-cli" "$MODEL_DIR/ggml-tiny-q5_1.bin"
fi
echo "FFmpeg must be installed (pkg install ffmpeg)."
echo "Tiny Q5_1 is multilingual and detects French/English automatically."
