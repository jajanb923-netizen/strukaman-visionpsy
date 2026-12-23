#!/usr/bin/env bash
# Build pinned llama.cpp (CPU) + download VisionPsy2-850M GGUF pair.
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x llama.cpp/build_cpu/bin/llama-server ]; then
  git clone --depth 1 --branch b11938 https://github.com/ggml-org/llama.cpp llama.cpp
  cmake -S llama.cpp -B llama.cpp/build_cpu -DCMAKE_BUILD_TYPE=Release \
    -DGGML_CUDA=OFF -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_TESTS=OFF
  cmake --build llama.cpp/build_cpu --target llama-server llama-mtmd-cli -j"$(nproc)"
fi
mkdir -p models
base=https://huggingface.co/qvac/VisionPsy2-850M-GGUF/resolve/main
[ -s models/VisionPsy2-850M-q4_k_m-imat.gguf ] || curl -L --fail -o models/VisionPsy2-850M-q4_k_m-imat.gguf $base/VisionPsy2-850M-q4_k_m-imat.gguf
[ -s models/mmproj-VisionPsy2-850M-q8.gguf ] || curl -L --fail -o models/mmproj-VisionPsy2-850M-q8.gguf $base/mmproj-VisionPsy2-850M-q8.gguf
pip install pillow 2>/dev/null || true
echo "Setup done. Run ./run.sh"
