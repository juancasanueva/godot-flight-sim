#!/usr/bin/env bash
# Print the Blender script of one kit: landmarks, monuments, modern or life.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=${1:?usage: payload.sh landmarks|monuments|modern|life}
sed '/^stone = paint/,$d' models/nyc/landmarks.py
case $kit in
landmarks) sed -n '/^const BRIDGES := /,$ { s/^const BRIDGES := /bridges = /; p; }' scenery/paris/landmarks/reserves.gd ;;
modern) sed '/^def pantheon/,$d' models/paris/monuments.py ;;
monuments | life) ;;
*) echo "unknown kit: $kit" >&2; exit 2 ;;
esac
cat "models/paris/$kit.py"
