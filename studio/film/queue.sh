#!/bin/bash
cd "$(dirname "$0")"; until grep -q "^end " out/render_christmas.txt && [ $(wc -l < out/render_christmas.txt) -ge 18 ]; do sleep 5; done
for s in creation noah david; do bash render.sh $s > out/render_$s.txt 2>&1; done; echo ALL DRAWN
