#!/usr/bin/env bash
# Populate a scratch directory with public source tiles. Reuses complete downloads.
set -euo pipefail
cd "${1:?supply an existing scratch directory}"
if [[ ! -s tiles ]]; then
    curl -q -fsS https://tiles.openfreemap.org/planet -o tiles
fi
template=$(python3 -c 'import json; print(json.load(open("tiles"))["tiles"][0])')
[[ $template =~ ^https://tiles.openfreemap.org/planet/[a-zA-Z0-9_-]+/\{z\}/\{x\}/\{y\}\.pbf$ ]]
export planet=${template%/\{z\}*}
fetch() {
    local x=$1 y=$2 type=$3 url dest=$1-$2.$3
    [[ -s $dest ]] && return
    case $type in
        png) url=https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/$x/$y.png ;;
        pbf) url=$planet/14/$x/$y.pbf ;;
    esac
    curl -q --compressed -fsS --retry 2 --max-time 25 "$url" -o "$dest.part" && mv "$dest.part" "$dest"
}
export -f fetch
{
    for x in {1553..1558}; do
        for y in {2313..2318}; do echo "$x $y png"; done
    done
    for x in {6212..6235}; do
        for y in {9252..9275}; do echo "$x $y pbf"; done
    done
} | xargs -P 6 -n3 bash -c 'fetch "$@"' _

# A single 23KPQ acquisition spans the playable rectangle. Check the original
# before extracting interleaved RGB for the fixed UTM transform in photos.gd.
if [[ ! -s TCI.tif ]]; then
    curl -q -fsS --retry 2 --max-time 300 \
        https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/23/K/PQ/2026/9/S2B_23KPQ_20260904_0_L2A/TCI.tif \
        -o TCI.tif.part
    mv TCI.tif.part TCI.tif
fi
echo 'e64e3754435767afb9dafa622e99a686c74f52085b874d84d5305b37a59ae003  TCI.tif' | sha256sum --check
vips rawsave TCI.tif TCI.raw
