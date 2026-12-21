"""Rebuild San Francisco International's offline airside chart. See README.md."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import mapped_apron as apron

WEST, NORTH, WIDTH, HEIGHT = 6400, 19968, 4608, 4096
ORIGIN = -122.4783, 37.8199
# The Coast Guard helipad has its own apron outside the KSFO fence.
HELIPAD = {93668887, 864610317, 864610318, 1096199958, 1096199959, 1096199960}
# Keep one through line at the B4, 6, 5A and Plot 41 junctions instead of
# painting intersecting alternate paths on top of each other.
ALTERNATES = {94452520, 1096156591, 1096156594, 1096393802, 1096393828}
# Keep the four playable strips and the actual 28L traffic circuit in field.gd.
STRIPS = [(10652.54 + 22940.07j, 7464.87 + 21252.11j),
          (10546.40 + 23141.88j, 7490.02 + 21523.46j),
          (8384.68 + 23566.14j, 9468.05 + 21503.70j),
          (8550.79 + 23739.86j, 9776.35 + 21407.11j)]


def survey(source):
    nodes, ways = {}, defaultdict(list)
    root = ET.parse(source).getroot()
    for node in root.iter("node"):
        nodes[node.get("id")] = apron.project(node.get("lon"), node.get("lat"), ORIGIN, 7728.73216)
    for way in sorted(root.iter("way"), key=lambda item: int(item.get("id"))):
        key = int(way.get("id"))
        if key in HELIPAD or key in ALTERNATES:
            continue
        tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
        kind = tags.get("aeroway") or tags.get("natural") or tags.get("highway")
        if kind == "aerodrome" and tags.get("icao") != "KSFO":
            continue
        if kind == "service" and (tags.get("service") == "parking_aisle" or "tunnel" in tags):
            continue
        if kind:
            ways[kind].append([nodes[n.get("ref")] for n in way.findall("nd")])
    if len(ways["aerodrome"]) != 1 or not ways["apron"]:
        raise ValueError("Incomplete KSFO extract")
    return ways


def traced(u, v):
    return 6035.21 + 18998.73j + complex(u, v) * 7.2457


# The six live concourse ramps already own their paint and service lanes.
# OSM depicts a different terminal layout; reserve the traced geometry instead.
FINGERS = [(traced(*a), traced(*b)) for a, b in [
    ((275, 461), (294, 416)), ((248, 489), (193, 460)), ((261, 526), (232, 579)),
    ((303, 532), (279, 590)), ((311, 520), (337, 533)), ((316, 481), (348, 469)),
    ((250, 523), (308, 553))]]
HANGARS = [traced(158, 202), traced(208, 183), traced(265, 166), traced(143, 256),
           traced(177, 403), traced(396, 344), traced(164, 368), traced(170, 229)]


def reserved(p, margin=0):
    if abs(p - traced(284, 500)) < 312 + margin:
        return True
    if any(abs(p - center) < 102 + margin for center in HANGARS):
        return True
    for a, b in FINGERS:
        along = min(1, max(0, ((p - a) / (b - a)).real))
        if abs(p - (a + along * (b - a))) < 108 + margin:
            return True
    return False


def guidance(paths):
    # Two mapped ways occasionally share a segment. Cut just that segment
    # (or the occupied portion of a lane), not the entire through route.
    painted = set()
    for path in paths:
        run = []
        for a, b in zip(path, path[1:]):
            key = frozenset((a, b))
            if a == b or key in painted or reserved(a) or reserved(b) or reserved((a + b) / 2):
                if run:
                    yield run
                    run = []
                continue
            painted.add(key)
            if not run:
                run.append(a)
            run.append(b)
        if run:
            yield run


def connected(paths):
    # Pruning the live ramps can sever a spur from the movement area.
    # Never light a disconnected fragment or park a plane on it.
    links = defaultdict(set)
    for path in paths:
        for a, b in zip(path, path[1:]):
            links[a].add(b)
            links[b].add(a)
    pending = [min(links, key=lambda p: abs(p - STRIPS[1][0]))]
    reached = set()
    while pending:
        p = pending.pop()
        if p not in reached:
            reached.add(p)
            pending.extend(links[p])
    return [path for path in paths if path[0] in reached]


def return_lane():
    a, b = STRIPS[1]
    offset = 99j * (b - a) / abs(b - a)
    entry, exit = a + .03 * (b - a), a + .495 * (b - a)
    return [entry, entry + offset, exit + offset, exit]


def remote_bays(paths, taxi):
    # Many shorter paths are alternate nose-wheel stops for the same bay.
    # Require a full lead-in from a taxi junction with a straight parking axis.
    junctions = {p for path in taxi for p in path}
    leads, stops = [], []
    for path in paths:
        if path[0] in junctions:
            path = path[::-1]
        stop = path[0]
        if path[-1] not in junctions or stop in junctions or stop.imag > 21800:
            continue
        delta = path[1] - stop
        if abs(delta) < 32 or abs(stop - path[-1]) < 60 or any(reserved(p, 22) for p in path):
            continue
        if any(abs(stop - p) < 55 for _, p, _ in stops):
            continue
        # The maintenance stands generally have no published reference.
        stops.append((f"N{len(stops) + 1:02}", stop, delta / abs(delta)))
        leads.append(path)
    return stops, leads


def runway_distance(p):
    def distance(a, b):
        along = min(1, max(0, ((p - a) / (b - a)).real))
        return abs(p - (a + along * (b - a)))
    return min(distance(a, b) for a, b in STRIPS)


def taxi_lights(lamps):
    # Unlike paint, lamps protrude above the runway meshes. Leave the strip
    # and its edge lights clear, and merge close lights at taxi junctions.
    placed = []
    for pair in lamps:
        p = complex(*pair)
        if runway_distance(p) > 33 and all(abs(p - q) >= 8 for q in placed):
            placed.append(p)
            yield pair


def coast(ways):
    # The directed Bay coastline runs north. Close on the landward side,
    # beyond the image bounds, rather than spanning the inlet with a chord.
    pieces = {path[0]: path for path in ways["coastline"]}
    edge = next(p for p in pieces if p.imag > NORTH + HEIGHT)
    path = pieces.pop(edge)[:]
    while path[-1] in pieces:
        path.extend(pieces.pop(path[-1])[1:])
    if path[-1].imag >= NORTH:
        raise ValueError("Incomplete Bay coastline")
    return path + [complex(WEST, path[-1].imag), complex(WEST, edge.imag)]


def hold_bars(paths, taxi):
    junctions = {p for path in taxi for p in path}
    paths = [path for path in paths if not junctions.isdisjoint(path)]
    solid, dashed = [], []
    for path in paths:
        a, b = path[0], path[-1]
        normal = 1j * (b - a) / abs(b - a)
        center = (a + b) / 2
        # The dashed pair faces the runway, regardless of OSM way direction.
        if runway_distance(center + normal) > runway_distance(center - normal):
            normal = -normal
        for offset in (-2.25, -.75, .75, 2.25):
            mark = [p + normal * offset for p in path]
            (solid if offset < 0 else dashed).append(mark)
    return (apron.layer(paths, "34353a", 7) + apron.layer(solid, "ffcb45", .95)
            + apron.layer(dashed, "ffcb45", .95, dash="2 2"))


def chart(ways, taxi, leads):
    # The north maintenance apron is missing from the survey. Follow the
    # bundled aerial along the two hangar fronts and the taxi Z waterfront.
    maintenance = [7180+20415j, 7430+20374j, 7602+20404j, 7935+20287j,
                   8054+20447j, 7925+20549j, 7662+20702j, 7547+20977j,
                   7387+20958j, 7288+20763j, 7180+20415j]
    roads = (apron.layer(ways["service"], "a39f94", 9)
             + apron.layer(ways["service"], "56595d", 7)
             + apron.layer(ways["service"], "eeeae0", .8, dash="4 5")
             + apron.layer(leads, "98968e", 46))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
           f'viewBox="{WEST} {NORTH} {WIDTH} {HEIGHT}" stroke-linecap="round" stroke-linejoin="round">'
           '<mask id="land">' + apron.layer([coast(ways)], "ffffff", 0, "#fff")
           + apron.layer(ways["water"], "000000", 1, "#000") + '</mask>'
           '<mask id="field">' + apron.layer(ways["aerodrome"], "ffffff", 0, "#fff") + '</mask>'
           '<g mask="url(#land)"><g mask="url(#field)">'
           + apron.pavement(ways["apron"] + [maintenance], [], roads, taxi)
           + hold_bars(ways["holding_position"], taxi) + '</g></g></svg>')
    subprocess.run(["rsvg-convert", "-o", HERE / "airside.png"], input=svg.encode(), check=True)


def bake(source):
    ways = survey(source)
    taxi = connected(list(guidance(ways["taxiway"] + ways["taxilane"])))
    taxi.append(return_lane())
    stops, leads = remote_bays(ways["parking_position"], taxi)
    plan = apron.plan(stops, taxi, leads, [])
    plan["lights"] = list(taxi_lights(plan["lights"]))
    chart(ways, taxi, leads)
    (HERE / "airside.json").write_text(json.dumps(plan, separators=(",", ":")) + "\n")
    print(f'{len(taxi)} taxi paths, {len(ways["apron"])} aprons, {len(leads)} lead-ins, '
          f'{len(plan["stands"])} stands, {len(plan["lights"])} lights')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="local KSFO OSM XML extract")
    bake(parser.parse_args().source)
