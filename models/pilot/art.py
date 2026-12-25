"""Badges, name tag and the card on the kneeboard, drawn as SVG, a unit being a millimetre. All of it is made up."""
from math import cos, pi, sin

from vehicles_art import PLAIN, round_text, text

SANS = "font-family='Liberation Sans' font-weight='700'"


def jet(x, y, size, fill, turn=0.):
    """A delta seen from above."""
    points = [(0, -1), (.10, -.45), (.16, -.10), (.72, .52), (.72, .66), (.20, .58), (.30, .86), (.30, .96), (0, .88)]
    points += [(-a, b) for a, b in reversed(points[1:-1])]
    c, s = cos(turn), sin(turn)
    return "<polygon fill='%s' points='%s'/>" % (fill, ' '.join(f'{x+size*(a*c-b*s):.2f},{y+size*(a*s+b*c):.2f}' for a, b in points))


def threads(wide, high, step=.55):
    return ''.join(f"<line x1='0' x2='{wide}' y1='{y*step}' y2='{y*step+.35}' stroke='#000' stroke-opacity='.16' stroke-width='.2'/>" for y in range(int(high/step)))


def tower(x, foot, high, wide, fill):
    return (f"<rect x='{x-wide/2}' y='{foot-high}' width='{wide*.26}' height='{high}' fill='{fill}'/><rect x='{x+wide*.24}' y='{foot-high}' width='{wide*.26}' height='{high}' fill='{fill}'/>"
            + ''.join(f"<rect x='{x-wide/2}' y='{foot-high+high*k}' width='{wide}' height='{high*.05}' fill='{fill}'/>" for k in (0, .22, .46)))


def pictures():
    skyline = ''.join(f"<rect x='{x}' y='{56-h}' width='{w}' height='{h}' fill='#20262b'/>" for x, w, h in
                      ((9, 6, 9), (15, 5, 14), (20, 4, 10), (24, 6, 19), (30, 3, 12), (33, 5, 25), (38, 4, 15), (42, 6, 21), (48, 5, 12), (53, 5, 17), (58, 6, 10), (64, 7, 7)))
    squadron = ("<circle cx='40' cy='40' r='40' fill='#2b2f24'/><circle cx='40' cy='40' r='37.6' fill='#7d5a24'/><circle cx='40' cy='40' r='36.6' fill='#1c2a38'/>"
                "<clipPath id='c'><circle cx='40' cy='40' r='26.5'/></clipPath><g clip-path='url(#c)'><rect width='80' height='80' fill='#8f5526'/>"
                "<rect width='80' height='33' fill='#a9763a'/><circle cx='40' cy='44' r='13' fill='#c99a4e'/>" + skyline +
                "<rect y='55' width='80' height='30' fill='#23425a'/>" + ''.join(f"<rect x='{16+k*5 % 40}' y='{58+k*2.4}' width='{12-k}' height='.9' fill='#5f7f92'/>" for k in range(5)) + "</g>"
                "<circle cx='40' cy='40' r='26.8' fill='none' stroke='#7d5a24' stroke-width='1.2'/>" + jet(40, 32, 15, '#c9ccc6', .45)
                + round_text('SKYLINE FLIGHT', 29.2, 6.6, 40, True, '#cdbb8c') + round_text('ANY CITY ANY SKY', 34.0, 5.2, 40, False, '#cdbb8c') + threads(80, 80))
    wing = ("<circle cx='40' cy='40' r='40' fill='#2b2f24'/><circle cx='40' cy='40' r='37.6' fill='#5b6148'/><circle cx='40' cy='40' r='36.6' fill='#33382a'/>"
            + ''.join(f"<path d='M40 {52-k*7} C{26-k} {50-k*7} {14+k} {42-k*6.2} {7+k*3} {30-k*4} C{16+k*2} {36-k*5} {28} {40-k*6} 40 {42-k*6} C52 {40-k*6} {64-k*2} {36-k*5} {73-k*3} {30-k*4} C{66-k} {42-k*6.2} {54+k} {50-k*7} 40 {52-k*7}Z' fill='{c}'/>"
                      for k, c in ((0, '#8f8a68'), (1, '#6f6d52')))
            + tower(40, 66, 34, 11, '#8a4a2c') + "<rect x='12' y='59.4' width='56' height='1.8' fill='#8a4a2c'/><path d='M12 52 Q26 60 40 34 Q54 60 68 52' fill='none' stroke='#8a4a2c' stroke-width='1.1'/>"
            + round_text('07', 29.0, 7, 40, False, '#b9b48e') + threads(80, 80))
    feather = lambda s: ''.join(f"<path d='M{31+s*3.2} {8.6+k*1.05} L{31+s*(21-k*2.6)} {5.2+k*1.5} L{31+s*(19-k*2.6)} {6.6+k*1.5} L{31+s*3.2} {9.6+k*1.05}Z' fill='#b8945a'/>" for k in range(4))
    tag = ("<rect x='1.6' y='1.6' width='58.8' height='27.8' rx='1.5' fill='none' stroke='#6d5734' stroke-width='.45' stroke-dasharray='1.4 .8'/>"
           + feather(1) + feather(-1) + "<path d='M27.6 6 h6.8 v4.6 q0 3 -3.4 4.4 q-3.4 -1.4 -3.4 -4.4Z' fill='#b8945a'/>"
           + text('SKYLINE 01', 31, 21.4, 5.4, '#b8945a', SANS) + text('FLIGHT LEAD', 31, 26.8, 3.9, '#b8945a', SANS))
    lines = [('TAKEOFF', None), ('Rotate', '150 KT'), ('Climb', '350 KT'), ('Push', '14 20'), ('ROUTE', None), ('1  Pier', '042 / 11'), ('2  Bridge', '318 / 07'), ('3  Bay', '275 / 16'),
             ('4  Range', '190 / 23'), ('FUEL', None), ('Joker', '5.0'), ('Bingo', '3.8'), ('LANDING', None), ('Tower', '257.8'), ('Runway', '28 L')]
    card = "<rect width='98' height='130' fill='#e4e0d0'/><rect x='6' y='16' width='86' height='11' fill='#26394a'/>" + text('MISSION CARD  07', 49, 24.6, 8, '#eee', SANS)
    for i, (a, b) in enumerate(lines):
        y = 34.5+i*6.1
        if b:
            card += text(a, 9, y, 4.7, '#222', PLAIN, 'start')+text(b, 88, y, 4.7, '#1c3f7a', PLAIN, 'end')+f"<rect x='8' y='{y+1.3}' width='82' height='.3' fill='#999'/>"
        else:
            card += f"<rect x='6' y='{y-4.6}' width='86' height='5.8' fill='#c7c2ad'/>"+text(a, 9, y, 4.6, '#222', SANS, 'start')
    card += "<path d='M70 55 q8 -6 16 1 M62 98 l6 4 10 -11' fill='none' stroke='#a0301c' stroke-width='.8'/>"
    return {'squadron': (80, 80, squadron), 'wing': (80, 80, wing), 'tag': (62, 31, tag), 'card': (98, 130, card),
        'call': (86, 22, text('SKYLINE', 43, 16.5, 14, '#24282a', SANS)), 'number': (60, 40, text('07', 30, 34, 38, '#24282a', SANS)),
        'emblem': (60, 60, jet(30, 30, 27, '#24282a', pi*.25))}
