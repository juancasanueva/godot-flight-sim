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
        core) url="https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX=16&TILECOL=$x&TILEROW=$y" ;;
        jpg) url="https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX=14&TILECOL=$x&TILEROW=$y" ;;
    esac
    curl -q --compressed -fsS --retry 2 --max-time 25 "$url" -o "$dest.part" && mv "$dest.part" "$dest"
}
export -f fetch
{
    for x in {2071..2078}; do
        for y in {1405..1412}; do echo "$x $y png"; done
    done
    for x in {8284..8315}; do
        for y in {5620..5651}; do echo "$x $y pbf"; echo "$x $y jpg"; done
    done
    for x in {33180..33211}; do
        for y in {22532..22555}; do echo "$x $y core"; done
    done
} | xargs -P 6 -n3 bash -c 'fetch "$@"' _
