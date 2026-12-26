#!/bin/bash
# render.sh <story> [shots…]: draws whole scenes at full size, two at a time; finished frames are kept
cd "$(dirname "$0")"; st=$1; shift; N="$*"; [ -z "$N" ] && N=$(python -c "import json;print(*[s['id'] for s in json.load(open('kit/time.json',encoding='utf8'))['$st']['shots']])")
printf '%s\n' $N | xargs -P 2 -I{} sh -c "bash go.sh film.py $st {} s=20 > out/r_${st}_{}.txt 2>&1; echo {} \$(ls out/$st/{} 2>/dev/null | wc -l) \$(date +%H:%M)"
