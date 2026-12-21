extends SceneTree
## Exercise the same offline survey used by resident blocks and aircraft contact.

const City := preload("res://scenery/paris/terrain/city.gd")
const Geo := preload("res://scenery/paris/geo.gd")
const Sites := preload("res://scenery/paris/airports/sites.gd")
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
	root.add_child(city)
	var terminal := Geo.world(2.56762, 49.0041, 15) + Vector3(-1830.62, 0, -1154.85)
	check(city.contact(terminal), "CDG terminal contact")
	check(not city.contact(terminal + Vector3.UP * 100), "Clear above CDG")
	var north := Geo.project(2.54190, 49.01451)
	var west := Geo.project(2.498075, 49.01439)
	var east := Geo.project(2.581131, 49.01303)
	var cargo := Geo.project(2.54273, 49.00242)
	var third := Geo.project(2.558506, 49.01428)
	for p: Vector2 in [north, west, east, cargo, third]:
		for offset: Vector2 in [Vector2.ZERO, Vector2.UP, Vector2.DOWN, Vector2.RIGHT, Vector2.LEFT]:
			var q := p + offset * 25
			check(is_equal_approx(city.height_at(q.x, q.y), 4.0), "Flat CDG pavement at %s" % q)
		check(not _survey_contact(city, p), "No previous airport footprint at %s" % p)
	check(_survey_contact(city, Geo.project(2.559526, 49.01051)), "Retain landside buildings")
	for name in ["Skyline_23_5", "Skyline_26_6"]:
		var skyline := city.get_node_or_null(name) as MeshInstance3D
		check(not skyline or not skyline.mesh, "No duplicate control tower: " + name)
	var cell := Vector2i(23, 5)
	var original: Array = load("res://scenery/paris/terrain/blocks.res").get_meta("cells")[cell]
	var cleared: Array = city._survey[cell]
	check(cleared[1].size() < original[1].size(), "Keep apron free from survey roads")
	var hangar := Geo.project(2.600262, 49.01899)
	var block := Block.new(Vector2i(26, 5), Geo)
	block.build_tile(city._survey[block.cell], city._heights)
	for stand in block.stands if block.stands else []:
		for i in range(0, stand.size(), 16):
			var tree := block.origin + Vector2(stand[i + 3], stand[i + 11])
			check(tree.distance_to(hangar) > 40, "Keep trees off the eastern hangars")
	check(cleared[4].is_empty() and not original[4].is_empty(), "Do not mutate cached towers")
	city.free()
	quit(int(failed))


# Test survey collisions independently from the new terminal models.
func _survey_contact(city: City, p: Vector2) -> bool:
	var cell := Vector2i((p - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
	var origin := Block.new(cell, Geo).origin
	return Block.contact(city._survey[cell], p - origin, 6, origin, city._heights)
