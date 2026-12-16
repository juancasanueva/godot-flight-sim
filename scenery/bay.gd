extends Node3D
## San Francisco Bay in meters: east +X, south +Z, Golden Gate midpoint at zero.

const PIXEL := 30.19036
const SPAN := 1280.0 * PIXEL
const GATE_UV := Vector2(0.293824, 0.508361092)
const ORIGIN := GATE_UV * SPAN
const RELIEF := preload("res://scenery/relief.png")
const BAY := preload("res://scenery/bay.jpg")
const CITY := preload("res://scenery/city.jpg")
const SALESFORCE := Vector2(7157, 3362)
const PYRAMID := Vector2(6638, 2750)

var _heights: Image = RELIEF.get_image()
var _rng := RandomNumberGenerator.new()
var _box := BoxMesh.new()


func _ready() -> void:
	_rng.seed = 1873
	_landscape()
	_city()


func _sample(x: int, y: int) -> float:
	var c := _heights.get_pixel(x, y)
	return (c.r * 256.0 + c.g) * (255.0 / 16.0) - 16.0


func height_at(x: float, z: float) -> float:
	var p := (Vector2(x, z) + ORIGIN) / PIXEL - Vector2(0.5, 0.5)
	if p.x < 0 or p.y < 0 or p.x >= 1279 or p.y >= 1279:
		return 0.0
	var i := floori(p.x)
	var j := floori(p.y)
	var north := lerpf(_sample(i, j), _sample(i + 1, j), p.x - i)
	var south := lerpf(_sample(i, j + 1), _sample(i + 1, j + 1), p.x - i)
	return maxf(0.0, lerpf(north, south, p.y - j))


func _landscape() -> void:
	var material := ShaderMaterial.new()
	material.shader = preload("res://scenery/ground.gdshader")
	material.set_shader_parameter("relief", RELIEF)
	material.set_shader_parameter("bay", BAY)
	material.set_shader_parameter("city", CITY)
	material.set_shader_parameter("gate_uv", GATE_UV)
	material.set_shader_parameter("span", SPAN)

	# Shared grid, one vertex per DEM sample. Each patch can be culled separately.
	var grid := PlaneMesh.new()
	var side := 128.0 * PIXEL
	grid.size = Vector2(side, side)
	grid.subdivide_width = 127
	grid.subdivide_depth = 127
	grid.material = material
	for j in 10:
		for i in 10:
			var patch := MeshInstance3D.new()
			patch.mesh = grid
			var center := (Vector2(i, j) + Vector2(0.5, 0.5)) * side - ORIGIN
			patch.position = Vector3(center.x + PIXEL * 0.5, 0, center.y + PIXEL * 0.5)
			patch.custom_aabb = AABB(Vector3(-side / 2, -16, -side / 2), Vector3(side, 850, side))
			patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(patch)


func _city() -> void:
	var walls := ShaderMaterial.new()
	walls.shader = preload("res://scenery/facades.gdshader")
	_box.material = walls
	var photo := CITY.get_image()
	if photo.is_compressed():
		photo.decompress()
	photo.resize(512, 512, Image.INTERPOLATE_LANCZOS)
	# Different grids meet at Market Street. Skip parks and ridges by sampling
	# the actual aerial color at the center of each candidate parcel.
	for district in 3:
		var angle: float = [0.048, 0.17, 0.785][district]
		var anchor: Vector2 = [Vector2(0, 6000), PYRAMID, SALESFORCE][district]
		for row in range(-4, 5):
			for col in range(-5, 6):
				var center := anchor + Vector2(col * 1152, row * 1152).rotated(-angle)
				if center.x < -4200 or center.x > 9400 or center.y < 900 or center.y > 11200:
					continue
				_district(photo, center, district, angle)
	_landmarks()
	_woodland(photo)


func _ground_color(photo: Image, p: Vector2) -> Color:
	var uv := ((p + ORIGIN) / SPAN * 40.0 - Vector2(7, 16)) / 16.0
	if not Rect2(0, 0, 1, 1).has_point(uv):
		return Color.BLACK
	return photo.get_pixel(int(uv.x * 512), int(uv.y * 512))


func _district(photo: Image, center: Vector2, district: int, angle: float) -> void:
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()
	var axes := Basis(Vector3.UP, angle)
	for row in 36:
		if row % 4 == 0:
			continue
		for col in 36:
			if col % 6 == 0:
				continue
			var offset := (Vector2(col, row) - Vector2(17.5, 17.5)) * 32.0
			var p := center + offset.rotated(-angle)
			if p.y < 900 or p.y > 11100 or p.x > 8650:
				continue
			var zone := 0 if p.x < 3400 else (1 if p.x + p.y < 11100 else 2)
			if zone != district or p.distance_to(SALESFORCE) < 70 or p.distance_to(PYRAMID) < 65:
				continue
			var color := _ground_color(photo, p)
			if color.g > color.r * 1.05 or color.b < color.g * 0.80 or color.r < 0.29:
				continue
			var ground := height_at(p.x, p.y)
			if ground < 2.0 or ground > 205.0:
				continue
			# Keep the Embarcadero open and taper office towers toward the bay.
			var inland := minf(height_at(p.x + 95, p.y), height_at(p.x, p.y - 95))
			if inland < 0.5:
				continue
			var inland_far := minf(height_at(p.x + 310, p.y), height_at(p.x, p.y - 310))
			var setback := smoothstep(0.0, 5.0, inland_far)
			var cbd := (p - Vector2(6810, 3280)).rotated(-0.74) / Vector2(1080, 690)
			var core := exp(-cbd.length_squared()) * lerpf(0.07, 1.0, setback)
			var floors := 2 + int(_rng.randf_range(0, 3) + pow(_rng.randf(), 4) * core * 64)
			var tall := floors * 3.32
			var size := Vector3(_rng.randf_range(16, 28), tall + 9, _rng.randf_range(19, 29))
			var origin := Vector3(p.x, ground + (tall - 9) * 0.5, p.y)
			var paint := Color(0.58, 0.44, 0.32).lerp(Color(0.19, 0.26, 0.33), _rng.randf())
			poses.append(Transform3D(axes.scaled_local(size), origin))
			colors.append(paint * _rng.randf_range(0.46, 1.31))
			if tall > 34:
				var cap := size * Vector3(0.66, 0.095, 0.73)
				origin.y = ground + tall + cap.y * 0.49
				poses.append(Transform3D(axes.scaled_local(cap), origin))
				colors.append(paint)
	_scatter(_box, poses, colors, 14500.0)


func _woodland(photo: Image) -> void:
	# Place small groves over dark green patches around the bridge and parks.
	var leaves := StandardMaterial3D.new()
	leaves.vertex_color_use_as_albedo = true
	leaves.roughness = 1.0
	var crown := SphereMesh.new()
	crown.radial_segments = 6
	crown.rings = 2
	crown.material = leaves
	for row in range(-2, 4):
		for col in range(-2, 2):
			var poses: Array[Transform3D] = []
			var colors := PackedColorArray()
			for i in 4000:
				var p := Vector2(col + _rng.randf(), row + _rng.randf()) * 2000.0
				var color := _ground_color(photo, p)
				if color.g < color.r * 1.12 or color.g > 0.41 or color.b > color.r * 0.95:
					continue
				var ground := height_at(p.x, p.y)
				if ground < 8.0:
					continue
				var size := Vector3(14, 21, 14) * _rng.randf_range(0.52, 1.16)
				var center := Vector3(p.x, ground + size.y * 0.29, p.y)
				poses.append(Transform3D(Basis.from_scale(size), center))
				colors.append(Color(0.064, 0.115, 0.047) * _rng.randf_range(0.55, 1.45))
			_scatter(crown, poses, colors, 6500.0)


func _scatter(mesh: Mesh, poses: Array[Transform3D], colors: PackedColorArray, limit: float) -> void:
	if poses.is_empty():
		return

	var block := MultiMesh.new()
	block.transform_format = MultiMesh.TRANSFORM_3D
	block.use_colors = true
	block.mesh = mesh
	block.instance_count = poses.size()
	for i in poses.size():
		block.set_instance_transform(i, poses[i])
		block.set_instance_color(i, colors[i])
	var batch := MultiMeshInstance3D.new()
	batch.multimesh = block
	batch.visibility_range_end = limit
	add_child(batch)


func _landmarks() -> void:
	# Hand-built silhouettes, not surveyed building models.
	_tower(PYRAMID, 4, [0, 205, 260], [46, 10, 0.5], Color("e6dac2"))
	_tower(SALESFORCE, 20, [0, 180, 280, 326], [37, 34, 28, 22], Color("81a4bb"))


func _tower(p: Vector2, sides: int, levels: Array, widths: Array, color: Color) -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.27
	mat.metallic = 0.36
	for i in levels.size() - 1:
		var shell := CylinderMesh.new()
		shell.radial_segments = sides
		shell.bottom_radius = widths[i]
		shell.top_radius = widths[i + 1]
		shell.height = levels[i + 1] - levels[i]
		shell.material = mat
		var tower := MeshInstance3D.new()
		tower.mesh = shell
		tower.rotation.y = 0.955
		tower.position = Vector3(p.x, height_at(p.x, p.y) + levels[i] + shell.height / 2, p.y)
		add_child(tower)
