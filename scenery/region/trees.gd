extends RefCounted
## Each byte selects a crown and its darkest unblocked subcell.

const Detail := preload("res://scenery/terrain/detail.gd")
const SAMPLES := 128
const MAP := preload("res://scenery/region/canopy.png")
const STEP := 30.19036 * 32.0
const ORIGIN := Vector2(0.293824, 0.508361092) * STEP * 40.0
const SPLIT := 3
const CLOSE := 320.0
const MIDWAY := 850.0
const SHADE := 700.0

var _pixels := MAP.get_image().get_data()
var _airfields := preload("res://scenery/airport/airfield_ground.gd").new()
var _meshes: Array[Mesh] = []


func _init() -> void:
	for species in 3:
		for level in 3:
			_meshes.append(Detail._tree(level, species))


func build(cell: Vector2i, height_at: Callable) -> Variant:
	var stands := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var rng := RandomNumberGenerator.new()
	rng.seed = 1873 + cell.y * 40 + cell.x
	var populated := false
	var start := Vector2(cell) * STEP - ORIGIN
	var nearby := _airfields.near_cell(cell)
	# An odd stride permutes this power-of-two grid. A shorter visible
	# prefix thins the whole forest instead of cutting off the last rows.
	for i in SAMPLES * SAMPLES:
		var sample_index := (i * 10103) % (SAMPLES * SAMPLES)
		var row := sample_index / SAMPLES
		var col := sample_index % SAMPLES
		var offset := ((cell.y * SAMPLES + row) * 40 + cell.x) * SAMPLES
		var code := _pixels[offset + col]
		if code == 0:
			continue
		var uv := Vector2(col, row) + Vector2(0.25, 0.25) + Vector2(code & 1, (code >> 1) & 1) * 0.5
		var p := start + uv * (STEP / SAMPLES)
		var reserved := false
		for zone in nearby:
			if zone.distance_to(p) <= 8:
				reserved = true
				break
		if reserved:
			continue
		var ground: float = height_at.call(p.x, p.y)
		if ground < 1.5:
			continue
		populated = true
		var species := rng.randi_range(0, 2)
		var width := rng.randf_range(4.0, 8.5)
		var height := rng.randf_range(6.0, 11.0) * (0.75 + code / 360.0)
		height *= [0.85, 1.22, 1.43][species]
		var angle := rng.randf() * TAU
		var c := cos(angle) * width
		var s := sin(angle) * width
		var color: Color = Detail.LEAVES[species] * rng.randf_range(.73, 1.22)
		# Row-major MultiMesh transform and linear colour.
		stands[species].append_array(PackedFloat32Array([
			c, 0, s, p.x, 0, height, 0, ground, -s, 0, c, p.y,
			color.r, color.g, color.b, 1]))
	return stands if populated else null


# Plots choose their own detail, so a cell a kilometre wide models only the
# crowns that are really near.
func mount(parent: Node3D, stands: Array) -> void:
	var low := Vector2.INF
	var high := -Vector2.INF
	for data: PackedFloat32Array in stands:
		for i in range(0, data.size(), 16):
			low = low.min(Vector2(data[i + 3], data[i + 11]))
			high = high.max(Vector2(data[i + 3], data[i + 11]))
	var side := ((high - low) / SPLIT).max(Vector2.ONE)
	for species in 3:
		var data: PackedFloat32Array = stands[species]
		var plots: Array[PackedFloat32Array] = []
		plots.resize(SPLIT * SPLIT)
		for i in range(0, data.size(), 16):
			var at := Vector2i((Vector2(data[i + 3], data[i + 11]) - low) / side).mini(SPLIT - 1)
			plots[at.y * SPLIT + at.x].append_array(data.slice(i, i + 16))
		for index in plots.size():
			if plots[index].is_empty():
				continue
			var mesh := MultiMesh.new()
			mesh.transform_format = MultiMesh.TRANSFORM_3D
			mesh.use_colors = true
			mesh.mesh = _meshes[species * 3 + 2]
			mesh.instance_count = plots[index].size() >> 4
			mesh.buffer = plots[index]
			var batch := MultiMeshInstance3D.new()
			batch.name = "%s_%d" % [Detail.SPECIES[species], index]
			batch.multimesh = mesh
			batch.set_meta("species", species)
			var center := low + (Vector2(index % SPLIT, index / SPLIT) + Vector2.ONE * 0.5) * side
			batch.set_meta("plot", Vector3(center.x, plots[index][7], center.y))
			batch.set_meta("reach", side.length() * 0.5)
			parent.add_child(batch)


func detail(parent: Node3D, distance: float) -> void:
	var camera := parent.get_viewport().get_camera_3d() if parent.is_inside_tree() else null
	var eye := parent.to_local(camera.global_position) if camera else Vector3.ZERO
	# The cell decides how many trees stand, so its plots thin out together.
	var fraction := 1.0 - 0.60 * smoothstep(1250.0, 3400.0, distance)
	for batch in parent.get_children():
		var range_m := distance
		if camera:
			range_m = eye.distance_to(batch.get_meta("plot")) - batch.get_meta("reach")
		var level := 0 if range_m < CLOSE else (1 if range_m < MIDWAY else 2)
		batch.multimesh.visible_instance_count = ceili(batch.multimesh.instance_count * fraction)
		var index: int = batch.get_meta("species") * 3 + level
		if batch.multimesh.mesh != _meshes[index]:
			batch.multimesh.mesh = _meshes[index]
		batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if range_m < SHADE else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
