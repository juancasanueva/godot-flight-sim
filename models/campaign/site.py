"""Installations that both sides of the campaign fight for, each with its ruin beside it, all on one sheet.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/campaign/site.py -- mesh bake look
Steps: mesh    models/campaign/site.glb, and what the surfaces need into <work>
       bake    places, normals, corners and edges of the sheet, in tiles, into <work>
       look    paints site.webp (colour), site_normal.webp and site_orm.webp
Names of models after the steps build only these. SCANS names the directory with the scans of ambientCG that
vehicles_surface.py and site_paint.py list, WORK one for what comes between. For a preview: OUT names another
directory, SIDE a smaller sheet, TILES in how many parts each way it is measured.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import site_ground # noqa: E402
import site_kit # noqa: E402
import site_masts # noqa: E402
import site_paint # noqa: E402
import site_shelters # noqa: E402
import site_stores # noqa: E402

# colour, roughness, metal, what it is, how worn, how dirty.
FINISHES = {
    'concrete': ((.36, .335, .29), .86, 0, 'concrete', 1., .8),
            'old concrete': ((.27, .25, .215), .9, 0, 'concrete', 1., 1.),
    'slab': ((.31, .295, .26), .88, 0, 'concrete', 0, .9), 'plaster': ((.50, .47, .39), .85, 0, 'concrete', 0, .8),
    'inner concrete': ((.26, .245, .22), .9, 0, 'concrete', 1., .6), 'broken': ((1, 1, 1), .95, 0, 'broken', 0, .4),
    'black broken': ((.42, .40, .38), .95, 0, 'broken', 0, .3),
            'scorched': ((.31, .29, .25), .92, 0, 'scorched', 1., .5),
    'inner scorched': ((.16, .15, .135), .95, 0, 'scorched', 1., .3),
    'wall sheet': ((.40, .395, .335), .62, 0, 'sheet', .55, .8),
            'roof sheet': ((.235, .25, .235), .62, 0, 'sheet', .8, .8),
    'inner sheet': ((.24, .235, .20), .8, 0, 'sheet', .4, .6), 'skylight': ((.50, .52, .47), .3, 0, 'plain', 0, 1.),
    'burnt sheet': ((1, 1, 1), .8, .4, 'burnt sheet', 0, .3), 'burnt': ((1, 1, 1), .8, .35, 'burnt', 0, .4),
    'door steel': ((.115, .135, .095), .6, 0, 'paint', .8, .9),
            'green steel': ((.070, .085, .046), .62, 0, 'paint', .8, .9),
    'grey steel': ((.215, .225, .215), .55, 0, 'paint', .8, .9),
            'dark steel': ((.045, .047, .046), .6, 0, 'paint', .6, .9),
    'inner steel': ((.15, .15, .135), .7, 0, 'paint', .6, .8),
            'white steel': ((.58, .565, .52), .5, 0, 'paint', .7, .9),
    'red steel': ((.34, .045, .028), .5, 0, 'paint', .6, .7),
            'yellow steel': ((.52, .30, .035), .5, 0, 'paint', .9, .9),
    'blue steel': ((.045, .09, .17), .5, 0, 'paint', .8, .9), 'tan steel': ((.36, .29, .185), .7, 0, 'paint', .7, 1.),
    'drum green': ((.070, .085, .046), .6, 0, 'drum', .9, .9), 'drum blue': ((.045, .09, .17), .5, 0, 'drum', .9, .9),
    'box green': ((.085, .10, .055), .7, 0, 'sheet', .7, .9), 'box brown': ((.23, .085, .045), .65, 0, 'sheet', .9, .9),
    'box grey': ((.26, .275, .27), .6, 0, 'sheet', .7, .9),
            'tank plates': ((.55, .535, .47), .48, 0, 'plates', .75, .8),
    'zinc': ((.42, .425, .415), .5, .8, 'zinc', .8, .8), 'rust': ((1, 1, 1), .9, 0, 'rust', 0, .4),
    'soil': ((.85, .80, .74), .96, 0, 'soil', 0, 0), 'burnt soil': ((.26, .235, .21), .96, 0, 'soil', 0, 0),
    'turf': ((.80, .80, .74), .96, 0, 'turf', 0, 0), 'gravel': ((.42, .40, .36), .95, 0, 'gravel', 0, .6),
    'dust': ((1, 1, 1), .97, 0, 'dust', 0, 0),
    'crater': ((1, 1, 1), .96, 0, 'crater', 1., 0), 'crater earth': ((1, 1, 1), .96, 0, 'crater', 0, 0),
    'canvas': ((.27, .225, .145), .93, 0, 'cloth', 0, .8), 'canvas green': ((.085, .092, .052), .93, 0, 'cloth', 0, .8),
    'inner canvas': ((.10, .088, .060), .95, 0, 'cloth', 0, .5),
            'burnt canvas': ((.028, .026, .023), .97, 0, 'cloth', 0, .3),
    'sandbag': ((.37, .30, .195), .95, 0, 'sandbags', 0, .8),
            'burnt bag': ((.10, .083, .06), .95, 0, 'sandbags', 0, .4),
    'gabion': ((.35, .295, .205), .95, 0, 'gabion', 0, .6), 'burnt gabion': ((.12, .10, .075), .95, 0, 'gabion', 0, .4),
    'net': ((1.25, 1.2, 1.1), .95, 0, 'net', 0, .4), 'burnt net': ((.18, .16, .14), .95, 0, 'net', 0, .3),
    'glass': ((.012, .017, .018), .07, 0, 'glass', 0, .3), 'void': ((.006, .006, .006), .95, 0, 'plain', 0, 0),
    'rubber': ((.024, .024, .023), .85, 0, 'rubber', 1., 1.), 'wood': ((.33, .255, .165), .85, 0, 'wood', 0, .7),
    'green wood': ((.095, .10, .055), .85, 0, 'wood', 0, .8), 'charcoal': ((1, 1, 1), .97, 0, 'charcoal', 0, .2),
    'ash': ((1, 1, 1), .97, 0, 'ash', 0, 0), 'porcelain': ((.12, .040, .022), .16, 0, 'plain', 0, .5),
    'grey porcelain': ((.38, .39, .38), .2, 0, 'plain', 0, .5), 'orange': ((.55, .13, .02), .7, 0, 'cloth', 0, .5),
}
# Light that a room without a lamp does not get; the game knows only the open sky.
SHADE = {'inner sheet': .35, 'inner concrete': .4, 'inner scorched': .4, 'inner steel': .45, 'inner canvas': .4,
         'void': .1}
SIZES = {'rust': (5, .8, 1.), 'broken': (6, 2, 1.), 'black broken': (6, 2, 1.), 'burnt': (6, 2, 1.),
         'grey steel': (6, 1.6, 1.),
         'void': (1, 1, .3), 'charcoal': (4, 1.2, 1.), 'zinc': (6, 1.2, 1.), 'concrete': (6, 2, 1.), 'slab': (4, 2, 1.)}
# Finishes that nobody sees from near get fewer pixels.
THIN = {'inner sheet': .32, 'inner concrete': .4, 'inner scorched': .45, 'inner canvas': .5, 'slab': .4, 'gravel': .6,
        'ash': .7, 'burnt soil': .8,
        'void': .1, 'soil': .8, 'burnt sheet': .8, 'roof sheet': .85, 'skylight': .4, 'concrete': .85,
        'old concrete': .85, 'plaster': .85}
PARTS = {f.__name__.title().replace('_', ''): f for f in (
    site_shelters.shelter, site_stores.fuel_tank, site_shelters.hangar, site_shelters.bunker, site_shelters.command,
                                                          site_stores.depot,
    site_masts.tower, site_masts.site_radar, site_masts.power, site_stores.tents, site_stores.revetment,
    site_ground.crater, site_ground.crater_small, site_ground.rubble)}


def look(*args):
    site_paint.look(*args, FINISHES, site_ground.pictures(), shade=SHADE)


site_kit.run('site', PARTS, FINISHES, look, reach=(.30, 3.2), edges=(.05, .025), sizes=SIZES, thin=THIN)
