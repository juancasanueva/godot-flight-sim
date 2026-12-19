extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func ground(x: float, z: float) -> float:
	return 100.0 + x * 0.001 + z * 0.002


func _initialize() -> void:
	if not ResourceLoader.exists("res://scenery/region/blocks.res"):
		push_error("Missing regional footprints")
		quit(1)
		return
	var blocks = load("res://scenery/region/blocks.gd").new()
	var cells: Dictionary = load("res://scenery/region/blocks.res").get_meta("cells")
	check(cells.size() >= 700, "Coverage beyond the city")
	for cell in [Vector2i(18, 24), Vector2i(16, 19), Vector2i(20, 43)]:
		check(blocks.build(cell, ground) == null, "Keep DataSF, Alcatraz and SFO clear")
	var root_node := Node3D.new()
	for cell in [Vector2i(30, 22), Vector2i(36, 24), Vector2i(18, 39), Vector2i(18, 45),
			Vector2i(30, 14), Vector2i(31, 26), Vector2i(11, 15), Vector2i(25, 50)]:
		var records: PackedVector2Array = cells[cell]
		var count := 0
		var highest := 0.0
		var i := 0
		while i < records.size():
			highest = maxf(highest, records[i].y)
			i += int(records[i].x) + 1
			count += 1
		check(count > 80, "Missing neighbourhood in %s" % cell)
		if cell == Vector2i(30, 22):
			check(highest > 60, "Oakland downtown skyline")
		if cell == Vector2i(36, 24):
			check(count > 1800, "Dense East Bay blocks")
		var data: Array = blocks.build(cell, ground)
		var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var styles: PackedVector2Array = data[Mesh.ARRAY_TEX_UV2]
		check(points.size() == 5 * (records.size() - count), "Render all walls and caps")
		check(styles.size() == points.size() and data[Mesh.ARRAY_TEX_UV].size() == points.size(),
				"Texture attributes per vertex")
		var high := -INF
		for j in int(records[0].x):
			var p := records[j+1]
			high = maxf(high, ground(p.x, p.y))
		check(points[0].is_equal_approx(Vector3(records[1].x, high + records[0].y, records[1].y)),
				"Level roof at world elevation")
		check(styles[0].x != 0 and styles[0].y == records[0].y, "Window finish and height")
		blocks.mount(root_node, data)
		print(cell, ": ", count, " buildings, ", points.size(), " vertices, max ", highest, " m")
	var material: ShaderMaterial = root_node.get_child(0).material_override
	check(material.shader == preload("res://scenery/world/architecture.gdshader"), "Facade shader")
	blocks.light(1, 21)
	check(root_node.get_child(-1).material_override == material and
			material.get_shader_parameter("night") == 1 and material.get_shader_parameter("hour") == 21,
			"All districts light up after dark")
	blocks.light(0, 10)
	check(material.get_shader_parameter("night") == 0, "Daylight reset")
	root_node.free()
	quit(1 if failed else 0)
