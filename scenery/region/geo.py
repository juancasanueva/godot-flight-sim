"""Offline-only reader for the Northern California Geofabrik GeoPackage.

Return east/south metres in Bay's fixed Golden Gate frame. A feature which
crosses the region boundary is left intact for the layer's clipping step.
"""
import math
from pathlib import Path
import sqlite3
import struct

SPAN = 1280 * 30.19036
STEP = SPAN / 40
OX, OZ = .293824 * SPAN, .508361092 * SPAN
WEST, NORTH = -OX, -OZ
EAST, SOUTH = WEST + SPAN, NORTH + 56 * STEP
WEST_LON, EAST_LON = (i * 360 / 4096 - 180 for i in (653, 658))
NORTH_LAT, SOUTH_LAT = (math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * i / 4096))))
                         for i in (1580, 1587))


def project(lon, lat):
    u = (lon + 180) / 360
    v = .5 - math.asinh(math.tan(math.radians(lat))) / math.tau
    return (u * 32768 - 653 * 8) * STEP - OX, (v * 32768 - 1580 * 8) * STEP - OZ


def cell(x, z):
    return math.floor((x + OX) / STEP), math.floor((z + OZ) / STEP)


def inside(x, z):
    return WEST <= x < EAST and NORTH <= z < SOUTH


def airfield(x, z):
    # Protect the bespoke SFO apron, parallel taxiways and crossing strips.
    # Do not mask the nearby towns or the US-101 corridor.
    return (6850 < x < 11100 and 20700 < z < 24200
            and 15850 < z - .53 * x < 19800 and z + .6 * x > 25400)


def _paths(data):
    # This extract contains little-endian 2D LineStrings and MultiPolygons.
    # Skip interior rings, not the next polygon in a multipart record.
    kind, count = struct.unpack_from("<II", data, 41)
    if kind == 2:
        yield [project(*p) for p in struct.iter_unpack("<dd", data[49:49 + 16 * count])]
        return
    if kind != 6:
        raise ValueError(f"Unexpected WKB geometry: {kind}")
    offset = 49
    for _ in range(count):
        rings, = struct.unpack_from("<I", data, offset + 5)
        offset += 9
        for index in range(rings):
            n, = struct.unpack_from("<I", data, offset)
            offset += 4
            if index == 0 and n >= 4:
                yield [project(*p) for p in struct.iter_unpack("<dd", data[offset:offset + 16 * (n - 1)])]
            offset += n * 16


def features(path, layer, fields):
    """Yield (attributes tuple, point list) per outer ring/line/point."""
    if layer not in ("buildings_a", "roads", "landuse_a", "natural"):
        raise ValueError(layer)
    if not fields or not all(field.isidentifier() for field in fields):
        raise ValueError(fields)
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        for data, *props in db.execute(f"SELECT geom,{','.join(fields)} FROM gis_osm_{layer}_free"):
            if not data:
                continue
            if layer == "natural":
                point = project(*struct.unpack_from("<dd", data, 13))
                if inside(*point):
                    yield tuple(props), [point]
                continue
            if data[:4] != b"GP\x00\x03":
                raise ValueError("Expected uncompressed XY GeoPackage envelopes")
            left, right, bottom, top = struct.unpack_from("<4d", data, 8)
            if right < WEST_LON or left >= EAST_LON or top <= SOUTH_LAT or bottom > NORTH_LAT:
                continue
            for points in _paths(data):
                yield tuple(props), points
    finally:
        db.close()
