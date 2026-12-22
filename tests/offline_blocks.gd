extends SceneTree
## Buildings of the towns around the Bay, one streaming cell at a time.

const City := preload("res://scenery/sf/city/city.gd")
const Styles := preload("res://scenery/nyc/city/styles.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	var city := City.new()
	var cells := City.survey()
	var root_node := Node3D.new()
	for cell in [Vector2i(30, 22), Vector2i(36, 24), Vector2i(18, 39), Vector2i(18, 45),
			Vector2i(30, 14), Vector2i(31, 26), Vector2i(11, 15), Vector2i(25, 50)]:
		var records: PackedVector3Array = cells[cell][0]
		var count := 0
		var highest := 0.0
		for sky in 2:
			var shapes: PackedVector3Array = cells[cell][sky]
			var i := 0
			while i < shapes.size():
				highest = maxf(highest, shapes[i].y)
				check(shapes[i + 1].x >= shapes[i + 1].y, "Highest ground first")
				i += int(shapes[i].x) + 2
				count += 1
		check(count > 80, "Missing neighbourhood in %s" % cell)
		if cell == Vector2i(30, 22):
			check(highest > 60, "Oakland downtown skyline")
		if cell == Vector2i(36, 24):
			check(count > 1500, "Dense East Bay blocks")
		var block = city.build(cell)
		var points: PackedVector3Array = block.arrays[Mesh.ARRAY_VERTEX]
		var styles: PackedVector2Array = block.arrays[Mesh.ARRAY_TEX_UV2]
		check(points.size() > 3 * (records.size() - 2 * count), "Render walls and caps")
		check(styles.size() == points.size() and block.arrays[Mesh.ARRAY_TEX_UV].size() == points.size(),
				"Texture attributes per vertex")
		check(block.skipped * 100 < count, "Skipped roofs: %d of %d" % [block.skipped, count])
		check(styles[0].x != 0 and is_equal_approx(styles[0].y, records[0].y - records[0].z), "Window finish and height")
		var top := -INF
		for p in points:
			top = maxf(top, p.y)
		check(top < 1000.0 and is_finite(top), "Roofs at world elevation")
		city.mount(root_node, block)
		print(cell, ": ", count, " buildings, ", points.size(), " vertices, max ", highest, " m")
	var walls: MeshInstance3D = root_node.get_child(0).get_node("Walls")
	check(walls.material_override == city.facades, "One facade material")
	city.light(1, 21)
	check(city.facades.get_shader_parameter("night") == 1 and city.facades.get_shader_parameter("hour") == 21,
			"All districts light up after dark")
	city.light(0, 10)
	check(city.fittings.get_shader_parameter("night") == 0, "Daylight reset")
	root_node.free()
	quit(1 if failed else 0)
