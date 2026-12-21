"""Rebuild Cape Town International's offline airside plan from local OSM XML."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "airport"))
import mapped_apron as apron


def project(lon, lat):
    return apron.project(lon, lat, (18.604, -33.974), 8117)


def chart(output, pavement):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="2304" height="3584" '
           'viewBox="-1280 -1792 2304 3584" stroke-linecap="round" stroke-linejoin="round">'
           f'{pavement}</svg>')
    subprocess.run(["rsvg-convert", "-o", output], input=svg.encode(), check=True)


def bake(source, airside):
    tree = ET.parse(source)
    nodes = {e.get("id"): project(e.get("lon"), e.get("lat")) for e in tree.findall("node")}
    ways = {e.get("id"): [nodes[n.get("ref")] for n in e.findall("nd")]
            for e in tree.findall("way")}
    # Apron A shares a section of the domestic terminal wall.
    edge, wall = ways["566881042"], ways["566881041"]
    if edge[0] != wall[0] or edge[-1] != wall[-1]:
        raise ValueError("Check Apron A outer ways")
    aprons = [edge + wall[::-1]]
    taxi, leads, stops, roads, lots = [], [], [], [], []
    for element in tree.findall("way"):
        tags = {t.get("k"): t.get("v") for t in element.findall("tag")}
        path = ways[element.get("id")]
        kind = tags.get("aeroway")
        if kind in ("taxiway", "taxilane"):
            taxi.append(path)
        elif kind == "apron" and path[0] == path[-1]:
            aprons.append(path)
        elif kind == "parking_position":
            leads.append(path)
            # At FACT, long A/B/C leads run from the spine to the stop.
            # Only mark the apron on short maintenance and service leads.
            if tags.get("ref") and abs(path[0]-path[-1]) >= 80:
                back = path[-2] - path[-1]
                stops.append((tags["ref"], path[-1], back / abs(back)))
        elif tags.get("highway") in ("service", "unclassified", "tertiary", "secondary", "trunk"):
            roads.append(path)
        elif tags.get("amenity") == "parking" and path[0] == path[-1]:
            lots.append(path)
    # Match the shared jet circuit's exit, return and re-entry exactly.
    taxi.append(apron.return_lane(project(18.597500, -33.961399),
                                  project(18.610399, -33.972301), 128))
    data = apron.plan(stops, taxi, leads, json.loads((HERE / "fact_bounds.json").read_text()))
    (HERE / "fact.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    landside = "".join([
        '<mask id="fence">', apron.layer([ways["66024072"]], "ffffff", 2, "#fff"),
        '</mask><g mask="url(#fence)">', apron.layer(lots, "76777a", 1, "#737478"),
        apron.layer(roads, "ada89d", 9), apron.layer(roads, "53555a", 7),
        apron.layer(roads, "eeeeec", .8, dash="4 5"), "</g>",
    ])
    chart(HERE / "fact.png", apron.pavement(aprons, leads, landside, taxi))
    chart(airside, apron.pavement(aprons, leads, "", taxi))
    print(f'{len(taxi)} taxi paths, {len(aprons)} aprons, {len(leads)} lead-ins, '
          f'{len(data["stands"])} stands, {sum(s[3] > 0 for s in data["stands"])} bridges, '
          f'{len(data["lights"])} lights')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("airside", type=Path, help="temporary airside-only PNG for road mask")
    args = parser.parse_args()
    bake(args.source, args.airside)
