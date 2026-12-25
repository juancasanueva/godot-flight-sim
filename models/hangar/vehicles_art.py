"""Stencils, signs and dials of the ground vehicles, drawn as SVG. No real maker or sign is copied."""
import subprocess
from math import cos, pi, sin

NARROW = "font-family='Noto Sans' font-stretch='condensed' font-weight='800'"
PLAIN = "font-family='Liberation Sans' font-weight='700'"


def text(words, x, y, size, fill='#111', font=PLAIN, anchor='middle', more=''):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' text-anchor='{anchor}' {font} {more}>{words}</text>"


def stencil(words, wide, high, fill='#14130f', size=.98):
    """Paint through a stencil: every round letter keeps its bridges."""
    room = [1.4 if c in 'WM' else .55 if c in ' .I' else 1 for c in words]
    middle = [wide*(sum(room[:i])+room[i]/2)/sum(room) for i in range(len(words))]
    bridge = ''.join(f"<rect x='{middle[i]-high*.022}' y='0' width='{high*.045}' height='{high}' fill='#000'/>"
                     for i, c in enumerate(words) if c in 'OQ0689BPRDA')
    return (f"<mask id='m'><rect width='{wide}' height='{high}' fill='#fff'/>{bridge}</mask><g mask='url(#m)'>" +
            ''.join(text(c, middle[i], high*.86, high*size, fill, NARROW) for i, c in enumerate(words))+'</g>')


def sign(head, colour, lines, wide, high, ink='#fff', symbol=''):
    """A sticker with a coloured head."""
    top = high*.34
    size = [min((high-top)/len(lines)*.74, wide*1.36/len(t)) for t in lines] # Capitals are about .68 wide.
    body = ''.join(text(t, wide/2, top+(high-top)*(i+.78)/len(lines), z) for i, (t, z) in enumerate(zip(lines, size)))
    return (f"<rect width='{wide}' height='{high}' rx='{high*.06}' fill='#e9e7df'/><rect width='{wide}' height='{top}' rx='{high*.06}' fill='{colour}'/>"
            f"<rect x='{high*.025}' y='{high*.025}' width='{wide-high*.05}' height='{high*.95}' rx='{high*.05}' fill='none' stroke='#222' stroke-width='{high*.02}'/>"
            + text(head, wide/2, top*.80, top*.80, ink) + body + symbol)


def dial(x, marks, words, needle, red=None):
    out = f"<circle cx='{x}' cy='50' r='40' fill='#0c0d0e'/>"
    for i in range(marks+1):
        a = pi*(.75+1.5*i/marks)
        long = 9 if i % 2 == 0 else 5
        out += (f"<line x1='{x+36*cos(a)}' y1='{50+36*sin(a)}' x2='{x+(36-long)*cos(a)}' y2='{50+(36-long)*sin(a)}' "
                f"stroke='{'#d33' if red and i >= red else '#ddd'}' stroke-width='1.8'/>")
    a = pi*(.75+1.5*needle)
    out += text(words, x, 76, 9, '#ccc')
    out += f"<line x1='{x-7*cos(a)}' y1='{50-7*sin(a)}' x2='{x+30*cos(a)}' y2='{50+30*sin(a)}' stroke='#f06a1c' stroke-width='2.6'/>"
    return out+f"<circle cx='{x}' cy='50' r='5' fill='#222'/>"


def round_text(words, radius, size, centre, top=True, fill='#fff'):
    """Letters along a circle, for tyres."""
    out, step = '', size*.68/radius
    for i, c in enumerate(words):
        a = (i-(len(words)-1)/2)*step
        turn = a if top else -a+pi
        x, y = centre+radius*sin(turn), centre-radius*cos(turn)
        spin = turn*180/pi+(0 if top else 180)
        out += f"<text transform='translate({x} {y}) rotate({spin})' y='{size*.36}' font-size='{size}' fill='{fill}' text-anchor='middle' {PLAIN}>{c}</text>"
    return out


def tyre(words, small, radius, r2, half, size):
    c = half*1000
    out = round_text(words, radius*1000, size, c)+round_text(words, radius*1000, size, c, False)
    for turn in (90, 270):
        out += f"<g transform='rotate({turn} {c} {c})'>{round_text(small, r2*1000, size*.45, c)}</g>"
    return out


# Name: width and height of the drawing, and what is on it. Pixels per unit follow below.
def pictures():
    warn = "<path d='M{0} {1} l{2} {3} h-{4} z' fill='#f2b705' stroke='#111' stroke-width='1.5' stroke-linejoin='round'/>"
    triangle = lambda x, y, s: warn.format(x, y, s*.5, s*.88, s)+f"<rect x='{x-s*.045}' y='{y+s*.30}' width='{s*.09}' height='{s*.30}'/><rect x='{x-s*.045}' y='{y+s*.67}' width='{s*.09}' height='{s*.09}'/>"
    lift = "<g stroke='#111' stroke-width='3' fill='none'><path d='M10 50 l22 -14 l-22 -14 M32 50 l-22 -14 l22 -14'/><path d='M7 50 h28 M7 20 h28'/></g>"
    knob = ''.join(f"<path d='M{x} {y} l6 -10 l6 10 z' fill='#ddd' transform='rotate({a} {x+6} {y-5})'/>" for x, y, a in ((40, 14, 0), (40, 96, 180)))
    return {
        'stencil_tow': (270, 78, stencil('TOW 07', 270, 78)),
        'stencil_sfo': (300, 52, stencil('SFO 07', 300, 52)),
        'stencil_lift': (300, 75, stencil('LIFT 07', 300, 75)),
        'stencil_psi': (170, 30, stencil('TYRE 7.5 BAR', 170, 30, size=.72)),
        'drawbar': (260, 30, stencil('DRAWBAR PULL 22 KN', 260, 30, size=.66)),
        'crush_text': (420, 50, stencil('DO NOT ENTER  PROP FRAME FIRST', 420, 50, size=.40)),
        'tape': (330, 50, ''.join(f"<rect x='{i*66}' width='66' height='50' fill='{'#b32018' if i % 2 else '#cfcfca'}'/>" for i in range(5))),
        'grit': (700, 240, "<rect x='4' y='4' width='692' height='232' rx='16' fill='#1d1d1c'/>"),
        'roof': (310, 150, stencil('07', 310, 150, size=1.05)),
        'maker': (100, 60, "<rect width='100' height='60' fill='#a8a8a2'/><rect x='2' y='2' width='96' height='56' fill='none' stroke='#333'/>"
                  + text('TOW TRACTOR', 50, 14, 9)+text('SERIAL  07-0417', 50, 26, 6.5)+text('MASS  3150 KG', 50, 36, 6.5)+text('ENGINE  42 KW', 50, 46, 6.5)
                  + ''.join(f"<circle cx='{x}' cy='{y}' r='2' fill='#555'/>" for x in (5, 95) for y in (5, 55))),
        'capacity': (160, 55, sign('LOAD LIMIT', '#1c4f8f', ['DRAWBAR 22 KN', 'DECK 400 KG'], 160, 55)),
        'capacity_lift': (180, 75, sign('MAXIMUM LOAD', '#1c4f8f', ['230 KG  -  2 PERSONS', 'WIND 0 M/S  INDOOR ONLY'], 180, 75)),
        'no_riders': (100, 50, sign('CAUTION', '#f2b705', ['NO RIDERS'], 100, 50, '#111')),
        'fuel': (120, 50, sign('DIESEL ONLY', '#2f7a35', ['60 L'], 120, 50)),
        'battery': (130, 55, sign('WARNING', '#d9691a', ['BATTERY 24 V', 'EXPLOSIVE GAS'], 130, 55)),
        'dc24': (130, 55, sign('DC 24 V', '#1c4f8f', ['4 X 6 V  225 AH'], 130, 55)),
        'crush': (100, 55, "<rect width='100' height='55' fill='#f2b705'/>"+triangle(20, 8, 30)+text('KEEP', 66, 24, 15)+text('CLEAR', 66, 42, 15)),
        'hot': (50, 100, "<rect width='50' height='100' fill='#f2b705'/>"+triangle(25, 8, 34)+text('HOT', 25, 66, 17)+text('SURFACE', 25, 84, 10)),
        'extinguisher': (62, 85, "<rect width='62' height='85' fill='#ddd9cc'/><rect width='62' height='20' fill='#a51f16'/>"+text('FIRE', 31, 15, 13, '#fff')
                         + ''.join(f"<rect x='6' y='{28+i*8}' width='{50-(i*7) % 13}' height='3' fill='#555'/>" for i in range(7))),
        'ground': (120, 55, sign('NOTICE', '#1c4f8f', ['CHARGE WHEN PARKED', '230 V  16 A'], 120, 55)),
        'lift_plate': (120, 55, "<rect width='120' height='55' fill='#a8a8a2'/>"+text('SCISSOR LIFT', 60, 16, 11)+text('SERIAL  07-0032', 60, 30, 7.5)+text('MASS  1180 KG', 60, 42, 7.5)),
        'harness': (120, 75, sign('CAUTION', '#f2b705', ['KEEP GATE CLOSED', 'STAY INSIDE RAILS'], 120, 75, '#111')),
        'handbook': (130, 90, "<rect width='130' height='90' fill='#d8d4c6'/>"+text('OPERATOR', 65, 36, 17)+text('HANDBOOK', 65, 58, 17)),
        'sign': (620, 220, "<rect width='620' height='220' rx='10' fill='#dedbd0'/><rect x='9' y='9' width='602' height='202' rx='6' fill='none' stroke='#26282b' stroke-width='5'/>"
                 + text('SFO 07', 185, 126, 100, '#1c1e21', NARROW)+f"<g transform='translate(355 6) scale(2.2)'>{lift}</g>"+text('LIFT', 525, 120, 62, '#1c1e21', NARROW)
                 + text('PLATFORM  230 KG', 310, 192, 30, '#1c1e21')),
        'plate_controls': (200, 26, "<rect width='200' height='26' fill='#17181a'/>"+''.join(text(t, 14+i*34+8, 17, 6.5, '#ddd') for i, t in enumerate(('BEACON', 'LAMPS', 'WORK', 'WIPER', 'HORN')))),
        'gauges': (290, 97, "<rect width='290' height='97' fill='#101112'/>"+dial(60, 8, 'KM/H', .12)+dial(145, 6, 'FUEL', .62, 6)+dial(230, 6, 'TEMP', .45, 5)),
        'panel': (220, 100, "<rect width='220' height='100' fill='#1b1c1e'/><rect x='3' y='3' width='214' height='94' fill='none' stroke='#8a8a84'/>"+knob
                  + text('STOP', 182, 92, 11, '#e44')+text('LIFT', 95, 92, 8, '#ddd')+text('DRIVE', 122, 92, 8, '#ddd')+text('HORN', 148, 92, 7, '#ddd')
                  + "<circle cx='105' cy='28' r='4' fill='#3c3'/><circle cx='125' cy='28' r='4' fill='#c93'/>"),
        'tyre': (530, 530, tyre('RAMP MASTER', '6.50-10  10 PR', .212, .206, .265, 30)),
        'lifttyre': (360, 360, tyre('NON MARKING', '390 X 130', .1625, .1625, .18, 15)),
        'wheelmarks': (300, 300, "<rect x='140' y='30' width='20' height='13' fill='#2f7a35'/>"),
        'kilo_plate': (190, 46, "<rect width='190' height='46' fill='#e9e7df'/><rect width='46' height='46' fill='#1c4f8f'/>"+text('i', 23, 34, 32, '#fff')
                       + text('MAX 150 KG', 117, 21, 17)+text('ONE PERSON', 117, 38, 13)),
        'chock': (200, 50, stencil('SFO 07', 200, 50, '#d9d5c4')),
    }


def draw(names, work, density=2400, all_=None):
    """PNG files with density pixels per metre, a unit being a millimetre."""
    out = {}
    all_ = all_ or pictures()
    for name in names:
        wide, high, body = all_[name]
        path = work/f'art_{name}.png'
        svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {wide} {high}' width='{wide}' height='{high}'>{body}</svg>"
        scale = min(density/1000, 1800/wide)
        subprocess.run(['rsvg-convert', '-w', str(round(wide*scale)), '-h', str(round(high*scale)), '-o', str(path)], input=svg.encode(), check=True)
        out[name] = path
    return out
