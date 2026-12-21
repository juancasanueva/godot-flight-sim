"""Bake the CDG ground plan from local OSM XML extracts. See models/paris/CDG.md."""
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "airport"))
import mapped_apron as apron

ORIGIN = 2.56762, 49.0041
TILES = ("north", "south", "west", "east", "cargo", "t2", "gates")


def project(lon, lat):
    return apron.project(lon, lat, ORIGIN, 6437)


def survey(folder):
    nodes, ways = {}, {}
    for tile in TILES:
        for element in ET.parse(folder / (tile + ".xml")).getroot():
            key = element.get("id")
            if element.tag == "node":
                nodes[key] = project(element.get("lon"), element.get("lat"))
            if element.tag == "way":
                tags = {t.get("k"): t.get("v") for t in element.findall("tag")}
                if "aeroway" in tags or "highway" in tags:
                    ways[key] = tags, [n.get("ref") for n in element.findall("nd")]
    for tags, ids in ways.values():
        yield tags, [nodes[n] for n in ids]


def bake(folder):
    taxi, aprons, leads, roads, stops = [], [], [], [], []
    for tags, path in survey(folder):
        kind = tags.get("aeroway")
        if kind == "taxiway":
            taxi.append(path)
        elif kind == "apron" and path[0] == path[-1]:
            aprons.append(path)
        elif kind == "parking_position":
            leads.append(path)
            label = tags.get("ref", "")
            delta = path[-2] - path[-1]
            if any(c.isdigit() for c in label) and abs(delta) > 1 and abs(path[0] - path[-1]) > 50:
                stops.append((label, path[-1], delta / abs(delta)))
        elif tags.get("highway") in ("service", "tertiary", "unclassified") and "tunnel" not in tags:
            # Landside vehicle lanes in the terminal districts, not the surrounding city.
            if all(abs((p + 1880 + 1130j)) < 440 or
                   (-790 < p.real < 1880 and abs(p.imag + p.real * .082 - 45) < 285)
                   for p in path):
                roads.append(path)

    # The simulation's two rounded traffic circuits use fixed exit stations.
    # Include their short return lanes in the same asphalt layer as the survey.
    for a, b, offset in [(project(2.56169009, 49.02669907), project(2.52488995, 49.02470016), 142),
                         (project(2.60243011, 48.99489975), project(2.56566, 48.99290085), 135)]:
        taxi.append(apron.return_lane(a, b, offset))

    # The central underpass vanishes below the T1 taxi ring. Keep its ramps
    # connected across OSM way boundaries instead of exposing cut ends.
    lanes = "".join([
        apron.layer([[complex(-1876, -1120), complex(-1838, -657)]], "54575a", 46),
        apron.layer(roads, "969590", 10),
        apron.layer(roads, "55565a", 8),
        apron.layer(roads, "eeeeec", .8, dash="4 5"),
    ])
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="8192" height="4096" '
           'viewBox="-5632 -2816 9216 4608" stroke-linecap="round" stroke-linejoin="round">'
           + apron.pavement(aprons, leads, lanes, taxi) + '</svg>')
    subprocess.run(["rsvg-convert", "-o", HERE / "cdg.png"], input=svg.encode(), check=True)
    bounds = HERE.parents[2] / "models/paris/cdg_bounds.json"
    data = apron.plan(stops, taxi, leads, json.loads(bounds.read_text()))
    stands, signs, lights = data["stands"], data["signs"], data["lights"]
    (HERE / "cdg.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(len(taxi), len(aprons), len(signs), len(stands), sum(s[3] > 0 for s in stands), len(lights))


if __name__ == "__main__":
    bake(Path(sys.argv[1]))
