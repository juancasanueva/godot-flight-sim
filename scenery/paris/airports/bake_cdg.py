"""Bake the CDG ground plan from local OSM XML extracts. See models/paris/CDG.md."""
import json
import math
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
ORIGIN = 2.56762, 49.0041
TILES = ("north", "south", "west", "east", "cargo", "t2", "gates")


def project(lon, lat):
    def mercator(value):
        return math.asinh(math.tan(math.radians(value)))
    x = (float(lon) - ORIGIN[0]) * 4096 / 360
    z = (mercator(ORIGIN[1]) - mercator(float(lat))) * 2048 / math.pi
    return complex(round(x * 6437, 2), round(z * 6437, 2))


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


def point(p):
    return [round(p.real, 2), round(p.imag, 2)]


def buildings():
    path = HERE.parents[2] / "models/paris/cdg_bounds.json"
    for x, z, width, depth, height, angle in json.loads(path.read_text()):
        yield complex(x, z), complex(math.cos(angle), -math.sin(angle)), width / 2, depth / 2


def place(stops, taxi):
    halls = list(buildings())

    def blocked(p, margin):
        for center, rotation, width, depth in halls:
            delta = (p - center) * rotation
            if abs(delta.real) < width + margin and abs(delta.imag) < depth + margin:
                return True
        return False

    # Competing centre/left/right stop positions share a bay. Keep wings clear
    # even at adjacent angled stands, and leave the taxi spine open.
    spine = []
    for path in taxi:
        for a, b in zip(path, path[1:]):
            steps = max(1, math.ceil(abs(b - a) / 8))
            spine.extend(a + (b - a) * i / steps for i in range(steps + 1))
    occupied, stands = [], []
    for _, stop, back in stops:
        for offset in (10, 17, 24, 31):
            center = stop + back * offset
            if blocked(center, 21) or min(abs(center - p) for p in spine) < 37:
                continue
            if any(abs(center - p) < 50 for p in occupied):
                continue
            # Find the facade along the jet bridge axis from the front door.
            cab = center + 5.2j * back - 13.55 * back
            length = next((d for d in range(1, 60) if blocked(cab - back * d, 0)), 0)
            stands.append(point(center) + [round(math.atan2(back.real, back.imag), 5),
                                           length if length >= 12 else 0])
            occupied.append(center)
            break
    return stands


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
        side = -1j * (b - a) / abs(b - a) * offset
        start, end = a + .04 * (b - a), a + .73 * (b - a)
        taxi.append([start, start + side, end + side, end])

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="8192" height="4096" '
           'viewBox="-5632 -2816 9216 4608" stroke-linecap="round" stroke-linejoin="round">']

    def layer(paths, color, width, fill="none", dash="none"):
        svg.append(f'<g stroke="#{color}" fill="{fill}" stroke-width="{width}" stroke-dasharray="{dash}">')
        for path in paths:
            points = " ".join(f"{p.real:.2f},{p.imag:.2f}" for p in path)
            svg.append(f'<polyline points="{points}"/>')
        svg.append('</g>')

    layer(aprons, "948f82", 3, "#98968e")
    layer(leads, "98968e", 42)
    # The central underpass vanishes below the T1 taxi ring. Keep its ramps
    # connected across OSM way boundaries instead of exposing cut ends.
    layer([[complex(-1876, -1120), complex(-1838, -657)]], "54575a", 46)
    layer(roads, "969590", 10)
    layer(roads, "55565a", 8)
    layer(roads, "eeeeec", .8, dash="4 5")
    layer(taxi, "888683", 39)
    layer(taxi, "ceb379", 28)
    layer(taxi, "58595c", 26)
    # Thin guidance lines need vector geometry, not block-compressed texels.
    svg.append('</svg>')
    subprocess.run(["rsvg-convert", "-o", HERE / "cdg.png"], input="".join(svg).encode(), check=True)
    stands = place(stops, taxi)
    lights = []
    for path in taxi:
        gap = 18
        for a, b in zip(path, path[1:]):
            while gap < abs(b - a):
                lights.append(point(a + (b - a) * gap / abs(b - a)))
                gap += 46
            gap -= abs(b - a)
    signs = [[*point(p), round(math.atan2(back.real, back.imag), 5), ref]
             for ref, p, back in stops if ref.isalnum()]
    lines = [[point(p) for p in path] for path in taxi + leads]
    data = {"stands": stands, "lights": lights, "signs": signs, "lines": lines}
    (HERE / "cdg.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(len(taxi), len(aprons), len(signs), len(stands), sum(s[3] > 0 for s in stands), len(lights))


if __name__ == "__main__":
    bake(Path(sys.argv[1]))
