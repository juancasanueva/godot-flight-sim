extends RefCounted
## Physical runway ends, identifiers and widths from OurAirports (public domain).
## First strip is the player start. Last strip carries the scheduled circuit.

const Geo := preload("res://scenery/cape/geo.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const FINAL := 1750.0
const CHART := Rect2(-1280, -1792, 2304, 3584)
const PLAN := preload("res://scenery/cape/airports/fact.json")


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
	]


static func approach_zones() -> Array[Ground.Zone]:
	var zones: Array[Ground.Zone] = []
	for site in fields():
		for strip in site.strips:
			for end in 2:
				var p: Vector2 = strip[end]
				var outward: Vector2 = strip[1 - end].direction_to(p)
				zones.append(Ground.Zone.new(p + outward * FINAL * 0.5, outward, Vector2(FINAL, 150)))
	return zones


# Bake only. Clamp high ground below the shallowest traffic glide path (6%).
# Widen the shoulders around the whole field to avoid cliffs at taxiway edges.
static func grade_approaches(image: Image) -> void:
	for zone in Ground.new(fields()).zones:
		_lower(image, zone, false)
	for zone in approach_zones():
		_lower(image, zone, true)


static func _lower(image: Image, zone: Ground.Zone, approach: bool) -> void:
	var spacing := Geo.WIDTH / 256.0
	var bounds := zone.bounds.grow(900)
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
