"""Fetch the CC0 scans of the hangar from Poly Haven into a folder outside the repository.

python3 -I models/hangar/sources.py /path/to/scans
"""
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

MODELS = """metal_tool_chest tool_cart industrial_storage_cart portable_generator korean_fire_extinguisher_01
steel_frame_shelves_01 worn_metal_rack hand_truck metal_toolbox ladder_sectioned_01 power_box_01 utility_box_01
old_military_compressor portable_welding_cart hanging_industrial_lamp modular_airduct_circular_01
modular_industrial_pipes_01 barrel_03 plastic_crate_03 old_tyre bench_vice_01 drill_press_01 industrial_wall_lamp
metal_jerrycan_green industrial_pastic_container WetFloorSign_01 metal_stool_02 cardboard_box_01 fire_alarm
combination_wrench adjustable_wrench lubricant_spray metal_trash_can security_camera_01""".split()
SURFACES = """concrete_floor_worn_001 hangar_concrete_floor box_profile_metal_sheet concrete_wall_008
painted_metal_shutter blue_metal_plate metal_plate green_metal_rust""".split()
OUTSIDE = "derelict_airfield_01"       # The panorama beyond the doors.
HEAD = {"User-Agent": "Mozilla/5.0 asset-fetch"}


def read(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=90).read()


def save(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = read(url)
        with open(path, "wb") as f:
            f.write(data)


def model(folder, name):
    entry = json.loads(read("https://api.polyhaven.com/files/" + name))["gltf"]["1k"]["gltf"]
    save(entry["url"], os.path.join(folder, name, name + ".gltf"))
    for part, info in entry["include"].items():
        save(info["url"], os.path.join(folder, name, *part.split("/")))


def surface(folder, name):
    files = json.loads(read("https://api.polyhaven.com/files/" + name))
    for title in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
        if title in files:
            save(files[title]["2k"]["jpg"]["url"], os.path.join(folder, name, title + ".jpg"))


def panorama(folder, name):
    entry = json.loads(read("https://api.polyhaven.com/files/" + name))["hdri"]["4k"]["hdr"]
    save(entry["url"], os.path.join(folder, name, name + ".hdr"))


if __name__ == "__main__":
    target = sys.argv[1]
    with ThreadPoolExecutor(8) as pool:
        jobs = [pool.submit(model, target, n) for n in MODELS] + [pool.submit(surface, target, n) for n in SURFACES] + [pool.submit(panorama, target, OUTSIDE)]
        for job, name in zip(jobs, MODELS + SURFACES + [OUTSIDE]):
            job.result()
            print(name)
