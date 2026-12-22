#!/usr/bin/env bash
# Print the Blender script of one kit: landmarks, monuments, modern or life.
# Stops before printing anything when a source no longer has the expected marker.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=${1:?usage: payload.sh landmarks|monuments|modern|life}

need() { grep -q "$1" "$2" || { echo "no $1 in $2" >&2; exit 3; }; }

case $kit in landmarks | monuments | modern | life) ;; *) echo "unknown kit: $kit" >&2; exit 2 ;; esac
need '^stone = paint' models/nyc/landmarks.py
need '^const BRIDGES := ' scenery/paris/landmarks/reserves.gd
need '^def pantheon' models/paris/monuments.py

sed '/^stone = paint/,$d' models/nyc/landmarks.py
case $kit in
landmarks) sed -n '/^const BRIDGES := /,$ { s/^const BRIDGES := /bridges = /; p; }' scenery/paris/landmarks/reserves.gd ;;
modern) sed '/^def pantheon/,$d' models/paris/monuments.py ;;
esac
cat "models/paris/$kit.py"
