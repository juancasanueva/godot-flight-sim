"""Fill missing Bay pages with USGS The National Map orthoimagery (zoom 16)."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import md5
import http.client
from pathlib import Path
import re
import shutil
import subprocess
import threading
import time

TERRAIN = Path(__file__).resolve().parent
CACHE = TERRAIN / "cache"
HOST = "basemap.nationalmap.gov"
SERVICE = "/arcgis/rest/services/USGSImageryOnly/MapServer/tile/16"
CONNECTION = threading.local()


def rectangle(x, y, width=4, height=4):
    return [(x + i, y + j) for j in range(height) for i in range(width)]


def visible_tiles(path, origin_x, origin_y, width, height, samples):
    # Terrain RG encodes (metres + 16) * 16; red >= 1 means nonnegative.
    red = subprocess.check_output([
        "magick", path, "-channel", "R", "-separate", "-depth", "8", "gray:-"
    ])
    assert len(red) == width * height
    for y in range(0, height, samples):
        for x in range(0, width, samples):
            # Include a one-sample halo for bilinear interpolation along the shore.
            left, right = max(0, x - 1), min(width, x + samples + 1)
            rows = range(max(0, y - 1), min(height, y + samples + 1))
            if any(max(red[i * width + left:i * width + right]) for i in rows):
                yield origin_x + x // samples, origin_y + y // samples


def missing_pages():
    scenery = TERRAIN.parent
    needed = set(visible_tiles(scenery / "relief.png", 0, 0, 1280, 1280, 16))
    needed.update(visible_tiles(scenery / "airport/south.png", 0, 80, 1280, 512, 16))
    needed.update(visible_tiles(scenery / "relief/gate.png", 12, 20, 2304, 5632, 128))
    # Dedicated Marin, Presidio, downtown, waterfront and SFO mosaics stay bound.
    for bounds in [(12, 28, 16, 12), (16, 42, 16, 12),
                   (32, 42, 12, 12), (29, 37, 15, 5),
                   (44, 37, 16, 15), (36, 80, 12, 12)]:
        needed.difference_update(rectangle(*bounds))
    for page in CACHE.glob("*.jpg"):
        needed.difference_update(rectangle(*map(int, page.stem.split("_"))))
    for x in range(0, 80, 4):
        # Align the peninsula with the existing staggered rows (54..74).
        rows = list(range(0, 112, 4))
        if 16 <= x < 44:
            rows = [*range(0, 41, 4), *range(42, 75, 4), *range(76, 112, 4)]
        for y in rows:
            area = rectangle(x, y)
            if not needed.isdisjoint(area):
                yield x, y
                needed.difference_update(area)
    assert not needed


def fetch(tile):
    x, y = tile
    if not (0 <= x < 80 and 0 <= y < 112):
        raise ValueError(f"Outside the Bay: {tile}")
    path = f"{SERVICE}/{25280 + y}/{10448 + x}"
    if not hasattr(CONNECTION, "client"):
        CONNECTION.client = http.client.HTTPSConnection(HOST, timeout=15)
    client = CONNECTION.client
    for attempt in range(4):
        try:
            client.request("GET", path)
            response = client.getresponse()
            data = response.read(1024 * 1024)
            if response.status == 200:
                if data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"):
                    return data
                # The mixed cache serves transparent PNGs along survey edges.
                if data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82"):
                    return data
                raise OSError(f"{path}: invalid image")
            if response.status not in (408, 429, 500, 502, 503, 504):
                raise ValueError(f"{path}: HTTP {response.status}")
            raise OSError(f"{path}: HTTP {response.status}")
        except (OSError, http.client.HTTPException):
            client.close()
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def import_settings(image):
    # Match the checked-in page settings and Godot's source path suffix.
    example = "16_54.jpg"
    settings = (CACHE / f"{example}.import").read_text()

    def suffix(name):
        source = f"res://scenery/terrain/cache/{name}"
        return md5(source.encode(), usedforsecurity=False).hexdigest()

    digest = suffix(image.name)
    settings = settings.replace(example, image.name).replace(suffix(example), digest)
    # Stable 13-character IDs, restricted to Godot's base-34 alphabet.
    uid = "b" + "".join(chr(97 + int(d, 16)) for d in digest[:12])
    settings = re.sub(r"uid://[a-z0-9]+", f"uid://{uid}", settings)
    image.with_suffix(".jpg.import").write_text(settings)


def bake(scratch):
    if scratch.is_relative_to(TERRAIN.parents[1]):
        raise SystemExit("Use a scratch directory outside the project.")
    scratch.mkdir(parents=True, exist_ok=True)
    pages = list(missing_pages())
    print(f"{len(pages)} missing pages", flush=True)
    failures = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, (x, y) in enumerate(pages, 1):
            tiles = rectangle(x, y)
            files = [scratch / f"{u}_{v}.tile" for u, v in tiles]
            missing = {t: f for t, f in zip(tiles, files) if not f.exists()}
            try:
                for file, data in zip(missing.values(), pool.map(fetch, missing)):
                    file.with_suffix(".part").write_bytes(data)
                    file.with_suffix(".part").replace(file)
                image = CACHE / f"{x}_{y}.jpg"
                output = scratch / "page.jpg"
                subprocess.run([
                    "magick", "montage", *files, "-tile", "4x4", "-geometry", "+0+0",
                    "-quality", "92", output
                ], check=True)
                import_settings(image)
                shutil.copyfile(output, image)
            except (OSError, ValueError, http.client.HTTPException) as exc:
                print(f"{x}_{y}: {exc}", flush=True)
                failures.append((x, y))
                if len(failures) >= 10:
                    break
            if i % 10 == 0:
                print(f"{i}/{len(pages)}", flush=True)
    if failures:
        raise SystemExit(f"Retry failed pages: {failures}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path, help="External directory for resumable raw tiles")
    bake(parser.parse_args().scratch.resolve())
