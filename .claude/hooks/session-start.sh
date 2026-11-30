#!/bin/bash
# セッション開始時に、open-code-review（コードレビュー道具）の本体 ocr を入れる。
# 「委任モード」は Claude 自身のモデルを使うので別の API キーは不要。版を固定し、失敗しても起動は止めない
set -euo pipefail
if ! command -v ocr >/dev/null 2>&1; then
  npm install -g @alibaba-group/open-code-review@1.14.4 >/dev/null 2>&1 || true
fi
