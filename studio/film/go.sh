#!/bin/bash
# Runs a Blender script with the film kit's own settings folder: go.sh <script.py> [arguments]
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; export BLENDER_USER_RESOURCES="$D/kit/user"
s="$1"; shift; exec "$D/kit/blender/blender.exe" -b -noaudio --python-exit-code 3 -P "$D/$s" -- "$@"
