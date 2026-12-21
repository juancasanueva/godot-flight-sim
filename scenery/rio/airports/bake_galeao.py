"""Rebuild Galeão's offline pavement and apron plan. See GALEAO.md."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "airport"))
import mapped_apron as apron

BOUNDS = HERE.parents[2] / "models/rio/galeao_bounds.json"
ORIGIN = -43.2496, -22.8166
WEST, NORTH, WIDTH, HEIGHT = -1664, -3072, 5376, 5120


def project(lon, lat):
    return apron.project(lon, lat, ORIGIN, 9012)


def outline(parts):
    # The airport fence and both southern apron relations have split
    # outlines. Members aren't ordered and may run in either direction.
    chain = parts.pop()[:]
    while parts:
        for i, ids in enumerate(parts):
            if chain[-1] == ids[0]:
                chain.extend(ids[1:])
            elif chain[-1] == ids[-1]:
                chain.extend(ids[-2::-1])
            else:
                continue
            parts.pop(i)
            break
        else:
            raise ValueError("Incomplete airport outline")
    if chain[0] != chain[-1]:
        raise ValueError("Unclosed airport outline")
    return chain


def shoreline(ways):
    # Follow the island's directed coastline from the north back around
    # to the east. Close the polygon beyond the chart, not across the bay.
    coast = {ids[0]: ids for tags, ids in ways.values()
             if tags.get("natural") == "coastline" and ids[0] != ids[-1]}
    east = WEST + WIDTH
    path = next(ids[:] for start, ids in coast.items()
                if start.real > east and start.imag < 0)
    while path[-1].real < east:
        path.extend(coast.pop(path[-1])[1:])
    return path


def survey(source):
    nodes, ways, stops, gates = {}, {}, {}, []
    boundary, aprons = [], []
    for element in ET.parse(source).getroot():
        key = element.get("id")
        tags = {t.get("k"): t.get("v") for t in element.findall("tag")}
        kind = tags.get("aeroway")
        if element.tag == "node":
            p = nodes[key] = project(element.get("lon"), element.get("lat"))
            if kind == "parking_position":
                stops[p] = tags.get("ref", "")
            elif kind == "gate":
                gates.append(p)
        elif element.tag == "way":
            path = [nodes[n.get("ref")] for n in element.findall("nd")]
            ways[key] = tags, path
            if kind == "apron" and path[0] == path[-1]:
                aprons.append(path)
        elif element.tag == "relation" and (kind == "apron" or tags.get("icao") == "SBGL"):
            outer = [ways[m.get("ref")][1] for m in element.findall("member")
                     if m.get("type") == "way" and m.get("role") == "outer"]
            if kind == "apron":
                aprons.append(outline(outer))
            else:
                boundary = outline(outer)
    if not boundary:
        raise ValueError("Missing SBGL aerodrome relation")
    return ways, boundary, aprons, stops, gates


def stand_stops(leads, tagged):
    stops = []
    for path in leads:
        # A lead can start (1) or end (22) at the stop. Small maintenance
        # bays and untagged branches get paint but no airliner or sign.
        if abs(path[0] - path[-1]) < 50:
            continue
        if path[-1] in tagged:
            path = path[::-1]
        stop = path[0]
        ref = tagged.get(stop, "")
        delta = path[1] - stop
        if not ref.isdecimal() or abs(delta) < 1:
            continue
        # Neighbouring alternatives can share one stop board.
        if all(abs(stop - p) > 14 for _, p, _ in stops):
            stops.append((ref, stop, delta / abs(delta)))
    return stops


def landside(ways, boundary):
    roads = defaultdict(list)
    lots, access = [], []
    for tags, path in ways.values():
        if tags.get("name") == "Avenida Vinte de Janeiro" and min(p.imag for p in path) < 610:
            access.append(path)
        if tags.get("amenity") == "parking" and "building" not in tags and path[0] == path[-1]:
            lots.append(path)
        kind = tags.get("highway")
        if kind == "service":
            width = 5 if tags.get("service") == "parking_aisle" else 7
        elif kind in ("tertiary", "tertiary_link", "unclassified", "secondary",
                      "secondary_link", "busway", "motorway_link", "motorway", "trunk"):
            width = max(7, 4 * int(tags.get("lanes", 2)))
        else:
            continue
        roads[width].append(path)

    # The fence excludes the terminal forecourts. Cover the approach
    # corridor up to the interchange, and overlap city streets by 25 m.
    svg = ['<mask id="field">', apron.layer([boundary], "ffffff", 50, "#fff"),
           apron.layer(access, "ffffff", 360),
           '</mask><g mask="url(#field)">', apron.layer(lots, "76777a", 2, "#737478")]
    for color, margin in (("9b9991", 2), ("53555a", 0)):
        for width, paths in roads.items():
            svg.append(apron.layer(paths, color, width + margin))
    for width, paths in roads.items():
        if width >= 7:
            svg.append(apron.layer(paths, "eeeeec", .8, dash="4 5"))
    svg.append("</g>")
    return "".join(svg)


def chart(output, pavement, coast):
    points = " ".join(f"{p.real},{p.imag}" for p in coast)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
           f'viewBox="{WEST} {NORTH} {WIDTH} {HEIGHT}" stroke-linecap="round" stroke-linejoin="round">'
           f'<clipPath id="island"><polygon points="{points}"/></clipPath>'
           f'<g clip-path="url(#island)">{pavement}</g></svg>')
    subprocess.run(["rsvg-convert", "-o", output], input=svg.encode(), check=True)


def bake(source, bounds, airside, output=HERE):
    ways, boundary, aprons, tagged, gates = survey(source)
    taxi = [p for tags, p in ways.values() if tags.get("aeroway") in ("taxiway", "taxilane")]
    leads = [p for tags, p in ways.values() if tags.get("aeroway") == "parking_position"]
    stops = stand_stops(leads, tagged)
    # Match the 10/28 circuit's exit station, return lane and re-entry.
    taxi.append(apron.return_lane(project(-43.255199, -22.801800),
                                  project(-43.217701, -22.792200), -142))
    data = apron.plan(stops, taxi, leads, json.loads(bounds.read_text()))
    for stand in data["stands"]:
        x, z, yaw, length = stand
        if length:
            back = complex(math.sin(yaw), math.cos(yaw))
            anchor = complex(x, z) + (5.2j - 13.55 - length) * back
            if not any(abs(anchor - gate) < 35 for gate in gates):
                stand[3] = 0

    coast = shoreline(ways)
    roads = landside(ways, boundary)
    chart(output / "galeao.png", apron.pavement(aprons, leads, roads, taxi), coast)
    if airside:
        chart(airside, apron.pavement(aprons, leads, "", taxi), coast)
    (output / "galeao.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f'{len(taxi)} taxi paths, {len(aprons)} aprons, {len(leads)} lead-ins, '
          f'{len(data["signs"])} signs, {len(data["stands"])} stands, '
          f'{sum(s[3] > 0 for s in data["stands"])} bridges, {len(data["lights"])} lights')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="local Galeão OSM XML extract")
    parser.add_argument("--airside", type=Path, help="also export a PNG without access roads or lots")
    args = parser.parse_args()
    bake(args.source, BOUNDS, args.airside)
