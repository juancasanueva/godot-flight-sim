extends SceneTree
## Inspect the GLB directly so a stale import cannot mask a bad export.

const CENTER := Vector2(8092.9888, 22621.58)


func _initialize() -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file("res://scenery/airport/terminal.glb", state) != OK:
		quit(1)
		return
	var root := doc.generate_scene(state)
	var failed := false
	for label in ["International", "Domestic", "Garage", "AirTrain", "Tower", "Piers", "Hangars"]:
		var part := root.get_node_or_null(label) as MeshInstance3D
		if not part or not check(part):
			push_error("Invalid SFO geometry: " + label)
			failed = true
	root.free()
	quit(int(failed))


func check(part: MeshInstance3D) -> bool:
	var peaks := {}
	var lit := false
	var mesh := part.mesh
	for i in mesh.get_surface_count():
		var mat := mesh.surface_get_material(i) as StandardMaterial3D
		lit = lit or mat.emission_enabled
		var vertices: PackedVector3Array = mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
		var top := -INF
		for point in vertices:
			var v := part.transform * point
			top = maxf(top, v.y)
			var p := Vector2(v.x, v.z) - CENTER
			if v.y < 10 and (p.length() >= 170 and p.length() <= 201 or p.x < -170 and absf(p.y) < 16):
				push_error("%s obstructs the terminal road at %s" % [part.name, v])
				return false
		peaks[mat.resource_name] = top
	print(part.name, " ", peaks.values().max(), " m; lit: ", lit)
	match part.name:
		"International", "Domestic":
			return lit and peaks.get("SFO Skylight", 0) > peaks.get("SFO Roof", INF) + .1
		"Tower":
			return lit and peaks.get("SFO Beacon", 0) > 65
		"Piers":
			return lit and peaks.has("Tinted curtain wall")
	return lit
