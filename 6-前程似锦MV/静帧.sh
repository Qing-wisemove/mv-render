#!/bin/bash
# 用法：bash 静帧.sh 名字 列数 时刻…   → 工程/out/stills/名字.jpg
cd "$(dirname "$0")"
for f in 工程/qc_*.js 工程/faces.js 工程/hug.js 工程/scene.js; do node --check $f & done; wait
python -X utf8 tools/卡点表.py >/dev/null || exit 1
timeout 100 python -X utf8 tools/静帧.py "$@" </dev/null
