extends SceneTree
## JFK terminal contact, pavement alignment and taxi circuit.
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Terrain := preload("res://scenery/nyc/terrain/new_york.gd")
const Field := preload("res://scenery/airport/field.gd")
var failures := {}

func _initialize() -> void:
	_run.call_deferred()

func check(ok: bool, label: String, p: Vector2) -> void:
	if not ok:
		if not failures.has(label):
			push_error("%s at %s" % [label, p])
		failures[label] = failures.get(label, 0) + 1

func _run() -> void:
	var city := Terrain.new()
	city.fields = Sites.fields()
	root.add_child(city)
	var site: Dictionary = city.fields[0]
	var origin: Vector2 = site.ramp
	check(_connected(city, origin), "Access to both sides of terminal loop", origin)
	var field := Field.new()
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	camera.position = Field.world(origin, 180)
	field.use_airports(city.fields)
	root.add_child(field)
	field.setup(null)
	field.set_night(true)
	field.set_hour(20)
	var surface := field.get_node("KJFK")
	var life := surface.get_node("Details")
	var sheet := Image.new()
	sheet.load_png_from_buffer(FileAccess.get_file_as_bytes(site.pavement_texture))
	var paved := func(p: Vector2) -> bool:
		return site.chart.has_point(p) and sheet.get_pixelv(Vector2i(p - site.chart.position)).a > .45
	check(surface.lights.visible and surface.get_node("Airside").mesh.material.get_shader_parameter("night") == 1, "Night", origin)
	for lamp in site.plan.lights:
		var p := Vector2(lamp[0], lamp[1])
		check(paved.call(p), "Unpaved taxi light", p)
	for box in Terrain.BOXES.data:
		var p := origin + Vector2(box[0], box[1])
		check(city.contact(Field.world(p, box[4] + 3.5)), "Missing structure", p - origin)
		check(not city.contact(Field.world(p, 125)), "High contact", p - origin)
	var parked := PackedVector2Array()
	for stand in site.plan.stands:
		var p := Vector2(stand[0], stand[1])
		check(not city.contact(Field.world(origin+p, 6)), "Blocked stand", p)
		for q in parked:
			check(p.distance_to(q) >= 49.99, "Overlapping stands", p)
		parked.append(p)
		if stand[3] > 0:
			var gate := p + Vector2(-5.2, -13.55 - stand[3]).rotated(-stand[2])
			check(city.contact(Field.world(origin + gate, 8)), "Unattached jet bridge", gate)
	for strip in site.strips:
		var a: Vector2 = strip[0]
		var b: Vector2 = strip[1]
		for step in 401:
			for side: int in [-29, 0, 29]:
				var p := a.lerp(b, step / 400.0) + a.direction_to(b).orthogonal() * side
				check(field.active_strip_index(Field.world(p, 6)) >= 0, "Missing strip", p - origin)
				check(not city.contact(Field.world(p, 6)), "Blocked strip", p - origin)
				check(is_equal_approx(city.height_at(p.x, p.y), 4), "Ungraded strip", p - origin)
	var flights := life.find_children("Traffic*", "Node3D", false, false)
	var closest := INF
	var minimum := INF
	for tick in 2400:
		life.advance(tick * .25, true)
		for i in flights.size():
			var p: Vector3 = flights[i].global_position
			for j in i:
				closest = minf(closest, p.distance_to(flights[j].global_position))
		var jet: Vector3 = flights[0].global_position
		var point := Vector2(jet.x, jet.z) - origin
		if jet.y < 5:
			check(not city.contact(jet + Vector3.UP * 2), "Traffic blocked", point)
			check(field.active_strip_index(jet) >= 0 or paved.call(point), "Taxi off pavement", point)
			for q in parked:
				minimum = minf(minimum, q.distance_to(point))
	check(closest > 50 and minimum > 37, "Traffic separation", origin)
	print("Traffic minima: ", closest, " m airborne/ground, ", minimum, " m to parked jets. Failures: ", failures)
	field.free()
	city.free()
	quit(int(not failures.is_empty()))


# Follow the survey's main lanes from the Van Wyck approach in both directions.
func _connected(city: Terrain, origin: Vector2) -> bool:
	var links := {}
	for key in city._survey:
		var offset := city._bounds.position + Vector2(key) * city._side - origin
		if offset.length() > 4000:
			continue
		var streets: PackedVector2Array = city._survey[key][1]
		var i := 0
		while i < streets.size():
			var end := i + int(streets[i].x) + 1
			if absf(streets[i].y) >= 5:
				for j in range(i + 2, end):
					var a := Vector2i((offset + streets[j - 1]).round())
					var b := Vector2i((offset + streets[j]).round())
					links.get_or_add(a, []).append(b)
					links.get_or_add(b, []).append(a)
			i = end
	var visit := [Vector2i(-157, -1076)]
	var seen := {}
	while not visit.is_empty():
		var vertex: Vector2i = visit.pop_back()
		if not seen.has(vertex):
			seen[vertex] = true
			visit.append_array(links.get(vertex, []))
	return seen.has(Vector2i(-950, -421)) and seen.has(Vector2i(579, -440))
