extends SceneTree
## No Bay scene, streaming client or terrain textures required.

const Roads := preload("res://scenery/region/roads.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func slope(x: float, z: float) -> float:
	return 120.0 + x * 0.003 + z * 0.002


func paved(data: Roads.Batch, at: Vector2) -> bool:
	for i in range(0, data.indices.size(), 3):
		var triangle := PackedVector2Array()
		for j in 3:
			var p := data.points[data.indices[i+j]]
			triangle.append(Vector2(p.x, p.z))
		if Geometry2D.is_point_in_polygon(at, triangle):
			return true
	return false


func check_joins() -> void:
	# Two strips turn south through the origin. A third arm branches off
	# at the far end of the bend, after a straight section boundary.
	var roads := Roads.new()
	roads._cells = {Vector2i.ZERO: PackedVector2Array([
		Vector2(3, 5), Vector2(-20, 0), Vector2(-10, 0), Vector2.ZERO,
		Vector2(3, 5), Vector2.ZERO, Vector2(0, 10), Vector2(0, 20),
		Vector2(3, 5), Vector2(0, 20), Vector2(0, 30), Vector2(0, 40),
		Vector2(3, 5), Vector2(0, 40), Vector2(0, 50), Vector2(0, 60),
		Vector2(3, 4), Vector2(0, 40), Vector2(10, 40), Vector2(20, 40),
	])}
	var data: Roads.Batch = roads.build(Vector2i.ZERO, slope)
	check(paved(data, Vector2(3, -3)), "Open wedge at the outer corner")
	check(not paved(data, Vector2(4, -4)), "Corner extends past its half-width")
	check(paved(data, Vector2(-23, 1)), "Uncapped road end")
	for i in data.points.size():
		var p := data.points[i]
		check(absf(p.y - slope(p.x, p.z)) < 0.5, "Draped road joins")
		if absf(p.z - 20) < 0.01:
			check(data.widths[i].y > 1, "Paint must continue over a straight seam")
		if Vector2(p.x, p.z).distance_to(Vector2(0, 40)) <= 5.01:
			check(data.widths[i].y <= 0, "Paint must stop at the T-junction")


func _initialize() -> void:
	check_joins()
	var roads := Roads.new()
	check(roads.build(Vector2i(0, 55), slope) == null, "Open Pacific must be empty")
	check(roads.build(Vector2i(21, 43), slope) == null, "No roads on SFO runways")
	for cell in [Vector2i(30, 22), Vector2i(18, 42), Vector2i(6, 2),
			Vector2i(30, 14), Vector2i(25, 49)]:
		var parent := Node3D.new()
		var data = roads.build(cell, slope)
		if data != null:
			roads.mount(parent, data)
		if parent.get_child_count() < 2:
			check(false, "Missing roads or traffic in %s" % cell)
			parent.free()
			continue
		var pavement: MeshInstance3D = parent.get_node("Roads")
		var vertices: PackedVector3Array = pavement.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var fleet: MultiMeshInstance3D = parent.get_node("Traffic")
		var count := fleet.multimesh.instance_count
		print(cell, ": ", vertices.size(), " vertices, ", count, " moving cars")
		check(vertices.size() > 350 and count >= 325, "Urban density in %s" % cell)
		for p in vertices:
			check(not Rect2(6850, 21750, 100, 250).has_point(Vector2(p.x, p.z)), "SFO apron edge")
			check(absf(p.y - slope(p.x, p.z)) < 0.5, "Pavement must follow the DEM")
		var paint: ShaderMaterial = fleet.material_override
		var road: ShaderMaterial = pavement.material_override
		check(paint.shader == preload("res://scenery/terrain/motorway.gdshader"), "Moving lamp shader")
		check(paint.get_shader_parameter("routes") is ImageTexture, "Traffic routes")
		# The headless rendering dummy drops MultiMesh custom data.
		for lane: Color in data.cars:
			check(absf(lane.b) > 0.01 and lane.r * 17 < data.rows.size(), "Moving lane")
		for sample: Color in data.rows:
			check(absf(sample.g - slope(sample.r, sample.b)) < 0.5, "Traffic must follow the DEM")
		if DisplayServer.get_name() != "headless":
			check(absf(fleet.multimesh.get_instance_custom_data(0).b) > 0.01, "Uploaded speed")
		roads.sync(23.0, 1.0, 0.6)
		check(paint.get_shader_parameter("elapsed") == 23.0, "Traffic clock")
		check(paint.get_shader_parameter("night") == 1.0, "Car lights")
		check(road.get_shader_parameter("night") == 1.0, "Street lights")
		check(is_equal_approx(road.get_shader_parameter("wetness"), 0.6), "Wet pavement")
		parent.free()
		check(roads.clock.get_connections().is_empty(), "Freed traffic still subscribed")
		roads.sync(24.0, 0.0, 0.0)
	quit(1 if failed else 0)
