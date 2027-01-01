"""Finishes of the landing gear and its wells. Colours are linear; the kinds are those of vehicles_surface.py."""
from vehicles_art import stencil, text
from vehicles_surface import FINISHES as SHOP

# colour, roughness, metal, what it is, how worn, how dirty.
FINISHES = {
    'leg': ((.265, .300, .305), .40, 0, 'paint', .75, .95), 'hub': ((.022, .165, .060), .42, 0, 'paint', 1.0, 1.1),
    'bare': ((.58, .57, .52), .40, 1, 'metal', .5, .9), 'green grey': ((.235, .300, .262), .42, 0, 'paint', .6, .9),
    'duct': ((.40, .385, .325), .46, 0, 'paint', .55, 1.), 'tank': ((.115, .330, .310), .42, 0, 'paint', .6, .9),
    'bay': ((.285, .290, .262), .50, 0, 'paint', .6, 1.1), 'primer': ((.34, .39, .045), .52, 0, 'paint', .8, .9),
    'pipe': ((.62, .345, .022), .40, 0, 'plastic', .4, .9), 'bottle': ((.018, .120, .420), .30, 0, 'paint', .6, .7),
    'cast steel': ((.10, .098, .092), .50, 0, 'paint', .9, 1.2), 'wrap': ((.38, .31, .20), .9, 0, 'cloth', 0, 1.1),
    'silver hose': ((.42, .42, .41), .5, 1, 'metal', .3, 1.), 'nose tyre': ((.024, .0235, .023), .82, 0, 'tyre', .4, 1.4),
    'tag': ((.50, .020, .012), .5, 0, 'plastic', .2, .6),
    **{k: SHOP[k] for k in ('red', 'black', 'zinc', 'steel', 'chrome', 'aluminium', 'brass', 'rubber', 'tyre', 'hose', 'plastic', 'plate',
                            # These the painter asks for by name.
                            'hazard', 'chequer', 'tread', 'floor', 'punched', 'grip', 'grey rubber', 'lens')},
}


def use(surface, main, nose):
    """Hand the table to the painter. The nose tyre takes the place of its second tyre."""
    table = dict(FINISHES)
    table['grey rubber'] = table['nose tyre']
    surface.FINISHES = table
    surface.NAMES = list(table)
    surface.OWN = {}
    surface.UNBAKED = [surface.NAMES.index('lens')]
    surface.TREAD = (main, nose)
    surface.STAND = {'Walls': (0, 0, 3), 'Wells': (0, 0, 3), 'Marks': (0, 0, 3)}
    surface.INWARD = {'Walls'}


def pictures():
    small = "font-family='Noto Sans' font-weight='700'"
    lines = lambda rows, wide, high, size: f"<rect width='{wide}' height='{high}' fill='#14151a'/>"+''.join(
        text(row, wide/2, high*(i+.8)/len(rows)*.94, size, '#d8d8d2', small) for i, row in enumerate(rows))
    return {
        'tank3': (300, 34, stencil('ТОПЛИВНЫЙ БАК 3', 300, 34)),
        'pressure': (92, 34, text('СИГНАЛИЗАТОР', 46, 14, 11.5, '#14130f', small)+text('ДАВЛЕНИЯ', 46, 29, 11.5, '#14130f', small)),
        'data': (70, 34, lines(('ГА 92  РЕЛЕ', 'ОТКЛ. АП-ИТ', 'БУСТ. СИСТ.'), 70, 34, 8.5)),
        'nitrogen': (90, 22, text('АЗОТ', 45, 17, 18, '#101010', small)),
    }
