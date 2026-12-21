extends RefCounted
## Physical paved runway ends and widths: OurAirports (public domain),
## https://davidmegginson.github.io/ourairports-data/runways.csv
## First strip: player. Second: traffic. CDG also uses its southern outer strip.

const Geo := preload("res://scenery/paris/geo.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const CHART := Rect2(-5632, -2816, 9216, 4608)
const PLAN := preload("res://scenery/paris/airports/cdg.json")


static func fields() -> Array:
	return [
		{"code": "LFPG", "title": "Charles de Gaulle",
		"second_circuit": 2,
		"gates": PLAN.data.stands.size(), "plan": PLAN.data,
		"chart": CHART, "chart_origin": Geo.project(2.56762, 49.0041),
		"terminal_model": "res://models/paris/cdg.glb",
		"pavement_texture": "res://scenery/paris/airports/cdg.png",
		"pavement_type": preload("res://scenery/airport/mapped_pavement.gd"),
		"life_type": preload("res://scenery/airport/mapped_life.gd"),
		"ramp": Geo.project(2.574, 49.005), "size": Vector2(1140, 420),
		"strips": [
			[Geo.project(2.61017990, 48.99879837), Geo.project(2.55274010, 48.99570084), 45, "26R", "08L", -164],
			[Geo.project(2.56169009, 49.02669907), Geo.project(2.52488995, 49.02470016), 60, "27R", "09L", 142],
			[Geo.project(2.60243011, 48.99489975), Geo.project(2.56566000, 48.99290085), 60, "26L", "08R", 135],
			[Geo.project(2.57029009, 49.02370071), Geo.project(2.51306009, 49.02059937), 45, "27L", "09R", 165],
		]},
		{"code": "LFPO", "title": "Orly", "gates": 12,
		"ramp": Geo.project(2.3540, 48.727), "size": Vector2(920, 320),
		"strips": [
			[Geo.project(2.36068010, 48.73550034), Geo.project(2.31692004, 48.72000122), 45, "24", "06", 142],
			[Geo.project(2.40207005, 48.72740173), Geo.project(2.35858989, 48.71939850), 45, "25", "07", -140],
			[Geo.project(2.38697004, 48.73799896), Geo.project(2.37669992, 48.71749878), 60, "20", "02", -130],
		]},
		{"code": "LFPB", "title": "Le Bourget",
		"ramp": Geo.project(2.428, 48.959), "size": Vector2(640, 210),
		"strips": [
			[Geo.project(2.440606, 48.968264), Geo.project(2.42686, 48.9487), 45, "21", "03", -105],
			[Geo.project(2.44563007, 48.96509933), Geo.project(2.42039990, 48.96369934), 45, "27", "09", 102],
			[Geo.project(2.45825, 48.973999), Geo.project(2.42029, 48.963799), 45, "25", "07", -115],
		]},
	]


# Paris terrain is higher than the game's common 4 m airfield datum. Keep the
# 1,750 m final clear of buildings and the hills beyond the graded pavement.
const FINAL := 1750.0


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


# Extend the baked runway shoulders over new pavement. Mask stale imagery
# and street glow only on the graded surface, not on the hillside beyond.
static func grade_airside(image: Image, zones: Array[Ground.Zone]) -> void:
	var spacing := Geo.WIDTH / 256.0
	var first := Geo.BOUNDS.position + Vector2.ONE * (spacing * 0.5)
	for zone in zones:
		_lower(image, zone, false)
		var bounds := zone.bounds.grow(Ground.BLEND + 2.0 * spacing)
		var start := Vector2i(((bounds.position - first) / spacing).floor()).max(Vector2i.ZERO)
		var end := Vector2i(((bounds.end - first) / spacing).ceil()).min(image.get_size())
		for y in range(start.y, end.y):
			for x in range(start.x, end.x):
				var weight := Ground.influence(zone, first + Vector2(x, y) * spacing, spacing)
				if weight > 0.0:
					var c := image.get_pixel(x, y)
					var code := roundi(lerpf(c.r8 * 256 + c.g8, (Ground.GRADE + 16) * 16, weight))
					image.set_pixel(x, y, Color8(code >> 8, code & 255, maxi(c.b8, roundi(255 * weight)), c.a8))
