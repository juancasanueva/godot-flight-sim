"""Shared ground-plan geometry for offline airport bakes, in local east/south metres."""
import math


def project(lon, lat, origin, tile_width):
    def mercator(value):
        return math.asinh(math.tan(math.radians(value)))
    x = (float(lon) - origin[0]) * 4096 / 360
    z = (mercator(origin[1]) - mercator(float(lat))) * 2048 / math.pi
    return complex(round(x * tile_width, 2), round(z * tile_width, 2))


def return_lane(a, b, offset):
    side = -1j * (b - a) / abs(b - a) * offset
    start, end = a + .04 * (b - a), a + .73 * (b - a)
    return [start, start + side, end + side, end]


def point(p):
    return [round(p.real, 2), round(p.imag, 2)]


def buildings(bounds):
    for x, z, width, depth, height, angle in bounds:
        yield complex(x, z), complex(math.cos(angle), -math.sin(angle)), width / 2, depth / 2


def place(stops, taxi, bounds):
    halls = list(buildings(bounds))

    def blocked(p, margin):
        for center, rotation, width, depth in halls:
            delta = (p - center) * rotation
            if abs(delta.real) < width + margin and abs(delta.imag) < depth + margin:
                return True
        return False

    # Competing centre/left/right stop positions share a bay. Keep wings clear
    # even at adjacent angled stands, and leave the taxi spine open.
    spine = []
    for path in taxi:
        for a, b in zip(path, path[1:]):
            steps = max(1, math.ceil(abs(b - a) / 8))
            spine.extend(a + (b - a) * i / steps for i in range(steps + 1))
    occupied, stands = [], []
    for _, stop, back in stops:
        for offset in (10, 17, 24, 31):
            center = stop + back * offset
            if blocked(center, 21) or min(abs(center - p) for p in spine) < 37:
                continue
            if any(abs(center - p) < 50 for p in occupied):
                continue
            # Find the facade along the jet bridge axis from the front door.
            cab = center + 5.2j * back - 13.55 * back
            length = next((d for d in range(1, 60) if blocked(cab - back * d, 0)), 0)
            stands.append(point(center) + [round(math.atan2(back.real, back.imag), 5),
                                           length if length >= 12 else 0])
            occupied.append(center)
            break
    return stands


def layer(paths, color, width, fill="none", dash="none"):
    svg = []
    svg.append(f'<g stroke="#{color}" fill="{fill}" stroke-width="{width}" stroke-dasharray="{dash}">')
    for path in paths:
        points = " ".join(f"{p.real:.2f},{p.imag:.2f}" for p in path)
        svg.append(f'<polyline points="{points}"/>')
    svg.append('</g>')

    return "".join(svg)


def pavement(aprons, leads, roads, taxi):
    # Lay taxi spines across road underpasses; keep thin guidance lines
    # in the plan as vector geometry, not block-compressed texels.
    return "".join([
        layer(aprons, "948f82", 3, "#98968e"),
        layer(leads, "98968e", 42),
        roads,
        layer(taxi, "888683", 39),
        layer(taxi, "ceb379", 28),
        layer(taxi, "58595c", 26),
    ])


def plan(stops, taxi, leads, bounds):
    stands = place(stops, taxi, bounds)
    lights = []
    for path in taxi:
        gap = 18
        for a, b in zip(path, path[1:]):
            while gap < abs(b - a):
                lights.append(point(a + (b - a) * gap / abs(b - a)))
                gap += 46
            gap -= abs(b - a)
    signs = [[*point(p), round(math.atan2(back.real, back.imag), 5), ref]
             for ref, p, back in stops if ref.isalnum()]
    lines = [[point(p) for p in path] for path in taxi + leads]
    return {"stands": stands, "lights": lights, "signs": signs, "lines": lines}
