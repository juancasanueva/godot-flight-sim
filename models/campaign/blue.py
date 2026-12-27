"""Vehicles of the defenders of the campaign, a present-day army in tan and in green, each with its burnt wreck.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/campaign/blue.py -- mesh bake look
Steps, names and environment are those of site.py; the results are blue.glb, blue.webp, blue_normal.webp and
blue_orm.webp. For little memory, run 'mesh bake' and 'look' one after the other.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import site_kit # noqa: E402 (first, it knows the way to models/hangar)
import blue_paint # noqa: E402
import blue_battery # noqa: E402
import blue_tank # noqa: E402
import blue_tracked # noqa: E402
import blue_wheeled # noqa: E402
import site_paint # noqa: E402
from blue_paint import GREEN, TAN # noqa: E402

# colour, roughness, metal, what it is, how worn, how dirty.
FINISHES = {
    'tan': (TAN, .82, 0, 'armour', .55, .75), 'green': (GREEN, .82, 0, 'armour', .55, .85),
    'camouflage': (GREEN, .82, 0, 'camouflage', .55, .85), 'chassis': ((.040, .042, .034), .8, 0, 'armour', .5, 1.1),
    'dark': ((.020, .020, .019), .8, 0, 'armour', .3, .8), 'green steel': ((.060, .070, .038), .7, 0, 'armour', .9, .7),
    'gunmetal': ((.030, .031, .033), .45, .6, 'paint', .5, .4), 'chrome': ((.48, .47, .45), .28, 1, 'plain', 0, .3),
    'track': ((1, 1, 1), .6, .5, 'track', 0, .5), 'pad': ((1, 1, 1), .9, 0, 'pad', 0, .3),
    'wheel rubber': ((1, 1, 1), .9, 0, 'pad', 0, .5), 'tyre': ((1, 1, 1), .92, 0, 'tyre', 0, .2),
    'tyre wall': ((1, 1, 1), .9, 0, 'sidewall', 1., .5), 'mud flap': ((.030, .029, .028), .85, 0, 'rubber', .9, .9),
    'tan grille': (TAN, .82, 0, 'grille', .5, .7), 'green grille': (GREEN, .82, 0, 'grille', .5, .7),
    'tan mesh': (TAN, .82, 0, 'perforated', .5, .7), 'green mesh': (GREEN, .82, 0, 'perforated', .5, .7),
    'array': (TAN*.86, .85, 0, 'array', .3, .5), 'glass': ((.012, .015, .016), .06, 0, 'pane', 0, .25),
    'prism': ((1, 1, 1), .1, 0, 'prism', 0, .2), 'mirror': ((.62, .66, .70), .06, .9, 'plain', 0, .3),
    'lens': ((.55, .56, .54), .12, .5, 'plain', 0, .3), 'lamp red': ((.28, .012, .008), .2, 0, 'plain', 0, .4),
    'lamp amber': ((.55, .16, .012), .25, 0, 'plain', 0, .4), 'white': ((.62, .60, .54), .5, 0, 'armour', .6, .6),
    'canvas tan': ((.26, .205, .125), .95, 0, 'cloth', 0, .7),
            'canvas green': ((.055, .064, .036), .95, 0, 'cloth', 0, .8),
    'bags': ((.060, .066, .040), .95, 0, 'bags', 0, .6), 'strap': ((.045, .043, .032), .9, 0, 'cloth', 0, .4),
    'wire': ((.10, .092, .080), .6, .6, 'rust', 0, .5), 'wood': ((.30, .23, .15), .85, 0, 'wood', 0, .6),
    'void': ((.004, .004, .004), .98, 0, 'plain', 0, 0),
    'charred tan': (TAN, .85, 0, 'charred', .6, .35), 'charred green': (GREEN, .85, 0, 'charred', .6, .35),
    'burnt': ((1, 1, 1), .8, .3, 'burnt steel', 0, .3),
            'burnt sheet': ((1.05, .98, .95), .8, .25, 'burnt steel', 0, .3),
    'burnt grille': ((.035, .031, .029), .95, 0, 'grille', 0, .2),
            'burnt tyre': ((1, 1, 1), .96, 0, 'burnt tyre', 0, .2),
    'charcoal': ((.34, .32, .30), .97, 0, 'charcoal', 0, .2), 'ash': ((1, 1, 1), .97, 0, 'ash', 0, 0),
}
SHADE = {'void': .1, 'dark': .6}
# Flat pieces that small parts are cut from: wide, high, density.
SIZES = {k: (1.6, .5, 1.) for k in FINISHES} | {'tan': (3., .8, 1.), 'green': (3., .8, 1.), 'burnt': (3., .8, .8),
                                                'void': (.6, .6, .3),
                                                'track': (2., .5, 1.), 'chassis': (2.6, .6, 1.)}
# Finishes that nobody sees from near get fewer pixels.
THIN = {'void': .1, 'chassis': .7, 'dark': .5, 'ash': .4, 'track': .8, 'burnt': .85, 'canvas green': .8}
PARTS = {f.__name__.title().replace('_', ''): f for f in (
    blue_tank.abrams, blue_tank.abrams_wreck, blue_tracked.bradley, blue_tracked.bradley_wreck, blue_tracked.paladin,
                                                          blue_tracked.paladin_wreck,
    blue_wheeled.humvee, blue_wheeled.humvee_wreck, blue_wheeled.avenger, blue_wheeled.avenger_wreck,
                                                          blue_wheeled.cargo_truck, blue_wheeled.cargo_truck_wreck,
    blue_battery.patriot_launcher, blue_battery.patriot_launcher_wreck, blue_battery.patriot_radar,
                                                          blue_battery.patriot_radar_wreck)}


def look(*args):
    site_paint.look(*args, FINISHES, blue_paint.pictures(), dust=(.27, .22, .155), shade=SHADE)


site_kit.run('blue', PARTS, FINISHES, look, reach=(.07, 1.), edges=(.010, .005), sizes=SIZES, thin=THIN, more=('flat',))
