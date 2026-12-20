#!/usr/bin/env bash
# Populate a scratch directory with public source tiles. Reuses complete downloads.
set -euo pipefail
cd "${1:?supply an existing scratch directory}"
if [[ ! -s tiles ]]; then
    curl -fsS https://tiles.openfreemap.org/planet -o tiles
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
        core) url=https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/16/$y/$x ;;
        jpg) url=https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/14/$y/$x ;;
    esac
    curl --compressed -fsS --retry 2 --max-time 25 "$url" -o "$dest.part" && mv "$dest.part" "$dest"
}
export -f fetch
{
    for x in {1203..1209}; do
        for y in {1537..1542}; do echo "$x $y png"; done
    done
    for x in {4812..4839}; do
        for y in {6148..6171}; do echo "$x $y pbf"; echo "$x $y jpg"; done
    done
    for x in {19288..19311}; do
        for y in {24616..24647}; do echo "$x $y core"; done
    done
} | xargs -P 5 -n3 bash -c 'fetch "$@"' _
