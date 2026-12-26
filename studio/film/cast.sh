#!/bin/bash
# Builds everyone in the films, four at a time
cd "$(dirname "$0")"; mkdir -p out kit/cast
N=$(sed -n "s/^ '\([a-z0-9]*\)':dict.*/\1/p; s/.*, '\([a-z0-9]*\)':dict.*/\1/p" people.py | sort -u)
[ -n "$1" ] && N="$*"
echo $N
printf '%s\n' $N | xargs -P 4 -I{} sh -c 'bash go.sh people.py {} test > out/log_{}.txt 2>&1; grep -q "drawn" out/log_{}.txt && echo ok {} || echo FAILED {}'
