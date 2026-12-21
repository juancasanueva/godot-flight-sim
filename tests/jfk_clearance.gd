extends SceneTree
## Inspect the JFK district after grading, before handing it to streaming workers.

const City := preload("res://scenery/nyc/terrain/new_york.gd")
const Geo := preload("res://scenery/nyc/geo.gd")
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Block := preload("res://scenery/nyc/terrain/block.gd")

var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	var origin: Vector2 = city.fields[0].ramp
	var cells: Dictionary = load("res://scenery/nyc/terrain/blocks.res").get_meta("cells")
	var key := Vector2i(21, 15)
	var original := hash(cells[key])
	root.add_child(city)
	var tower := origin + Vector2(186, -169)
	check(city.contact(Vector3(tower.x, 40, tower.y)), "JFK control tower contact")
	check(not city.contact(Vector3(tower.x, 160, tower.y)), "Clear above JFK control tower")
	for local: Vector2 in [Vector2(-827, -997), Vector2(-683, -804), Vector2(668, -549)]:
		var p := origin + local
		check(is_equal_approx(city.height_at(p.x, p.y), 4.0), "JFK terminal grade %s" % local)
		var cell := Vector2i((p - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
		var start := Block.new(cell, Geo).origin
		check(not Block.contact(city._survey[cell], p - start, 6, start, city._heights),
			"No duplicate survey buildings at %s" % local)
	var ungraded := 0
	for path in city.fields[0].plan.lines:
		for point in path:
			var p := origin + Vector2(point[0], point[1])
			if not is_equal_approx(city.height_at(p.x, p.y), 4.0):
				ungraded += 1
	check(ungraded == 0, "Ungraded JFK taxi and stand vertices: %d" % ungraded)
	check(hash(cells[key]) == original, "Do not change the cached JFK survey")
	# The north approach to the terminal loop must still carry survey traffic.
	var offset := Block.new(key, Geo).origin - origin
	var streets: PackedVector2Array = city._survey[key][1]
	var found := false
	for i in range(1, streets.size()):
		if (offset + streets[i - 1]).distance_to(Vector2(-159.73, -910.59)) < .1 and \
				(offset + streets[i]).distance_to(Vector2(-157.01, -1076.34)) < .1:
			found = true
	check(found, "Preserve Van Wyck access road")
	city.free()
	quit(int(failed))
