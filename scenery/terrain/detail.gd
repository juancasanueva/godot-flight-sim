extends RefCounted

const MARIN := preload("res://scenery/terrain/marin.jpg")
const PRESIDIO := preload("res://scenery/terrain/presidio.jpg")
const DOWNTOWN := preload("res://scenery/terrain/downtown.jpg")
const MICRO := preload("res://scenery/terrain/micro.png")
const GROVES := preload("res://scenery/terrain/groves.png")
const SPECIES := ["Cypress", "Pine", "Eucalyptus"]
const LEAVES := [Color(0.078, 0.105, 0.026), Color(0.026, 0.066, 0.034), Color(0.091, 0.141, 0.086)]
const PATCH := 96


var _groves: Dictionary[MultiMeshInstance3D, int] = {}
var _trees: Array[ArrayMesh] = []
var _previous := Vector3.INF
var _quality := -1
var _distance_scale := 1.0
var _grass: MultiMeshInstance3D
var _rocks: MultiMeshInstance3D


func apply(bay: Node3D, material: ShaderMaterial) -> void:
	material.set_shader_parameter("marin", MARIN)
	material.set_shader_parameter("presidio", PRESIDIO)
	material.set_shader_parameter("downtown", DOWNTOWN)
	material.set_shader_parameter("micro", MICRO)
	var mask := GROVES.get_image()
	for species in SPECIES.size():
		for level in 3:
			_trees.append(_tree(level, species))
	var rng := RandomNumberGenerator.new()
	rng.seed = 1873
	var origin: Vector2 = bay.FINE_START - bay.ORIGIN
	var spacing: float = bay.FINE_SIZE.x / mask.get_width()
	for row in range(0, mask.get_height(), PATCH):
		for col in range(0, mask.get_width(), PATCH):
			_patch(bay, mask, rng, origin, spacing, Vector2i(col, row))
	_grass = _cover(bay, rng, false)
	_rocks = _cover(bay, rng, true)
	_outcrops(bay, rng)
	preload("res://scenery/terrain/parks.gd").new().build(bay)


class Stand:
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()


func _patch(
		bay: Node3D, mask: Image, rng: RandomNumberGenerator,
		origin: Vector2, cell_size: float, start: Vector2i
) -> void:
	var stands := [Stand.new(), Stand.new(), Stand.new()]
	for y in range(start.y, start.y + PATCH):
		for x in range(start.x, start.x + PATCH):
			var shade := mask.get_pixel(x, y).r
			if shade == 0.0:
				continue
			var cell := Vector2(x + rng.randf(), y + rng.randf())
			var p := origin + cell * cell_size
			var ground: float = bay.height_at(p.x, p.y)
			if ground < 6.0:
				continue
			# Wind-shaped cypresses on the exposed coast, more pines inland.
			var stand_mix := rng.randf() + sin(p.x / 141.0 + cos(p.y / 82.0)) * 0.13
			var species := 0 if stand_mix < (0.56 if p.x < -1400 else 0.27) else (1 if stand_mix < 0.74 else 2)
			var width := rng.randf_range(7.0, 13.0)
			var height := rng.randf_range(10.0, 18.0) * (0.72 + 0.51 * shade)
			var size := Vector3(width, height, width)
			size.y *= [0.85, 1.22, 1.43][species]
			var axes := Basis(Vector3.UP, rng.randf() * TAU)
			var center := Vector3(p.x, ground, p.y)
			var stand: Stand = stands[species]
			stand.poses.append(Transform3D(axes.scaled_local(size), center))
			stand.colors.append(LEAVES[species] * rng.randf_range(0.68, 1.17))
	for species in SPECIES.size():
		var stand: Stand = stands[species]
		if stand.poses.is_empty():
			continue
		var first := 3 * species
		var batch: MultiMeshInstance3D = bay._scatter(_trees[first + 2], stand.poses, stand.colors, 5100)
		batch.name = "%s_%d_%d" % [SPECIES[species], start.x, start.y]
		_groves[batch] = first


static func _tree(level: int, species: int) -> ArrayMesh:
	# Several offset crowns and a buried trunk form one opaque instanced surface.
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := CylinderMesh.new()
	trunk.radial_segments = 4
	trunk.cap_top = false
	trunk.cap_bottom = false
	trunk.bottom_radius = 0.038
	trunk.top_radius = 0.014
	trunk.height = 0.85
	if level < 2:
		surface.append_from(trunk, 0, Transform3D(Basis.IDENTITY, Vector3(0, 0.17, 0)))
	var crown := SphereMesh.new()
	crown.radial_segments = 7 if level == 0 else 5
	crown.rings = 1 if level == 2 else 2
	if species == 1:
		var pine := CylinderMesh.new()
		pine.radial_segments = 7 if level == 0 else 5
		pine.top_radius = 0.02
		var layers: int = [6, 3, 1][level]
		for i in layers:
			var t := i / float(layers)
			pine.bottom_radius = 0.49 - t * 0.29
			pine.height = minf(0.83 - t * 0.63, 0.83 if level == 2 else 0.35)
			var center := Vector3.UP * (0.22 + t * 0.65 + pine.height * 0.5)
			surface.append_from(pine, 0, Transform3D(Basis(Vector3.UP, i * 0.6), center))
	elif level == 2:
		var size := Vector3(1.11, 0.81, 1.0) if species == 0 else Vector3(0.88, 0.69, 0.9)
		surface.append_from(crown, 0, Transform3D(Basis.IDENTITY.scaled(size), Vector3(0, 0.64, 0)))
	for lobe in (0 if species == 1 else [8, 4, 0][level]):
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
		if species == 2:
			center.y = 0.3 + center.y * 0.65
			center.x += 0.16 * sin(lobe * 0.6)
			size *= Vector3(0.82, 0.69, 0.83)
		surface.append_from(crown, 0, Transform3D(axis.scaled_local(size), center))
	var foliage := ShaderMaterial.new()
	foliage.shader = preload("res://scenery/terrain/foliage.gdshader")
	foliage.set_shader_parameter("micro", MICRO)
	surface.set_material(foliage)
	return surface.commit()


func update(camera: Vector3, quality: int, distance_scale := 1.0) -> void:
	if quality == _quality and distance_scale == _distance_scale and camera.distance_squared_to(_previous) < 60 * 60:
		return
	_previous = camera
	_quality = quality
	_distance_scale = distance_scale
	var scale: float = [0.69, 1.0, 1.36][quality]
	for grove in _groves:
		var distance := camera.distance_to(grove.get_aabb().get_center()) / scale
		var level := 0 if distance < 520 else (1 if distance < 1450 else 2)
		var mesh := _trees[_groves[grove] + level]
		if grove.multimesh.mesh != mesh:
			grove.multimesh.mesh = mesh
		grove.visibility_range_end = 5100 * scale * distance_scale
		grove.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if distance < 1100 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
	for key in ["relief", "gate", "fine_start", "fine_size", "feather", "span", "gate_uv", "marin", "presidio", "micro", "banks", "shelter"]:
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


func _outcrops(bay: Node3D, rng: RandomNumberGenerator) -> void:
	var crag := CylinderMesh.new()
	crag.radial_segments = 5
	crag.top_radius = 0.20
	crag.bottom_radius = 0.59
	var material := ShaderMaterial.new()
	material.shader = preload("res://scenery/terrain/schist.gdshader")
	material.set_shader_parameter("micro", MICRO)
	crag.material = material
	# Embed slanted stacks in steep coastal faces, outside the flat beach.
	for zone in [Rect2(-5450, -1800, 4950, 1540), Rect2(-3250, 1600, 2950, 2660)]:
		var stones := Stand.new()
		for i in 8400:
			var p: Vector2 = zone.position + Vector2(rng.randf(), rng.randf()) * zone.size
			var h: float = bay.height_at(p.x, p.y)
			if h < 0.4 or h > 67:
				continue
			var drop := Vector2(bay.height_at(p.x + 8, p.y) - h, bay.height_at(p.x, p.y + 8) - h)
			if drop.length() < 5.2:
				continue
			var axes := Basis(Vector3.UP, -drop.angle()) * Basis(Vector3.FORWARD, rng.randf_range(0.1, 0.63))
			var width := rng.randf_range(4.0, 15.0)
			var size := Vector3(width, rng.randf_range(3.0, 9.0), width * 1.6)
			stones.poses.append(Transform3D(axes.scaled_local(size), Vector3(p.x, h - 3.9, p.y)))
			stones.colors.append(Color("766b5a").lerp(Color("403c39"), rng.randf()).srgb_to_linear())
		var batch: MultiMeshInstance3D = bay._scatter(crag, stones.poses, stones.colors, 4700)
		if batch:
			batch.name = "Outcrop_%d" % zone.position.x
