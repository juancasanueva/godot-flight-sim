"""Check the packaged, local aerial layer against all three Bay terrain grids."""

from pathlib import Path
import re
import subprocess

SCENERY = Path(__file__).resolve().parents[1] / "scenery"
TERRAIN = SCENERY / "terrain"
INSETS = {
    TERRAIN / "marin.jpg": (12, 28, 16, 12),
    TERRAIN / "presidio.jpg": (16, 42, 16, 12),
    TERRAIN / "downtown.jpg": (32, 42, 12, 12),
    SCENERY / "waterfront/strait.jpg": (29, 37, 15, 5),
    SCENERY / "waterfront/port.jpg": (44, 37, 16, 15),
    SCENERY / "airport/sfo.jpg": (36, 80, 12, 12),
}


def land(path, x0, y0, size, width):
    # A packed RG16 sample with red >= 1 is at or above sea level.
    red = subprocess.check_output([
        "magick", path, "-channel", "R", "-separate", "-depth", "8", "gray:-"
    ])
    for i, value in enumerate(red):
        if value:
            yield x0 + i % width // size, y0 + i // width // size


def check_photos(images, pages, required):
    # Decode the shipped JPEGs too: a service placeholder can have valid
    # dimensions. Average each 256² tile; only offshore tiles may be blank.
    batches = [[image] for image in INSETS]
    batches.extend(pages[i:i + 16] for i in range(0, len(pages), 16))
    for batch in batches:
        _, _, width, height = images[batch[0]]
        pixels = subprocess.check_output([
            "magick", *batch, "-scale", f"{width}x{height}!", "-depth", "8", "rgb:-"
        ])
        assert len(pixels) == 3 * len(batch) * width * height
        for i in range(0, len(pixels), 3):
            page, cell = divmod(i // 3, width * height)
            x, y, _, _ = images[batch[page]]
            tile = x + cell % width, y + cell // width
            if tile in required:
                assert pixels[i:i + 3] not in (bytes(3), b"\xff" * 3), (batch[page], tile)


def main():
    required = set(land(SCENERY / "relief.png", 0, 0, 16, 1280))
    required.update(land(SCENERY / "airport/south.png", 0, 80, 16, 1280))
    required.update(land(SCENERY / "relief/gate.png", 12, 20, 128, 2304))

    images = INSETS.copy()
    pages = sorted((TERRAIN / "cache").glob("*.jpg"))
    for page in pages:
        x, y = map(int, page.stem.split("_"))
        images[page] = (x, y, 4, 4)
    dimensions = subprocess.check_output([
        "magick", "identify", "-ping", "-format", "%m %w %h\n", *images
    ], text=True).splitlines()

    covered = set()
    uids = set()
    for (image, (x, y, width, height)), info in zip(images.items(), dimensions, strict=True):
        assert info == f"JPEG {width * 256} {height * 256}", image
        assert 0 <= x <= 80 - width and 0 <= y <= 112 - height, image
        meta = image.with_suffix(".jpg.import").read_text()
        assert "compress/mode=2" in meta and "mipmaps/generate=true" in meta, image
        assert 'path.s3tc="' in meta, image
        assert f'source_file="res://{image.relative_to(SCENERY.parent)}"' in meta, image
        uid = re.search(r'uid="uid://([a-z0-9]+)"', meta)[1]
        assert uid not in uids, image
        uids.add(uid)
        for j in range(height):
            for i in range(width):
                covered.add((x + i, y + j))

    missing = required - covered
    print(f"{len(pages)} pages, {len(INSETS)} insets; {len(required) - len(missing)}/{len(required)} land tiles")
    assert not missing, f"{len(missing)} missing zoom-16 tiles: {sorted(missing)[:10]}"
    check_photos(images, pages, required)


if __name__ == "__main__":
    main()
