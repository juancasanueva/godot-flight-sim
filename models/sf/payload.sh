#!/usr/bin/env bash
# Print the Blender script of one kit: downtown, monuments, bay, gate or life.
# Stops before printing anything when a source no longer has the expected marker.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=${1:?usage: payload.sh downtown|monuments|bay|gate|life}

need() { grep -q "$1" "$2" || { echo "no $1 in $2" >&2; exit 3; }; }

case $kit in downtown | monuments | bay | gate | life) ;; *) echo "unknown kit: $kit" >&2; exit 2 ;; esac
need '^stone = paint' models/nyc/landmarks.py
need '^def pantheon' models/paris/monuments.py

sed '/^stone = paint/,$d' models/nyc/landmarks.py
sed '/^def pantheon/,$d' models/paris/monuments.py
cat models/nyc/kit.py "models/sf/$kit.py"
