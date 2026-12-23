#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="$PWD/llama.cpp/build_cpu/bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
./llama.cpp/build_cpu/bin/llama-server \
  -m models/VisionPsy2-850M-q4_k_m-imat.gguf \
  --mmproj models/mmproj-VisionPsy2-850M-q8.gguf \
  --jinja --chat-template-kwargs '{"enable_thinking":false}' \
  --host 127.0.0.1 --port 8080 -c 8192 -t 4 &
trap 'kill %1' EXIT
for i in $(seq 1 60); do curl -sf http://127.0.0.1:8080/health >/dev/null && break; sleep 2; done
python3 src/web.py
