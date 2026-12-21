"""Rebuild JFK's offline pavement and apron plan. See JFK.md."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "airport"))
import mapped_apron as apron

ORIGIN = -73.7835, 40.641
BOUNDS = HERE.parents[2] / "models/nyc/jfk_bounds.json"
TILES = ("west", "center", "east", "north")
# These short service spurs reach lighting piers beyond the shoreline. They
# would appear as strips of asphalt floating in Jamaica Bay without the piers.
PIER_SPURS = {"1466908587", "626561300"}


def project(lon, lat):
    return apron.project(lon, lat, ORIGIN, 7420)


def survey(folder):
    nodes, ways, gates = {}, {}, defaultdict(list)
    outer = set()
    for tile in TILES:
        for element in ET.parse(folder / (tile + ".xml")).getroot():
            key = element.get("id")
            tags = {t.get("k"): t.get("v") for t in element.findall("tag")}
            if element.tag == "node":
                nodes[key] = project(element.get("lon"), element.get("lat"))
                if tags.get("aeroway") == "gate":
                    gates[tags.get("ref")].append(nodes[key])
            elif element.tag == "way" and key not in PIER_SPURS:
                ways[key] = tags, [n.get("ref") for n in element.findall("nd")]
            elif element.tag == "relation" and tags.get("aeroway") == "apron":
                # The T8 apron is one closed, otherwise untagged outer way.
                outer.update(m.get("ref") for m in element.findall("member")
                             if m.get("type") == "way" and m.get("role") == "outer")
    for key in outer:
        tags, ids = ways[key]
        if ids[0] != ids[-1]:
            raise ValueError(f"Expected a closed apron outline: {key}")
        tags["aeroway"] = "apron"
    return [(tags, [nodes[i] for i in ids]) for tags, ids in ways.values()], gates


def stops_for(parking, gates, taxi):
    spine = {p for path in taxi for p in path}
    stops = []
    for ref, path in parking:
        # Ignore short branching fragments. Several T4 lead-ins run outwards;
        # orient them by taxi junction or, for isolated segments, gate position.
        label = ref.partition(" ")[0].replace("-", "")
        if not (label.isalnum() and len(label) <= 4 and abs(path[0] - path[-1]) > 50):
            continue
        if path[-1] in spine or any(abs(path[0] - gate) < 55 for gate in gates[label]):
            path = path[::-1]
        stop = path[-1]
        delta = path[-2] - stop
        # A split lead-in can carry its stand reference on both segments.
        if abs(delta) > 1 and all(abs(stop - p) > (60 if ref == label else 14)
                                  for ref, p, _ in stops):
            stops.append((label, stop, delta / abs(delta)))
    return stops


def landside(ways):
    roads = defaultdict(list)
    lots, boundary = [], []
    for tags, path in ways:
        if tags.get("aeroway") == "aerodrome" and tags.get("icao") == "KJFK":
            boundary.append(path)
        if tags.get("amenity") == "parking" and "building" not in tags and path[0] == path[-1]:
            lots.append(path)
        kind = tags.get("highway")
        if kind == "construction":
            kind = tags.get("construction")
        if kind == "service":
            width = 5 if tags.get("service") == "parking_aisle" else 7
        elif kind in ("tertiary", "tertiary_link", "unclassified", "secondary", "primary",
                      "primary_link", "trunk", "trunk_link", "motorway_link", "motorway"):
            width = max(7, 4 * int(tags.get("lanes", 2)))
        else:
            continue
        roads[width].append(path)
    if not boundary:
        raise ValueError("Missing JFK airport boundary")

    # Leave 25 m of overlap with city roads. Draw the full access ramps here,
    # then let the overlying taxiway asphalt cover the underpasses.
    svg = ['<mask id="field">', apron.layer(boundary, "ffffff", 50, "#fff"),
           '</mask><g mask="url(#field)">', apron.layer(lots, "76777a", 2, "#737478")]
    for color, margin in (("9b9991", 2), ("53555a", 0)):
        for width, paths in roads.items():
            svg.append(apron.layer(paths, color, width + margin))
    for width, paths in roads.items():
        if width >= 7:
            svg.append(apron.layer(paths, "eeeeec", .8, dash="4 5"))
    svg.append("</g>")
    return "".join(svg)


def chart(output, pavement):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="6656" height="5120" '
           'viewBox="-3584 -2560 6656 5120" stroke-linecap="round" stroke-linejoin="round">'
           + pavement + '</svg>')
    subprocess.run(["rsvg-convert", "-o", output], input=svg.encode(), check=True)


def bake(folder, bounds, airside):
    ways, gates = survey(folder)
    taxi = [path for tags, path in ways if tags.get("aeroway") in ("taxiway", "taxilane")]
    # Show New T1 and its mapped approach ramps as built. The survey still
    # marks its footprint as a construction site rather than an apron.
    aprons = [path for tags, path in ways if path[0] == path[-1] and
              (tags.get("aeroway") == "apron" or tags.get("name") == "JFK New T1")]
    parking = [(tags.get("ref", ""), path) for tags, path in ways
               if tags.get("aeroway") == "parking_position"]
    leads = [path for _, path in parking]
    stops = stops_for(parking, gates, taxi)

    # The simulation's 13L circuit takes the 73% exit and rejoins at 4%.
    taxi.append(apron.return_lane(project(-73.79023905, 40.65776444),
                                  project(-73.75927272, 40.64372458), -170))
    data = apron.plan(stops, taxi, leads, json.loads(bounds.read_text()))
    # Cargo hangars have contact boxes too, but no passenger jet bridges.
    passenger_gates = [p for points in gates.values() for p in points]
    for stand in data["stands"]:
        if not any(abs(complex(*stand[:2]) - p) < 120 for p in passenger_gates):
            stand[3] = 0
    chart(HERE / "jfk.png", apron.pavement(aprons, leads, landside(ways), taxi))
    if airside:
        chart(airside, apron.pavement(aprons, leads, "", taxi))
    (HERE / "jfk.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f'{len(taxi)} taxi paths, {len(aprons)} aprons, {len(leads)} lead-ins, '
          f'{len(data["signs"])} signs, {len(data["stands"])} stands, '
          f'{sum(s[3] > 0 for s in data["stands"])} bridges, {len(data["lights"])} lights')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory with the four OSM XML extracts")
    parser.add_argument("--airside", type=Path, help="also export a PNG without access roads or lots")
    args = parser.parse_args()
    bake(args.folder, BOUNDS, args.airside)
