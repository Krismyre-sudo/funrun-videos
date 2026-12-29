#!/bin/bash
# one-time setup in a new workspace
set -e; cd "$(dirname "$0")"
npm i --silent three@0.188.0 esbuild
pip install --break-system-packages -q kokoro-onnx soundfile sherpa-onnx playwright 2>/dev/null || true
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do [ -f $f ] || curl -sSLf -o $f $B/$f; done
[ -d w ] || { curl -sSLf -o w.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2; mkdir -p w; tar xjf w.tbz -C w; rm w.tbz; }
echo ready
