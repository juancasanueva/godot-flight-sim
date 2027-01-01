"""Measures and paints that the four models of the MiG-21bis cockpit share.

Dimensions are mm from the pilot's eyes: x to the right, y down, z forward. They were solved from a
picture whose dials had to come out round; widths and heights are those of the aircraft, and what
stands in front of the pilot is about a quarter nearer than there, because the lens of the game
is wider than that of the picture.
"""
from math import cos, sin, radians

EYES = 60 # The pilot of the game sits this far ahead of that origin, where its lens frames the panel as the picture does.

# The bow: a true circle in an upright plane, down to its foot; then aft along the sill.
BOW, RADIUS, MIDDLE = 490, 320, 225 # Its distance, inner radius and the height of its centre.
SILL = (352, 300) # Inner edge of the hull, across and down, from the foot of the bow to the rear arch.
RAIL = (344, 205) # Inner upper edge of the lower rail of the closed hood; its glass begins there.
REAR = -440 # Plane of the arch at the end of the hood, where the wall behind the seat stands.
REAR_RADIUS, REAR_MIDDLE = 330, 205

PANEL = 740 # Plane of the instrument panel.
PANEL_EDGE, PANEL_TOP, PANEL_FOOT = 326, 288, 646
PEDESTAL = (97, 905) # Half its width, and its foot; it goes on downward from the panel.
WALL = ((368, 318), (432, 600)) # The side walls lean out from the sill to the consoles.
TAPER = 400 # Ahead of this distance they run in to the edges of the panel.
FLOOR = 900


def wall_x(y, z):
    """Where the side wall stands at a height and a distance."""
    (x0,y0), (x1,y1) = WALL
    x = x0+(x1-x0)*min(1,(y-y0)/(y1-y0))
    k = max(0,min(1,(z-TAPER)/(PANEL-TAPER)))
    return x+(PANEL_EDGE+8-x)*k


def rear_path(off=0):
    """Inner edge of the rear arch on the right side, `off` mm outside it: from the crown round to the
    sill. The hood has its frame there and the seat its rear wall."""
    r = REAR_RADIUS+off
    return [(r*sin(radians(3*i)),REAR_MIDDLE-r*cos(radians(3*i))) for i in range(31)]+[(r,REAR_MIDDLE+40),(r,SILL[1]),(r,SILL[1]+30)]


# Base colours before the baked light, which deepens them.
ENAMEL = '4d9097' # Turquoise of the walls, the panel and the bow.
ENAMEL_LIGHT = '65a3aa' # Caps of the edge lamps, newer plates.
ENAMEL_DEEP = '3d7a85' # Older plates and floors.
CHIP = '9fb5ad' # Bare metal and primer where the enamel has gone.
BLACK = '2b2d2f'
RED, YELLOW, ORANGE = 'a8241c', 'd6a31c', 'b0602c'
