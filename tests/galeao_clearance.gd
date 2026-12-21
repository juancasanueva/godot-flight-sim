extends SceneTree
## Exercise the same contact and elevation data used by the Rio flight.

const City := preload("res://scenery/rio/terrain/city.gd")
const Sites := preload("res://scenery/rio/airports/sites.gd")
const Block := preload("res://scenery/nyc/terrain/block.gd")
const BOXES := preload("res://models/rio/galeao_bounds.json")
const PLAN := preload("res://scenery/rio/airports/galeao.json")

var failures := {}


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String, point: Vector2) -> void:
	if not ok:
		if not failures.has(message):
			push_error("%s at %s" % [message, point])
		failures[message] = failures.get(message, 0) + 1


func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	var origin: Vector2 = city.fields[0].ramp
	root.add_child(city)
	var chart := Image.new()
	chart.load_png_from_buffer(FileAccess.get_file_as_bytes(city.fields[0].pavement_texture))
	# Both carriageways of Avenida Vinte de Janeiro cross the chart.
	for lane in [Vector2(686, -174), Vector2(1148, 117)]:
		var pixel: Vector2 = lane - Sites.CHART.position
		check(chart.get_pixelv(Vector2i(pixel)).a > .45, "Missing approach pavement", lane)
		check(not City.MASK.get_bitv(Vector2i(pixel / 2)), "Approach reserved for aircraft", lane)
	for box in BOXES.data:
		var local := Vector2(box[0], box[1])
		var p := origin + local
		check(city.contact(Vector3(p.x, 4 + box[4] * .75, p.y)), "Missing structure", local)
		check(not city.contact(Vector3(p.x, 150, p.y)), "Obstacle above terminal", local)
		var key := Vector2i(((p - city._bounds.position) / city._side).floor())
		var start := city._bounds.position + Vector2(key) * city._side
		check(not Block.contact(city._survey[key], p - start, 6, start, city._heights),
			"Duplicate survey building", local)
	for path in PLAN.data.lines:
		for point in path:
			var p := origin + Vector2(point[0], point[1])
			check(is_equal_approx(city.height_at(p.x, p.y), 4.0), "Uneven taxiway", p - origin)
	for stand in PLAN.data.stands:
		var p := origin + Vector2(stand[0], stand[1])
		check(not city.contact(Vector3(p.x, 7, p.y)), "Obstructed stand", p - origin)
		if stand[3] > 0:
			var anchor := p + Vector2(-5.2, -13.55 - stand[3]).rotated(-stand[2])
			check(city.contact(Vector3(anchor.x, 8, anchor.y)), "Detached bridge", anchor - origin)
	print("Galeão clearance failures: ", failures)
	city.free()
	quit(int(not failures.is_empty()))
