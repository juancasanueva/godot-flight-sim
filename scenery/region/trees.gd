extends RefCounted
## Each byte selects a crown and its darkest unblocked subcell.

const Detail := preload("res://scenery/terrain/detail.gd")
const SAMPLES := 128
const MAP := preload("res://scenery/region/canopy.png")
const STEP := 30.19036 * 32.0
const ORIGIN := Vector2(0.293824, 0.508361092) * STEP * 40.0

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


func mount(parent: Node3D, stands: Array) -> void:
	for species in 3:
		var data: PackedFloat32Array = stands[species]
		if data.is_empty():
			continue
		var mesh := MultiMesh.new()
		mesh.transform_format = MultiMesh.TRANSFORM_3D
		mesh.use_colors = true
		mesh.mesh = _meshes[species * 3 + 2]
		mesh.instance_count = data.size() >> 4
		mesh.buffer = data
		var batch := MultiMeshInstance3D.new()
		batch.name = Detail.SPECIES[species]
		batch.multimesh = mesh
		batch.set_meta("species", species)
		parent.add_child(batch)


func detail(parent: Node3D, distance: float) -> void:
	var level := 0 if distance < 730 else (1 if distance < 1250 else 2)
	for batch in parent.get_children():
		var fraction := 1.0 - 0.75 * smoothstep(1250.0, 3400.0, distance)
		batch.multimesh.visible_instance_count = ceili(batch.multimesh.instance_count * fraction)
		var index: int = batch.get_meta("species") * 3 + level
		if batch.multimesh.mesh != _meshes[index]:
			batch.multimesh.mesh = _meshes[index]
		batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
