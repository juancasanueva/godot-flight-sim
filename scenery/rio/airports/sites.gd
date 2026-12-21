extends RefCounted
## Physical runway ends and widths: OurAirports (public domain),
## https://davidmegginson.github.io/ourairports-data/runways.csv
## Surveyed apron at Galeão, approximate elsewhere. First strip: player. Last strip: traffic.

const Geo := preload("res://scenery/rio/geo.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const FINAL := 1750.0
const CHART := Rect2(-1664, -3072, 5376, 5120)
const PLAN := preload("res://scenery/rio/airports/galeao.json")


static func fields() -> Array:
	# Taxi offsets set the circuit duration. Leave room between the next
	# arrival and the departing jet on Santos Dumont's short parallel strip.
	return [
		{"code": "SBGL", "title": "Galeão",
		"gates": PLAN.data.stands.size(), "plan": PLAN.data,
		"chart": CHART, "chart_origin": Geo.project(-43.2496, -22.8166),
		"terminal_model": "res://models/rio/galeao.glb",
		"pavement_texture": "res://scenery/rio/airports/galeao.png",
		"pavement_type": preload("res://scenery/airport/mapped_pavement.gd"),
		"life_type": preload("res://scenery/airport/mapped_life.gd"),
		"ramp": Geo.project(-43.2496, -22.8166), "size": Vector2(1240, 410),
		"strips": [
			[Geo.project(-43.263699, -22.812401), Geo.project(-43.238499, -22.829100), 47, "15", "33", 182],
			[Geo.project(-43.255199, -22.801800), Geo.project(-43.217701, -22.792200), 45, "10", "28", -142],
		]},
		{"code": "SBRJ", "title": "Santos Dumont", "gates": 8,
		"ramp": Geo.project(-43.1665, -22.9100), "size": Vector2(640, 240),
		"strips": [
			[Geo.project(-43.163333, -22.904722), Geo.project(-43.162500, -22.916389), 42, "20L", "02R", -130],
			[Geo.project(-43.163889, -22.904722), Geo.project(-43.163333, -22.915833), 30, "20R", "02L", -130],
		]},
		{"code": "SBJR", "title": "Jacarepaguá",
		"ramp": Geo.project(-43.3700, -22.9870), "size": Vector2(530, 156),
		"strips": [
			[Geo.project(-43.37250137, -22.99083328), Geo.project(-43.37194443, -22.98277855), 30, "03", "21", -83],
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
