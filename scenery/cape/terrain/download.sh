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
    for x in {2256..2261}; do
        for y in {2456..2461}; do echo "$x $y png"; done
    done
    for x in {9024..9047}; do
        for y in {9824..9847}; do echo "$x $y pbf"; done
    done
} | xargs -P 6 -n3 bash -c 'fetch "$@"' _

# A single 34HBH acquisition spans the playable rectangle. Check the original
# before extracting interleaved RGB for the fixed UTM transform in photos.gd.
if [[ ! -s TCI.tif ]]; then
    curl -q -fsS --retry 2 --max-time 300 \
        https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/34/H/BH/2026/12/S2C_34HBH_20261210_0_L2A/TCI.tif \
        -o TCI.tif.part
    mv TCI.tif.part TCI.tif
fi
echo '71dcdb41325cc44151156a3e4af1a885faf41d98b4e2f5e686aee0ca39a80af9  TCI.tif' | sha256sum --check
vips rawsave TCI.tif TCI.raw
