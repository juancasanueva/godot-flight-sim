extends "res://scenery/harbor/models.gd"
## Scale range silhouettes. The same indexed triangles form the shot surfaces.
const SIGNAL := Color(1.0, .079, .008)
const YELLOW := Color(1.0, .56, .023)
const GREY := Color(.23, .29, .32)
const SAND := Color(.46, .36, .21)
const BLACK := Color(.009, .014, .021)
const BANSHEE := "res://models/range/banshee.glb"
const TANKS := "res://models/range/tanks.glb"
const T22 := "res://models/range/t-22.glb"


func _append_textured(model: ArrayMesh, part: MeshInstance3D, pose: Transform3D) -> bool:
	var paint := part.get_active_material(0) as StandardMaterial3D
	if not paint or not paint.albedo_texture:
		return false
	var skin := ShaderMaterial.new()
	skin.shader = preload("res://flight/gunnery/range_livery.gdshader")
	skin.set_shader_parameter("livery", paint.albedo_texture)
	var surface := SurfaceTool.new()
	surface.append_from(part.mesh, 0, pose)
	surface.set_material(skin)
	surface.commit(model)
	return true


func pontoon() -> void:
	box(0, .4, 0, 29, 3.2, 15, STEEL)
	box(0, 1.7, 0, 29.2, .5, 15.2, YELLOW)
	box(0, 2.1, 0, 29, .3, 15, GREY)
	for side in [-1, 1]:
		for z in [-6, 6]:
			box(13*side, 2.65, z, .8, 1, .8, BLACK)
			box(13*side, 3.2, z, 1, .4, 1, HEADLIGHT)


func board() -> ArrayMesh:
	pontoon()
	box(0, 26, 0, 46, 40, 1.4, BLACK)
	for side in [-1, 1]:
		box(11*side, 24, 0, 2, 44, 1.9, STEEL)
		box(22*side, 26, 0, 2, 40, 1.7, YELLOW)
		for y in range(7, 46, 4):
			box(22*side, y, 0, 2.02, 2, 1.76, BLACK)
		box(22*side, 46.6, 0, 1, 1.2, 1, TAIL)
		box(0, 26, side, 41, 39, .2, WHITE)
		# Vertex alpha tags the enamel faces for the procedural rings.
		box(0, 26, 1.15*side, 40, 38, .08, Color(1,1,1,.75))
	return finish()


func _mounted_tank(vehicle: Node3D) -> ArrayMesh:
	# Keep the nested turret and barrel transforms, not the pack's display grid.
	var parts := vehicle.find_children("*", "MeshInstance3D", true, false)
	var poses: Array[Transform3D] = []
	var bounds := AABB()
	for part: MeshInstance3D in parts:
		var pose := part.transform
		var parent := part.get_parent() as Node3D
		while parent != vehicle:
			pose = parent.transform * pose
			parent = parent.get_parent() as Node3D
		pose = Transform3D(vehicle.basis.orthonormalized(), Vector3.ZERO) * pose
		var box := pose * part.get_aabb()
		bounds = box if poses.is_empty() else bounds.merge(box)
		poses.append(pose)
	if bounds.size.z <= 0:
		return null
	var pivot := bounds.get_center()
	pivot.y = bounds.position.y
	var axes := Basis(Vector3.UP, -PI / 2).scaled(Vector3.ONE * (21.5 / bounds.size.z))
	var mount := Transform3D(axes, Vector3.UP * 2.0 - axes * pivot)
	var model := finish()
	model.resource_name = vehicle.name
	for i in parts.size():
		if not _append_textured(model, parts[i], mount * poses[i]):
			return null
	return model


func tank(vehicle: Node3D = null) -> ArrayMesh:
	pontoon()
	if vehicle:
		var model := _mounted_tank(vehicle)
		if model:
			return model
	for side in [-1, 1]:
		box(0, 3.7, side*3, 15, 2.9, 2, BLACK, 1, .86)
		for x in range(-6, 7, 2):
			box(x, 3.5, side*3, 1.55, 1.6, 2.1, GREY, 1, .72)
			box(x, 3.5, side*3, .7, .7, 2.2, STEEL)
		box(0, 5, side*3, 15.5, .95, 2.35, SAND)
		box(-5, 5, side*3, 2.2, .96, 2.37, WHITE)
		box(1, 7.4, side*2.35, 3.2, 2, .3, SIGNAL)
	box(0, 5.55, 0, 16, 2, 7, SAND, 1, .76)
	box(-.4, 7.4, 0, 9.5, 2.6, 5.9, SAND, 1, .57)
	box(-1, 8.95, 0, 2, .55, 2, STEEL)
	box(-3, 10.1, 0, .12, 4.2, .12, BLACK)
	box(7, 7.7, 0, 11, .68, .68, GREY)
	box(11.9, 7.7, 0, 2, 1, 1, SIGNAL)
	return finish()


func _t22() -> ArrayMesh:
	var scene := (load(T22) as PackedScene).instantiate()
	var model := ArrayMesh.new()
	model.resource_name = "T-22"
	# The export is in metres with the waterline at zero and the bow along +X.
	# Bake the full hierarchy into range space (-Z forward), excluding studio lights.
	var forward := Transform3D(Basis(Vector3.UP, PI / 2), Vector3.ZERO)
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var pose := part.transform
		var parent := part.get_parent() as Node3D
		while parent:
			pose = parent.transform * pose
			parent = parent.get_parent() as Node3D
		if not _append_textured(model, part, forward * pose):
			scene.free()
			return null
	scene.free()
	return model if model.get_surface_count() else null


func vessel() -> ArrayMesh:
	if ResourceLoader.exists(T22):
		var model := _t22()
		if model:
			return model
	# Two-tone decommissioned patrol ship, raked prow, open stern landing deck.
	for section in [[-.65, 3, SIGNAL], [2.8, 4, STEEL], [4.9, .3, WHITE]]:
		box(0, section[0], 5, 18, section[1], 69, section[2])
		box(0, section[0], -38, 18, section[1], 17, section[2], .06)
	box(0, 7.2, -4, 14, 4.4, 42, GREY, .86, .86)
	box(0, 10.8, -11, 12, 3.6, 14, WHITE, .87)
	box(0, 13.6, -11, 12.2, 2, 14.2, STEEL, .87)
	box(0, 14.8, -11, 13, .5, 15, SIGNAL, .87)
	mast(15, -12)
	for side in [-1, 1]:
		for z in range(-16, -5, 3):
			box(side*5.58, 13.6, z, 1.12, 2, .33, WHITE)
		for z in range(-22, 38, 4):
			box(side*9, 3.3, z, 1, .82, 1, BLACK)
		for z in [-22, 19, 23]:
			box(side*9, 2.8, z, .18, 4, 2, SIGNAL)
		box(4*side, 12.7, 6, 5, 7, 6, GREY)
		box(4*side, 15.2, 6, 5.2, 2.4, 6.2, SIGNAL)
		box(4*side, 16.7, 6, 5, .7, 6, BLACK)
		box(2*side, 5.1, 28, .8, .1, 7, YELLOW)
	box(0, 5.1, 28, 4, .1, .75, YELLOW)
	return finish()


func _banshee() -> ArrayMesh:
	var scene := (load(BANSHEE) as PackedScene).instantiate()
	var parts := scene.find_children("*", "MeshInstance3D", true, false)
	var part := parts.front() as MeshInstance3D if parts.size() == 1 else null
	if not part:
		scene.free()
		return null
	# The OBJ inside this GLB is Z-up, nose along -X. Bake the conversion
	# into the triangles so the visible airframe and shot surface coincide.
	var bounds := part.get_aabb()
	var center := bounds.get_center()
	center.z = 0.0  # Keep the flight path through the fuselage, not the fin.
	var axes := Basis(Vector3.BACK, Vector3.RIGHT, Vector3.UP)
	axes = axes.scaled(Vector3.ONE * (24.0 / bounds.size.x))
	var model := ArrayMesh.new()
	var loaded := _append_textured(model, part, Transform3D(axes, -(axes * center)))
	scene.free()
	return model if loaded else null


func drone() -> ArrayMesh:
	if ResourceLoader.exists(BANSHEE):
		var model := _banshee()
		if model:
			return model
	# Twin fins, swept outer wings, dark intake and orange tracking bands.
	box(0, 0, 1, 4.6, 3.8, 17, SIGNAL, .93, .69)
	box(0, 0, -8.6, 4.25, 3.8, 8.6, WHITE, .08, .68)
	box(0, 0, 9.5, 3.3, 3, 2.5, STEEL)
	box(0, 1.8, -3, 2.8, 1.7, 6, BLACK, .85, .62)
	box(0, 0, 2, 31, .75, 7, SIGNAL, .15)
	box(0, .4, 8.3, 13, .6, 3.5, WHITE, .6)
	for side in [-1, 1]:
		box(3.2*side, 2.3, 8.5, .6, 4.6, 4, SIGNAL, 1, .55)
		box(3.2*side, 4.3, 8.5, .65, .71, 2.5, BLACK)
		box(10*side, 0, 4.48, 2.2, .83, 2.5, WHITE)
		box(15*side, 0, 5, 1.1, 1.1, 2.8, STEEL)
		box(15*side, .1, 4, 1.2, 1.2, 1.1, HEADLIGHT)
	return finish()
