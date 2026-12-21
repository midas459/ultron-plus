#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
MODEL_SIZE="${ULTRON_QWEN_SIZE:-1.5B}"
BASE="$HOME/ultron-local-ai"
mkdir -p "$BASE/models"
pkg update -y
pkg install -y git cmake clang make curl
if [ ! -d "$BASE/llama.cpp/.git" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp "$BASE/llama.cpp"
else
  git -C "$BASE/llama.cpp" pull --ff-only
fi
cmake -S "$BASE/llama.cpp" -B "$BASE/llama.cpp/build" \
  -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF
cmake --build "$BASE/llama.cpp/build" --config Release -j 1 --target llama-server
if [ "$MODEL_SIZE" = "0.5B" ]; then
  REPO="bartowski/Qwen2.5-0.5B-Instruct-GGUF"
  FILE="Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
elif [ "$MODEL_SIZE" = "1.5B" ]; then
  REPO="bartowski/Qwen2.5-1.5B-Instruct-GGUF"
  FILE="Qwen2.5-1.5B-Instruct-Q4_K_M.gguf"
else
  echo "ULTRON_QWEN_SIZE must be 0.5B or 1.5B" >&2
  exit 2
fi
if [ ! -s "$BASE/models/$FILE" ]; then
  curl -fL --retry 3 "https://huggingface.co/$REPO/resolve/main/$FILE" -o "$BASE/models/$FILE"
fi
cat > "$BASE/start-qwen.sh" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec "$BASE/llama.cpp/build/bin/llama-server" -m "$BASE/models/$FILE" -c 2048 -t 4 --host 127.0.0.1 --port 8080
EOF
chmod +x "$BASE/start-qwen.sh"
echo "Local Qwen installed. Start it with: $BASE/start-qwen.sh"
echo "Keep this Termux session running, then start ULTRON PLUS in another session."
