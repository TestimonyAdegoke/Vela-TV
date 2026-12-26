#!/bin/bash
# Fetches the free tools and models the films are made with, into kit/ (not saved in git).
cd "$(dirname "$0")/kit/zip" || exit 1
g(){ [ -s "$1" ] || { curl -fsSL --retry 3 -m 1500 -o "$1.part" "$2" && mv "$1.part" "$1"; }; echo "$1 $(stat -c %s "$1" 2>/dev/null)"; }
MH=https://files.makehumancommunity.org/asset_packs
g blender.zip https://download.blender.org/release/Blender4.5/blender-4.5.9-windows-x64.zip &
g mpfb.zip https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip &
for p in makehuman_system_assets hair01 hats01 bodyparts01; do g $p.zip $MH/$p/${p}_cc0.zip & done
g farm.zip "https://opengameart.org/sites/default/files/Farm%20Animals%20by%20%40Quaternius.zip" &
wait
