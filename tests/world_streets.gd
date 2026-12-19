extends SceneTree
## Exercise the same tile-local path and clock interfaces as the vector stream.

const Streets := preload("res://scenery/world/streets.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func road(streets: Streets, start: Vector2, step: Vector2, count: int, radius: float) -> void:
	streets.begin_path()
	for i in count:
		var p := start + step * i
		var q := p + step
		streets.record(p, q, radius, 10.0 + p.x / 100, 10.0 + q.x / 100)


func check_junction() -> void:
	var streets := Streets.new()
	road(streets, Vector2(0, 40), Vector2(20, 0), 4, 5)
	road(streets, Vector2(40, 40), Vector2(0, 20), 2, 3)
	var tile := Node3D.new()
	streets.mount(tile)
	var lights: MultiMeshInstance3D = tile.get_node("Streetlights")
	check(lights.multimesh.instance_count == 4, "Three street lamps plus a glow at the T-junction")
	tile.free()


func check_dense_tile() -> void:
	var streets := Streets.new()
	for i in 64:
		road(streets, Vector2(0, i * 30), Vector2(20, 0), 20, 6.5)
	var tile := Node3D.new()
	streets.mount(tile)
	var traffic: MultiMeshInstance3D = tile.get_node("Traffic")
	var lamps: MultiMeshInstance3D = tile.get_node("Streetlights")
	check(tile.get_child_count() == 2, "One batch per effect, not per road")
	check(traffic.multimesh.instance_count == Streets.MAX_CARS, "Bounded highway traffic")
	check(lamps.multimesh.instance_count == Streets.MAX_LAMPS, "Bounded highway lighting")
	tile.free()


func check_traffic() -> void:
	var streets := Streets.new()
	road(streets, Vector2(0, 80), Vector2(20, 0), 20, 5)
	var tile := Node3D.new()
	streets.mount(tile)
	var traffic: MultiMeshInstance3D = tile.get_node("Traffic")
	var lights: MultiMeshInstance3D = tile.get_node("Streetlights")
	var paint: ShaderMaterial = traffic.material_override
	check(paint.shader == preload("res://scenery/terrain/motorway.gdshader"), "Moving lights shader")
	check(traffic.multimesh.instance_count >= 2, "Traffic in both directions")
	check(lights.multimesh.instance_count == 11, "Regular lamp spacing across segment boundaries")
	var routes: ImageTexture = paint.get_shader_parameter("routes")
	check(routes.get_width() == 17 and routes.get_height() > 0, "Route atlas")
	# Dummy rendering drops instance data and texture contents.
	if DisplayServer.get_name() != "headless":
		var image := routes.get_image()
		for x in image.get_width():
			var p := image.get_pixel(x, 0)
			check(absf(p.g - 10.0 - p.r / 100) < 0.1 and is_equal_approx(p.b, 80), "Draped lane")
		var speeds := Vector2.ZERO
		for i in traffic.multimesh.instance_count:
			var lane := traffic.multimesh.get_instance_custom_data(i)
			speeds.x = minf(speeds.x, lane.b)
			speeds.y = maxf(speeds.y, lane.b)
			check(lane.a * lane.b > 0.0, "Opposite lanes must be separated")
		check(speeds.x < 0 and speeds.y > 0, "Opposing traffic")
	streets.sync(12.0, 0.0)
	check(not lights.visible and traffic.visible, "Daytime traffic without street lighting")
	streets.sync(13.0, 0.75)
	check(lights.visible and lights.material_override.get_shader_parameter("night") == 0.75,
			"Street lamps at dusk")
	check(paint.get_shader_parameter("night") == 0.75 and paint.get_shader_parameter("elapsed") == 13.0,
			"Traffic clock and head/tail lights at dusk")
	tile.free()


func _initialize() -> void:
	var tile := Node3D.new()
	var streets := Streets.new()
	road(streets, Vector2.ZERO, Vector2(20, 0), 12, 1.5)
	streets.mount(tile)
	check(tile.get_child_count() == 0, "No lamps or cars on tracks")
	tile.free()
	check_junction()
	check_dense_tile()
	check_traffic()
	quit(1 if failed else 0)
