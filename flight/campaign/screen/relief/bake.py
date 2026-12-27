#!/usr/bin/env python3
"""Bakes the relief of the campaign map: shaded heights and the distance to the coast.

    bake.py near|wide TILES [OUT]

near is the theatre at 15 m per pixel, wide the country around it at 60 m. TILES is a
directory for the height tiles, which are fetched when they are missing: Terrain Tiles by
Mapzen on AWS, the same source as the ground of the game (see scenery/README.md). OUT is this
directory unless given. Needs numpy, curl and ImageMagick. The rectangles that it prints go
into map.gd.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png"
# The game's origin on the pixels of zoom 12, and the metres of one of them.
PIXEL, LEFT, TOP = 30.19036, 653 * 256 + .293824 * 1280, 1580 * 256 + .508361092 * 1280
# Zoom, area in metres of the game, reach of the distance to the coast, its scale.
MAPS = {"near": (13, (-13000, 30000, -20000, 38000), 480.0, 2), "wide": (11, (-70000, 86000, -40000, 60000), 1920.0, 1)}
# Runways on fills that the heights show as water: ends in metres.
RUNWAYS = [((10652.54, 22940.07), (7464.87, 21252.11)), ((10546.40, 23141.88), (7490.02, 21523.46)), ((8384.68, 23566.14), (9468.05, 21503.70)),
	((8550.79, 23739.86), (9776.35, 21407.11)), ((20769.1, 11106.3), (23218.7, 13170.4)), ((12983, 3276), (15092, 3219)), ((13184, 2865), (14271, 4644)),
	((19851, 33923), (20383, 34515.9))]


def tile(tiles, z, x, y):
	path = os.path.join(tiles, "%d_%d_%d.png" % (z, x, y))
	if not os.path.exists(path) or not os.path.getsize(path):
		part = path + ".part" # Half a tile must not pass for a whole one the next time.
		subprocess.run(["curl", "-sSfL", "--retry", "3", "--max-time", "60", "-A", "Mozilla/5.0 asset-fetch", "-o", part, URL % (z, x, y)], check=True)
		os.replace(part, path)
	raw = subprocess.run(["magick", path, "-depth", "8", "rgb:-"], capture_output=True, check=True).stdout
	a = np.frombuffer(raw, np.uint8).reshape(256, 256, 3).astype(np.float32)
	return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def heights(tiles, z, west, east, north, south):
	"""One height per pixel of the zoom, the metres of a pixel, and the rectangle covered."""
	k = 2.0 ** (z - 12)
	m = PIXEL / k
	a = round((LEFT + west / PIXEL) * k)
	b = a + round((east - west) / m)
	c = round((TOP + north / PIXEL) * k)
	d = c + round((south - north) / m)
	xs, ys = range(a // 256, (b - 1) // 256 + 1), range(c // 256, (d - 1) // 256 + 1)
	big = np.zeros((len(ys) * 256, len(xs) * 256), np.float32)

	def put(job):
		i, x, j, y = job
		big[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = tile(tiles, z, x, y)
	with ThreadPoolExecutor(12) as pool:
		list(pool.map(put, [(i, x, j, y) for i, x in enumerate(xs) for j, y in enumerate(ys)]))
	x, y = a - xs[0] * 256, c - ys[0] * 256
	return big[y:y + d - c, x:x + b - a], m, ((a / k - LEFT) * PIXEL, (c / k - TOP) * PIXEL, (b - a) * m, (d - c) * m)


def blur(a, size):
	"""Three box passes, close enough to a gaussian."""
	r = max(1, int(round(size)))
	for _ in range(3):
		for ax in (0, 1):
			p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge")
			c = np.cumsum(p, axis=ax, dtype=np.float64)
			a = ((np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)).astype(np.float32)
	return a


def shade(h, m, steep):
	"""Light from the north-west, with some from the west and the north. 1 on level ground."""
	gy, gx = np.gradient(h * steep, m)
	n = 1 / np.sqrt(1 + gx * gx + gy * gy)
	out = 0
	for turn, high, share in [(315, 42, .62), (270, 35, .2), (0, 50, .18)]:
		a, e = np.radians(turn), np.radians(high)
		out = out + share * np.clip((-gx * np.sin(a) * np.cos(e) + gy * np.cos(a) * np.cos(e) + np.sin(e)) * n, 0, 1) / np.sin(e)
	return out


def relief(h, m, near):
	land = np.maximum(h, 0)
	v = shade(blur(land, 1) if near else land, m, 2.2) * .72 + shade(blur(land, 240 / m), m, 3.0) * .28
	v = (v - 1) * .62 + 1 - np.clip((blur(land, 420 / m) - land) / 90, -1, 1) * .16 # Valleys darker, ridges lighter.
	return .38 * np.power(np.clip(v, .12, 2.2), 1.15) + .10 * np.clip(land / 700, 0, 1)


def coast(h, m, rect, near):
	"""Where there is land."""
	land = (h > .35).astype(np.float32)
	xs, ys = rect[0] + (np.arange(h.shape[1]) + .5) * m, rect[1] + (np.arange(h.shape[0]) + .5) * m
	if near:
		x, y = np.meshgrid(xs, ys)
		for a, b in RUNWAYS:
			a, b = np.array(a), np.array(b)
			long = np.linalg.norm(b - a)
			d = (b - a) / long
			u, v = (x - a[0]) * d[0] + (y - a[1]) * d[1], np.abs((x - a[0]) * d[1] - (y - a[1]) * d[0])
			land[(u > -130) & (u < long + 130) & (v < 110)] = 1
	else:
		land[(xs[None, :] > 43000) & (h > -9)] = 1 # The farmland of the Delta lies below the sea.
	land = blur(land, 3 if near else 1) > .5
	# Without ponds and rocks too small to tell apart on a map.
	for value, least in ((True, 45), (False, 90)):
		land = drop(land, value, int(least * (15.1 / m) ** 2 * 4))
	return blur(land.astype(np.float32), 2 if near else 1) > .5


def drop(mask, value, least):
	"""Turns connected spots of a value that are smaller than so many pixels."""
	a = mask == value
	lab = np.arange(1, a.size + 1, dtype=np.int64).reshape(a.shape) * a
	lab[~a] = np.iinfo(np.int64).max
	for _ in range(400): # The least label spreads along rows and columns until nothing changes.
		old = lab.copy()
		lab = runs(runs(lab, a).T, a.T).T
		if (lab == old).all():
			break
	else:
		raise SystemExit("The spots of the coast did not come to rest.")
	_, inv, count = np.unique(lab[a], return_inverse=True, return_counts=True)
	spots = np.argwhere(a)[count[inv] < least]
	out = mask.copy()
	out[spots[:, 0], spots[:, 1]] = not value
	return out


def runs(lab, a):
	"""Every unbroken run of a row takes the least label within it."""
	start = a & ~np.pad(a[:, :-1], ((0, 0), (1, 0)))
	flat, on = lab.ravel().copy(), a.ravel()
	if on.any():
		run = np.cumsum(start.ravel())[on] - 1
		first = np.flatnonzero(np.r_[True, run[1:] != run[:-1]])
		flat[on] = np.minimum.reduceat(flat[on], first)[run]
	return flat.reshape(lab.shape)


def distance(land, m, reach):
	"""Metres to the coast, land positive, true as far as the reach."""
	def away(b):
		n = int(reach / m) + 2
		g = np.full(b.shape, 1e6, np.float32)
		for order in (range(b.shape[0]), range(b.shape[0] - 1, -1, -1)): # Along the columns first,
			row = np.full(b.shape[1], 1e6, np.float32)
			for y in order:
				row = np.where(b[y], 0, row + 1)
				g[y] = np.minimum(g[y], row)
		g = np.minimum(g, n * 2) ** 2
		out = g.copy()
		for k in range(1, n + 1): # then from column to column.
			out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k)
			out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
		return np.sqrt(out)
	return np.where(land, away(~land) - .5, -(away(land) - .5)) * m


def save(path, a):
	h, w = a.shape
	subprocess.run(["magick", "-size", "%dx%d" % (w, h), "-depth", "8", "gray:-", path], input=np.clip(a, 0, 255).astype(np.uint8).tobytes(), check=True)


def main():
	name, tiles = sys.argv[1:3]
	out = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(__file__))
	z, area, reach, half = MAPS[name]
	os.makedirs(tiles, exist_ok=True)
	h, m, rect = heights(tiles, z, *area)
	print(name, h.shape, "Vector4(%.2f, %.2f, %.2f, %.2f)" % rect)
	save(os.path.join(out, name + ".png"), np.clip(relief(h, m, name == "near"), 0, 1) * 255)
	d = distance(coast(h, m, rect, name == "near"), m, reach)
	if half == 2: # A distance is smooth: half the size will do.
		h, w = d.shape[0] // 2 * 2, d.shape[1] // 2 * 2
		d = (d[:h:2, :w:2] + d[1:h:2, :w:2] + d[:h:2, 1:w:2] + d[1:h:2, 1:w:2]) / 4
	save(os.path.join(out, name + "_coast.png"), 127.5 + np.clip(d / reach, -1, 1) * 127.5)


main()
