"""Pack regional OpenStreetMap exteriors for bake_blocks.gd (offline only)."""
from collections import defaultdict
import math
import struct
import sys

import geo


def reserved(x, z):
    # The DataSF survey includes Treasure and Yerba Buena Islands. Keep its
    # southern edge and the hand-built Alcatraz model, but not Marin or Alameda.
    mainland = -3200 < x < 11200 and 750 < z < 12810
    alcatraz = 4450 < x < 5300 and -1150 < z < -250
    islands = 8250 < x < 11200 and -1600 < z <= 750
    return mainland or alcatraz or islands or geo.airfield(x, z)


def estimate(kind, osm_id, area, x, z):
    """Illustrative roof elevation above grade; the extract lacks storeys."""
    variation = (int(osm_id) * 2654435761 % 2**32) / 2**32
    if kind in ("garage", "garages", "shed", "barn", "houseboat") or area < 55:
        return 3 + variation
    if kind in ("industrial", "warehouse", "hangar", "retail") or area > 10500:
        return 7 + 7 * variation
    business = kind in ("office", "hotel", "commercial", "mixed_use", "government")
    if math.hypot(x - 18400, z - 1740) < 910 and area > 550:
        if business or (not kind and area > 1300 and variation > 0.87):
            return 25 + 95 * variation
        return 12 + 23 * variation
    if business or kind in ("apartments", "hospital", "dormitory", "university"):
        return 10 + 13 * variation
    if area > 550:
        return 6 + 7 * variation
    return 3.8 + 3.1 * (variation > 0.5) + variation


def bake(path, output):
    cells = defaultdict(bytearray)
    for (kind, osm_id), ring in geo.features(path, "buildings_a", ("type", "osm_id")):
        if kind in ("roof", "carport", "ruins", "construction", "bridge", "no"):
            continue
        x = sum(p[0] for p in ring) / len(ring)
        z = sum(p[1] for p in ring) / len(ring)
        if reserved(x, z) or any(not geo.inside(*p) or geo.airfield(*p) for p in ring):
            continue
        twice_area = sum(ring[i-1][0] * b - a * ring[i-1][1] for i, (a, b) in enumerate(ring))
        if abs(twice_area) < 56:
            continue
        if twice_area < 0:
            ring.reverse()
        height = estimate(kind, osm_id, abs(twice_area) / 2, x, z)
        record = cells[geo.cell(x, z)]
        record.extend(struct.pack("<ff", len(ring), round(height, 1)))
        for a, b in ring:
            record.extend(struct.pack("<ff", round(a * 4) / 4, round(b * 4) / 4))

    with open(output, "wb") as stream:
        for (ix, iy), records in sorted(cells.items()):
            stream.write(struct.pack("<III", ix, iy, len(records)))
            stream.write(records)


if __name__ == "__main__":
    bake(*sys.argv[1:])
