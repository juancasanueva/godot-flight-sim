extends RefCounted
## Physical runway ends, identifiers and widths from OurAirports (public domain).
## Wingfield and Youngsfield are closed: see README.md for what is known of them.
## First strip is the player start. Last strip carries the scheduled circuit.
## Append new fields: the numbers of the starts follow the order.

const Geo := preload("res://scenery/cape/geo.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const FINAL := 1750.0
const CHART := Rect2(-1280, -1792, 2304, 3584)
const PLAN := preload("res://scenery/cape/airports/fact.json")
## The survey was compiled around the first fields only. The city makes room for the others as it loads.
## Keep it so: the bake drops whole roads that touch a zone, and the M5 and the N7 pass close by.
const SURVEYED := 2


static func fields() -> Array:
	return [
		{"code": "FACT", "title": "Cape Town International", "coastal_lift": 230,
		"gates": PLAN.data.stands.size(), "plan": PLAN.data,
		"chart": CHART, "chart_origin": Geo.project(18.604, -33.974),
		"terminal_model": "res://scenery/cape/airports/fact.glb",
		"pavement_texture": "res://scenery/cape/airports/fact.png",
		"pavement_type": preload("res://scenery/airport/mapped_pavement.gd"),
		"life_type": preload("res://scenery/airport/mapped_life.gd"),
		"ramp": Geo.project(18.6011, -33.9730), "size": Vector2(2960, 1210),
		"strips": [
			[Geo.project(18.608900, -33.987701), Geo.project(18.600000, -33.959801), 61, "01", "19", -265],
			[Geo.project(18.597500, -33.961399), Geo.project(18.610399, -33.972301), 46, "16", "34", 128],
		]},
		{"code": "FAYP", "title": "Ysterplaat",
		"ramp": Geo.project(18.4943, -33.9045), "size": Vector2(560, 210),
		"strips": [
			[Geo.project(18.498833, -33.908528), Geo.project(18.497500, -33.894167), 23, "02", "20", 115],
		]},
		# Two of the four runways of 1945. The traffic lands on 23 to stay clear of Ysterplaat's.
		{"code": "FAWF", "title": "Wingfield", "naval": true, "rows": [-25.0, 35.0],
		"ramp": Geo.project(18.527615, -33.906589), "size": Vector2(480, 250),
		"strips": [
			[Geo.project(18.530645, -33.911600), Geo.project(18.530523, -33.899932), 27, "02", "20", 90],
			[Geo.project(18.533150, -33.904768), Geo.project(18.529256, -33.912768), 27, "23", "05", -90],
		]},
		# Nothing is documented of its runway. This one follows the open ground beside the M5.
		{"code": "FAYF", "title": "Youngsfield",
		"ramp": Geo.project(18.487461, -34.008497), "size": Vector2(420, 170),
		"strips": [
			[Geo.project(18.490254, -34.012068), Geo.project(18.488742, -34.003164), 23, "02", "20", 46],
		]},
	]


static func approach_zones(sites := fields().slice(0, SURVEYED)) -> Array[Ground.Zone]:
	var zones: Array[Ground.Zone] = []
	for site in sites:
		for strip in site.strips:
			for end in 2:
				var p: Vector2 = strip[end]
				var outward: Vector2 = strip[1 - end].direction_to(p)
				zones.append(Ground.Zone.new(p + outward * FINAL * 0.5, outward, Vector2(FINAL, 150)))
	return zones


# Clamp high ground below the shallowest traffic glide path (6%).
# Widen the shoulders around the whole field to avoid cliffs at taxiway edges.
# The bake does this for the surveyed fields, the city for the others.
static func grade_approaches(image: Image, sites := fields().slice(0, SURVEYED), reach := 900.0) -> void:
	for zone in Ground.new(sites).zones:
		_lower(image, zone, false, reach)
	for zone in approach_zones(sites):
		_lower(image, zone, true, reach)


static func _lower(image: Image, zone: Ground.Zone, approach: bool, reach: float) -> void:
	var spacing := Geo.WIDTH / 256.0
	var bounds := zone.bounds.grow(reach)
	var start := Vector2i(((bounds.position - Geo.BOUNDS.position) / spacing).floor()).max(Vector2i.ZERO)
	var end := Vector2i(((bounds.end - Geo.BOUNDS.position) / spacing).ceil()).min(image.get_size())
	for y in range(start.y, end.y):
		for x in range(start.x, end.x):
			var p := Geo.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * spacing
			var height := Ground.GRADE + 0.15 * maxf(0, zone.distance_to(p) - 40.0)
			if approach:
				var along: float = (zone.local * p).x + FINAL * 0.5
				height += 0.052 * maxf(0, along - 90.0)
			var c := image.get_pixel(x, y)
			var encoded := roundi((height + 16) * 16)
			if encoded < c.r8 * 256 + c.g8:
				image.set_pixel(x, y, Color8(encoded >> 8, encoded & 255, c.b8, c.a8))
