"""Army vehicles of the invader for the campaign: armour, artillery, lorries and their burnt wrecks.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/campaign/red_army.py -- step ... [only=Name,Name] [side=4096]
Steps: mesh    models/campaign/red_army.glb, and <WORK>/red_army.json with what the surfaces need
       bake    measures places, corners and edges of the sheet into <WORK>
       look    paints red_army.webp, _normal.webp and _orm.webp
WORK names a directory for what comes between, SCANS one with the scans of ambientCG that
models/hangar/vehicles_surface.py lists. only= and side= are for drafts, which go to <WORK> as a whole.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import red_family # noqa: E402

red_family.run('red_army', ('red_army_tracked', 'red_army_tank', 'red_army_wheeled', 'red_army_trucks'))
