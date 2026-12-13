#!/bin/sh
set -eu
pip install --no-cache-dir -r backend/render-requirements.txt
mkdir -p runtime
url=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
curl --retry 3 -fsSL "$url/onnx/model_quint8_avx2.onnx" -o runtime/minilm.onnx
curl --retry 3 -fsSL "$url/tokenizer.json" -o runtime/tokenizer.json
sha256sum -c backend/render-assets.sha256
