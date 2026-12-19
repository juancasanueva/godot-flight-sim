"""Resample drivable OSM roads into short, equally spaced terrain-following strips."""
import argparse
from collections import defaultdict
import math
import struct

import geo

HALF_WIDTH = {
    "motorway": 8, "trunk": 7, "primary": 6, "secondary": 5.5,
    "tertiary": 5, "unclassified": 4.5, "residential": 4, "living_street": 3.5,
    "motorway_link": 4.5, "trunk_link": 4, "primary_link": 4,
    "secondary_link": 4, "tertiary_link": 4,
}


PARALLEL = math.cos(math.radians(30))


def bins(a, b, radius):
    return range(math.floor((min(a, b) - radius) / 32),
                 math.floor((max(a, b) + radius) / 32) + 1)


def street_mask(path):
    streets, decks = defaultdict(list), defaultdict(list)
    with open(path) as source:
        for record in source:
            x, z, u, v, radius = map(float, record.split(","))
            length = math.hypot(u-x, v-z)
            # The exporter writes point samples for decks, lines for DataSF.
            if length:
                index = streets
                entry = (x, z, (u-x)/length, (v-z)/length, length, radius)
            else:
                index = decks
                entry = (x, z, radius)
            for i in bins(x, u, radius):
                for j in bins(z, v, radius):
                    index[i, j].append(entry)
    return streets, decks


def available(decks, x, z):
    # Reserve room for the pavement itself, not just its centreline.
    if not geo.inside(x-8, z-8) or not geo.inside(x+8, z+8):
        return False
    if (geo.airfield(x, z) or geo.airfield(x-10, z) or geo.airfield(x+10, z)
            or geo.airfield(x, z-10) or geo.airfield(x, z+10)):
        return False
    for a, b, radius in decks.get((math.floor(x/32), math.floor(z/32)), ()):
        if math.hypot(a-x, b-z) <= radius:
            return False
    return True


def duplicate(streets, x, z, dx, dz):
    # A crossing is not a duplicate. Compare the direction of each short
    # span and use flat ends so roads can continue beyond a district strip.
    for a, b, tx, tz, length, radius in streets.get((math.floor(x/32), math.floor(z/32)), ()):
        if abs(dx*tx + dz*tz) < PARALLEL:
            continue
        along = (x-a)*tx + (z-b)*tz
        across = (z-b)*tx - (x-a)*tz
        if 0 <= along <= length and abs(across) <= radius:
            return True
    return False


def strips(mask, line):
    streets, decks = mask
    strip = []
    start = line[0]
    allowed = available(decks, *start)
    for (x, z), (u, v) in zip(line, line[1:]):
        length = math.hypot(u-x, v-z)
        if not length:
            continue
        dx, dz = (u-x)/length, (v-z)/length
        count = math.ceil(length / 6)
        for i in range(1, count + 1):
            end = (u, v) if i == count else (x + (u-x)*i/count, z + (v-z)*i/count)
            clear = available(decks, *end)
            mx, mz = (start[0]+end[0])/2, (start[1]+end[1])/2
            if allowed and clear and not duplicate(streets, mx, mz, dx, dz):
                if not strip:
                    strip.append(start)
                strip.append(end)
            elif strip:
                yield strip
                strip = []
            start, allowed = end, clear
    if strip:
        yield strip


def sections(strip):
    # Each traffic texture row needs one sample every 10 m or less.
    arc = [0.0]
    for a, b in zip(strip, strip[1:]):
        arc.append(arc[-1] + math.dist(a, b))
    if arc[-1] < 3:
        return
    parts = math.ceil(arc[-1] / 160)
    length = arc[-1] / parts
    steps = 16 if length >= 38 else math.ceil(length / 8)
    j = 1
    for part in range(parts):
        points = []
        for i in range(steps + 1):
            t = length * (part + i / steps)
            while j < len(arc)-1 and arc[j] < t:
                j += 1
            f = (t - arc[j-1]) / (arc[j] - arc[j-1])
            (x, z), (u, v) = strip[j-1:j+1]
            points.append((x + f*(u-x), z + f*(v-z)))
        yield points, length


def bake(path, existing, output):
    mask = street_mask(existing)
    cells = defaultdict(bytearray)
    metres = 0
    fields = ("fclass", "oneway", "bridge", "tunnel")
    for (kind, way, bridge, tunnel), line in geo.features(path, "roads", fields):
        if kind not in HALF_WIDTH or bridge != "F" or tunnel != "F":
            continue
        if way == "T":
            line.reverse()
        width = HALF_WIDTH[kind] * (1 if way == "B" else -1)
        for strip in strips(mask, line):
            for points, length in sections(strip):
                cell = geo.cell(*points[len(points)//2])
                cells[cell] += struct.pack("<ff", len(points), width)
                cells[cell] += b"".join(struct.pack("<ff", *p) for p in points)
                metres += length
    with open(output, "wb") as target:
        for (x, z), data in sorted(cells.items()):
            target.write(struct.pack("<III", x, z, len(data)))
            target.write(data)
    print(f"{len(cells)} road cells, {metres/1000:,.1f} km of centreline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gpkg")
    parser.add_argument("mask")
    parser.add_argument("output")
    args = parser.parse_args()
    bake(args.gpkg, args.mask, args.output)
