#!/bin/bash
# t.sh <script> names... : draws tests three at a time and shows any errors
s=$1; shift; mkdir -p out; for g in "$@"; do timeout 270 bash go.sh $s ${g//,/ } test > out/log_${g%%,*}.txt 2>&1 & done; wait
for g in "$@"; do f=out/log_${g%%,*}.txt; grep -A9 "Traceback" $f | cut -c1-240 | head -12; grep -h "made\|drawn\|locks" $f; done
