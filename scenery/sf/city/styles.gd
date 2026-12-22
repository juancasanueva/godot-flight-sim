extends RefCounted
## What each building around the Bay is made of, from its size and its
## neighbourhood. Codes are packed as in New York: kind + 8 * colour, and the
## kinds shared with New York keep their numbers.

const Geo := preload("res://scenery/sf/geo.gd")
const NewYork := preload("res://scenery/nyc/city/styles.gd")

enum Kind { BLIND, HOUSE, VICTORIAN, STUCCO, MASONRY, GLASS, CONCRETE, LOFT }

## Metres from floor to floor, by kind.
const STOREY := [3.0, 2.9, 3.4, 3.0, 3.3, 3.9, 3.3, 4.2]

# Neighbourhoods as west, south, east, north.
const CITY := [-122.5200, 37.7080, -122.3560, 37.8130]
const DOWNTOWN := [-122.4075, 37.7845, -122.3880, 37.7990]
const SOMA := [-122.4170, 37.7660, -122.3860, 37.7880]
const HILLS := [-122.4245, 37.7850, -122.4040, 37.8075] # Nob, Russian and Telegraph Hill.
const VICTORIANS := [
	[-122.4560, 37.7660, -122.4210, 37.7950], # Haight, Fillmore and Pacific Heights
	[-122.4440, 37.7430, -122.4060, 37.7690], # Mission, Castro and Noe Valley
	[-122.4060, 37.7520, -122.3880, 37.7660], # Potrero Hill
	[-122.4240, 37.7950, -122.4060, 37.8060], # North Beach
]
const RICHMOND := [-122.5150, 37.7720, -122.4560, 37.7900]
const SHEDS := [
	[-122.4060, 37.7300, -122.3780, 37.7520], [-122.3950, 37.7480, -122.3780, 37.7700],
	[-122.3300, 37.7900, -122.2700, 37.8000], [-122.3000, 37.8200, -122.2880, 37.8500],
]
const CENTERS := [ # Clusters of offices elsewhere: longitude, latitude and reach.
	[-122.2710, 37.8050, 950.0], [-122.2680, 37.8700, 700.0], [-122.2900, 37.8390, 900.0],
	[-122.3900, 37.7700, 700.0],
]

# Linear colours.
const PALETTE := {
	Kind.HOUSE: [Color(0.56, 0.54, 0.49), Color(0.47, 0.42, 0.34), Color(0.36, 0.38, 0.39), Color(0.50, 0.42, 0.30),
		Color(0.21, 0.155, 0.11), Color(0.33, 0.38, 0.34), Color(0.60, 0.59, 0.56), Color(0.31, 0.25, 0.19)],
	Kind.VICTORIAN: [Color(0.62, 0.57, 0.45), Color(0.30, 0.41, 0.51), Color(0.36, 0.44, 0.34), Color(0.62, 0.50, 0.27),
		Color(0.40, 0.42, 0.43), Color(0.52, 0.30, 0.24), Color(0.42, 0.36, 0.48), Color(0.64, 0.63, 0.60),
		Color(0.125, 0.165, 0.23), Color(0.15, 0.22, 0.175), Color(0.55, 0.45, 0.34), Color(0.56, 0.55, 0.51)],
	Kind.STUCCO: [Color(0.63, 0.60, 0.53), Color(0.62, 0.46, 0.34), Color(0.45, 0.55, 0.47), Color(0.62, 0.55, 0.40),
		Color(0.60, 0.44, 0.40), Color(0.41, 0.51, 0.57), Color(0.53, 0.46, 0.35), Color(0.49, 0.48, 0.46),
		Color(0.65, 0.64, 0.61), Color(0.58, 0.52, 0.31)],
	Kind.MASONRY: [Color(0.52, 0.47, 0.38), Color(0.46, 0.39, 0.29), Color(0.56, 0.53, 0.46), Color(0.30, 0.145, 0.095),
		Color(0.40, 0.34, 0.27), Color(0.50, 0.43, 0.32), Color(0.24, 0.115, 0.08), Color(0.58, 0.565, 0.52)],
	Kind.GLASS: [Color(0.050, 0.095, 0.125), Color(0.070, 0.115, 0.130), Color(0.035, 0.044, 0.052), Color(0.085, 0.130, 0.160),
		Color(0.050, 0.090, 0.085), Color(0.060, 0.046, 0.036), Color(0.110, 0.150, 0.170), Color(0.028, 0.034, 0.040)],
	Kind.CONCRETE: [Color(0.54, 0.52, 0.48), Color(0.46, 0.43, 0.37), Color(0.58, 0.57, 0.55), Color(0.36, 0.33, 0.29),
		Color(0.24, 0.17, 0.125), Color(0.50, 0.46, 0.39), Color(0.41, 0.41, 0.40), Color(0.61, 0.59, 0.54)],
	Kind.LOFT: [Color(0.52, 0.50, 0.45), Color(0.29, 0.135, 0.09), Color(0.44, 0.42, 0.38), Color(0.36, 0.20, 0.135),
		Color(0.40, 0.41, 0.41), Color(0.50, 0.44, 0.33), Color(0.56, 0.55, 0.52), Color(0.31, 0.35, 0.37)],
}


static func in_city(at: Vector2) -> bool:
	return _inside(at, CITY)


static func _inside(at: Vector2, box: Array) -> bool:
	return at.x > box[0] and at.x < box[2] and at.y > box[1] and at.y < box[3]


static func _any(at: Vector2, boxes: Array) -> bool:
	for box in boxes:
		if _inside(at, box):
			return true
	return false


## The survey only measured San Francisco. Elsewhere, judge from the outline.
static func estimate(world: Vector2, area: float, dice: int) -> float:
	var share := (dice >> 5 & 1023) / 1023.0
	if area < 55.0:
		return 3.0 + share
	var center: Vector2 = Geo.project(CENTERS[0][0], CENTERS[0][1])
	if area > 550.0 and area < 6000.0 and center.distance_to(world) < 720.0:
		return 12.0 + 22.0 * share + (34.0 if share > 0.86 else 0.0)
	if area > 10500.0:
		return 8.0 + 6.0 * share
	if area > 550.0:
		return 6.5 + 8.0 * share
	return 4.2 + (3.0 if share > 0.52 else 0.0) + 1.2 * fposmod(share * 7.0, 1.0)


static func kind_of(world: Vector2, height: float, area: float, dice: int) -> Kind:
	var share := (dice & 1023) / 1023.0
	var at := Geo.lon_lat(world)
	if not in_city(at):
		if height >= 24.0:
			return Kind.GLASS if share < 0.34 else (Kind.MASONRY if share < 0.62 else Kind.CONCRETE)
		if area > 1500.0 or _any(at, SHEDS):
			return Kind.LOFT if share < 0.66 else Kind.CONCRETE
		for center in CENTERS:
			if height > 9.0 and Geo.project(center[0], center[1]).distance_to(world) < center[2]:
				return Kind.MASONRY if share < 0.6 else Kind.CONCRETE
		if area > 420.0:
			return Kind.STUCCO if share < 0.5 else (Kind.CONCRETE if share < 0.8 else Kind.HOUSE)
		if at.y < 37.712 and at.x < -122.400: # Daly City's rows
			return Kind.STUCCO if share < 0.62 else Kind.HOUSE
		return Kind.HOUSE if share < 0.80 else Kind.STUCCO
	if height >= 60.0:
		return Kind.GLASS if share < 0.50 else (Kind.CONCRETE if share < 0.78 else Kind.MASONRY)
	if height >= 28.0:
		if _inside(at, DOWNTOWN):
			return Kind.MASONRY if share < 0.60 else (Kind.GLASS if share < 0.82 else Kind.CONCRETE)
		if _inside(at, SOMA):
			return Kind.GLASS if share < 0.52 else Kind.CONCRETE
		return Kind.CONCRETE if share < 0.62 else Kind.MASONRY
	if _inside(at, DOWNTOWN):
		return Kind.MASONRY if share < 0.74 else Kind.LOFT
	if _any(at, SHEDS) and area > 260.0:
		return Kind.LOFT
	if _inside(at, SOMA):
		if height > 15.0 and area > 500.0:
			return Kind.GLASS if share < 0.36 else (Kind.CONCRETE if share < 0.58 else Kind.LOFT)
		return Kind.LOFT if area > 330.0 or share < 0.35 else Kind.VICTORIAN
	if area > 2600.0:
		return Kind.CONCRETE if share < 0.55 else Kind.LOFT
	if _inside(at, HILLS):
		if height > 12.0 and area > 260.0:
			return Kind.MASONRY if share < 0.72 else Kind.STUCCO
		return Kind.VICTORIAN if share < 0.68 else Kind.STUCCO
	if _any(at, VICTORIANS):
		if height > 14.0 and area > 420.0:
			return Kind.MASONRY if share < 0.55 else Kind.CONCRETE
		return Kind.VICTORIAN if share < 0.80 else Kind.STUCCO
	if height > 14.0 and area > 420.0:
		return Kind.CONCRETE if share < 0.6 else Kind.MASONRY
	if _inside(at, RICHMOND):
		return Kind.VICTORIAN if share < 0.42 else Kind.STUCCO
	return Kind.STUCCO if share < 0.88 else Kind.VICTORIAN


static func encode(kind: Kind, dice: int, mapped: Variant) -> int:
	var tones: Array = PALETTE[kind]
	var paint: Color = tones[(dice >> 18) % tones.size()] * (0.86 + 0.28 * (dice >> 10 & 255) / 255.0)
	if mapped is Color:
		# Mapped colours are web colours: keep the hue, not the glare.
		var flat := mapped as Color
		paint = Color.from_hsv(flat.h, minf(flat.s, 0.42), clampf(flat.v, 0.25, 0.92)).srgb_to_linear()
		paint *= 0.24 if kind == Kind.GLASS else 0.68
	var code := 0
	for c in [paint.r, paint.g, paint.b]:
		code = code * 32 + clampi(roundi(sqrt(maxf(c, 0.0)) * 31.0), 0, 31)
	return kind + 8 * code
