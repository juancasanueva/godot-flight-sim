#!/usr/bin/env bash
# Print the Blender script of one kit: midtown, downtown, boroughs or life.
# Stops before printing anything when a source no longer has the expected marker.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=${1:?usage: payload.sh midtown|downtown|boroughs|life}

need() { grep -q "$1" "$2" || { echo "no $1 in $2" >&2; exit 3; }; }

case $kit in midtown | downtown | boroughs | life) ;; *) echo "unknown kit: $kit" >&2; exit 2 ;; esac
need '^stone = paint' models/nyc/landmarks.py
need '^def pantheon' models/paris/monuments.py

sed '/^stone = paint/,$d' models/nyc/landmarks.py
sed '/^def pantheon/,$d' models/paris/monuments.py
cat models/nyc/kit.py "models/nyc/$kit.py"
