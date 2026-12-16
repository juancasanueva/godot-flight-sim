extends RefCounted

const MARIN := preload("res://scenery/terrain/marin.jpg")
const PRESIDIO := preload("res://scenery/terrain/presidio.jpg")
const DOWNTOWN := preload("res://scenery/terrain/downtown.jpg")
const MICRO := preload("res://scenery/terrain/micro.png")
const GROVES := preload("res://scenery/terrain/groves.png")
const MASK_SIZE := Vector2i(512, 384)


var _groves: Array[MultiMeshInstance3D] = []
var _trees: Array[ArrayMesh] = []
var _previous := Vector3.INF
var _quality := -1
var _grass: MultiMeshInstance3D
var _rocks: MultiMeshInstance3D


func apply(bay: Node3D, material: ShaderMaterial) -> void:
	material.set_shader_parameter("marin", MARIN)
	material.set_shader_parameter("presidio", PRESIDIO)
	material.set_shader_parameter("downtown", DOWNTOWN)
	material.set_shader_parameter("micro", MICRO)
	# Each half of the mask samples a zoom-16 inset at 32 cells per tile.
	var mask := GROVES.get_image()
	_trees = [_tree(0), _tree(1), _tree(2)]
	var rng := RandomNumberGenerator.new()
	rng.seed = 1873
	var tile: float = bay.SPAN / 80.0
	for region in 2:
		var offset := Vector2(12, 28) if region == 0 else Vector2(16, 42)
		var origin: Vector2 = offset * tile - bay.ORIGIN
		for row in range(0, MASK_SIZE.y, 64):
			for col in range(0, MASK_SIZE.x, 64):
				_patch(bay, mask, rng, origin, tile / 32.0, Vector2i(col, row), region * MASK_SIZE.y)
	_grass = _cover(bay, rng, false)
	_rocks = _cover(bay, rng, true)


func _patch(
		bay: Node3D, mask: Image, rng: RandomNumberGenerator,
		origin: Vector2, cell_size: float, start: Vector2i, mask_row: int
) -> void:
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()
	for y in range(start.y, start.y + 64):
		for x in range(start.x, start.x + 64):
			var shade := mask.get_pixel(x, mask_row + y).r
			if shade == 0.0:
				continue
			var cell := Vector2(x + rng.randf(), y + rng.randf())
			var p := origin + cell * cell_size
			var ground: float = bay.height_at(p.x, p.y)
			if ground < 6.0:
				continue
			var width := rng.randf_range(8.0, 15.0)
			var height := rng.randf_range(9.0, 18.0) * (0.72 + 0.51 * shade)
			var axes := Basis(Vector3.UP, rng.randf() * TAU)
			var size := Vector3(width, height, width)
			var center := Vector3(p.x, ground, p.y)
			poses.append(Transform3D(axes.scaled_local(size), center))
			var leaves := Color(0.095, 0.128, 0.038).lerp(Color(0.033, 0.076, 0.042), shade)
			colors.append(leaves * rng.randf_range(0.76, 1.24))
	if not poses.is_empty():
		_groves.append(bay._scatter(_trees[2], poses, colors, 5100.0))


static func _tree(level: int) -> ArrayMesh:
	# Several offset crowns and a buried trunk form one opaque instanced surface.
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := CylinderMesh.new()
	trunk.radial_segments = 4
	trunk.cap_top = false
	trunk.cap_bottom = false
	trunk.bottom_radius = 0.052
	trunk.top_radius = 0.014
	trunk.height = 0.85
	if level < 2:
		surface.append_from(trunk, 0, Transform3D(Basis.IDENTITY, Vector3(0, 0.17, 0)))
	var crown := SphereMesh.new()
	crown.radial_segments = 7 if level == 0 else 5
	crown.rings = 1 if level == 2 else 2
	if level == 2:
		surface.append_from(crown, 0, Transform3D(Basis.IDENTITY.scaled(Vector3(1.05, 0.94, 1.0)), Vector3(0, 0.59, 0)))
	for lobe in [11, 4, 0][level]:
		var axis := Basis(Vector3.UP, 2.0944 * lobe)
		var size := Vector3(0.61, 0.49, 0.56)
		var center := axis * Vector3(0.26, 0.46 + lobe * 0.073, 0.0)
		if lobe == 3:
			size = Vector3(0.72, 0.56, 0.64)
			center = Vector3(0.045, 0.766, -0.084)
		elif lobe > 3:
			axis = Basis(Vector3.UP, 2.4 * lobe)
			size = Vector3(0.39, 0.33, 0.29)
			center = axis * Vector3(0.38, 0.55 + 0.21 * sin(lobe * 0.89), 0.0)
		surface.append_from(crown, 0, Transform3D(axis.scaled_local(size), center))
	var foliage := ShaderMaterial.new()
	foliage.shader = preload("res://scenery/terrain/foliage.gdshader")
	foliage.set_shader_parameter("micro", MICRO)
	surface.set_material(foliage)
	return surface.commit()


func update(camera: Vector3, quality: int) -> void:
	if quality == _quality and camera.distance_squared_to(_previous) < 60 * 60:
		return
	_previous = camera
	_quality = quality
	var scale: float = [0.69, 1.0, 1.36][quality]
	for grove in _groves:
		var distance := camera.distance_to(grove.get_aabb().get_center()) / scale
		var level := 0 if distance < 890 else (1 if distance < 1810 else 2)
		if grove.multimesh.mesh != _trees[level]:
			grove.multimesh.mesh = _trees[level]
		grove.visibility_range_end = 5100 * scale
		grove.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if level == 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	# Cover is wrapped around the view in the shader. Skip both draws when
	# clear of the headlands, even when looking down from a high altitude.
	var near := Rect2(-6000, -6000, 10600, 12700).has_point(Vector2(camera.x, camera.z))
	for batch in [_grass, _rocks]:
		batch.visible = near and camera.y < 500 + 175 * scale
		batch.multimesh.visible_instance_count = int(batch.multimesh.instance_count * [0.42, 0.72, 1.0][quality])


func _cover(bay: Node3D, rng: RandomNumberGenerator, stone: bool) -> MultiMeshInstance3D:
	var mesh: Mesh
	if stone:
		var rock := SphereMesh.new()
		rock.radial_segments = 7
		rock.rings = 2
		mesh = rock
	else:
		var tuft := SurfaceTool.new()
		tuft.begin(Mesh.PRIMITIVE_TRIANGLES)
		for blade in 10:
			var dir := Basis(Vector3.UP, blade * 2.4)
			var spread := rng.randf_range(0.03, 0.64)
			tuft.add_vertex(dir * Vector3(spread, -0.24, -0.11))
			tuft.add_vertex(dir * Vector3(spread * 1.55, 1.0 - spread * 0.54, 0.0))
			tuft.add_vertex(dir * Vector3(spread, -0.24, 0.11))
		tuft.generate_normals()
		mesh = tuft.commit()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/terrain/cover.gdshader")
	mat.set_shader_parameter("stone", stone)
	for key in ["relief", "gate", "fine_start", "fine_size", "feather", "span", "gate_uv", "marin", "presidio", "micro"]:
		mat.set_shader_parameter(key, bay.ground.get_shader_parameter(key))
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()
	for i in (1700 if stone else 12000):
		var size := rng.randf_range(0.48, 1.25)
		var axes := Basis(Vector3.UP, rng.randf() * TAU)
		if stone:
			axes = axes.rotated(Vector3.RIGHT, rng.randf_range(-0.45, 0.45))
			axes = axes.scaled(Vector3(3.1, 2.4, 2.1))
		var p := Vector3(rng.randf(), 0, rng.randf()) * 400
		poses.append(Transform3D(axes.scaled(Vector3.ONE * size), p))
		colors.append(Color.WHITE * rng.randf_range(0.58, 1.29))
	var batch: MultiMeshInstance3D = bay._scatter(mesh, poses, colors, 0)
	batch.name = "Rocks" if stone else "Grass"
	batch.material_override = mat
	batch.custom_aabb = AABB(Vector3(-6300,-10,-6300), Vector3(11200,900,13300))
	if not stone:
		batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return batch
