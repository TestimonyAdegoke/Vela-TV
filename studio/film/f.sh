#!/bin/bash
# f.sh <story> <shot> [options]: draws stills and shows only what matters
timeout 150 bash go.sh film.py "$@" > out/f_$1_$2.txt 2>&1; f=out/f_$1_$2.txt; grep -A16 "Traceback" $f | grep -v "\^\^" | grep -v "^    \(if\|mod\)" | cut -c1-230 | head -16; grep -E "^[A-Za-z]+Error" $f; grep "^SET\|^BUILT\|STILLS\|^DRAWN" $f | tr '\n' ' '; echo $1 $2
