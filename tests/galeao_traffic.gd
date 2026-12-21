extends SceneTree
## Inspect the moving fleet and the surviving city road network in one coordinate system.
const City := preload("res://scenery/rio/terrain/city.gd")
const Sites := preload("res://scenery/rio/airports/sites.gd")
var failures := {}

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	root.add_child(city)
	var site: Dictionary = city.fields[0]
	if not site.has("life_type"):
		push_error("No mapped traffic for Galeão")
		quit(1)
		return
	var life: Node3D = site.life_type.new()
	root.add_child(life)
	life.setup(site)
	var nearest := INF
	var player := INF
	var reserved := load("res://scenery/rio/airports/road_mask.res") as BitMap
	var origin: Vector2 = site.ramp
	var jets := life.find_children("Traffic*", "MeshInstance3D", false, false)
	var ground := 0
	var taxi := 0
	var moving := INF
	var chart := Image.new()
	chart.load_png_from_buffer(FileAccess.get_file_as_bytes(site.pavement_texture))
	# Five flights at 120 s intervals cover the entire 10-minute cycle.
	for k in 1200:
		life.advance(k * .1, true)
		for jet in jets:
			var p: Vector3 = jet.position
			if p.y > 4.2:
				continue
			ground += 1
			var q := Vector2(p.x, p.z)
			var local := q - origin
			var pixel: Vector2 = local - site.chart.position
			if not reserved.get_bitv(Vector2i(pixel / 2)):
				_fail("Aircraft outside the airside mask", local)
			if not is_equal_approx(city.height_at(q.x, q.y), 4.0) or city.contact(p):
				_fail("Terrain or building in flight path", local)
			player = minf(player, _distance(q, site.strips[0]))
			if _distance(q, site.strips[1]) > site.strips[1][2] * .5:
				taxi += 1
				if chart.get_pixelv(Vector2i(pixel)).a < .45:
					_fail("Unpainted taxi lane", local)
			for s in site.plan.stands:
				nearest = minf(nearest, local.distance_to(Vector2(s[0], s[1])))
			for other in jets:
				if jet != other:
					moving = minf(moving, p.distance_to(other.position))
	var road_samples := 0
	for key: Vector2i in city._survey:
		var offset := city._bounds.position + Vector2(key) * city._side
		if not Rect2(offset - origin, Vector2.ONE * city._side).grow(120).intersects(site.chart):
			continue
		var data: PackedVector2Array = city._survey[key][1]
		var i := 0
		while i < data.size():
			var end := i + 1 + int(data[i].x)
			for j in range(i + 2, end):
				var steps := maxi(1, ceili(data[j].distance_to(data[j-1])))
				for k in steps + 1:
					var p := offset + data[j - 1].lerp(data[j], float(k) / steps)
					if not site.chart.has_point(p - origin):
						continue
					road_samples += 1
					if city._airport.contact(Vector3(p.x, 6, p.y)):
						_fail("Road through structure", p - origin)
					for strip in site.strips:
						if _distance(p, strip) < strip[2] * .5:
							_fail("Road on runway", p - origin)
			i = end
	print("Ground samples: ", ground, ", taxi: ", taxi, ", road: ", road_samples)
	print("Nearest parked, moving, player runway (m): ", nearest, ", ", moving, ", ", player)
	print("Failures: ", failures)
	life.free()
	city.free()
	quit(int(not failures.is_empty() or taxi == 0 or ground <= taxi or road_samples == 0
			or jets.size() != 5 or minf(player, minf(nearest, moving)) < 50.0))

func _distance(q: Vector2, strip: Array) -> float:
	return q.distance_to(Geometry2D.get_closest_point_to_segment(q, strip[0], strip[1]))

func _fail(reason: String, local: Vector2) -> void:
	if not failures.has(reason):
		push_error("%s at %s" % [reason, local])
	failures[reason] = failures.get(reason, 0) + 1
