extends Node3D
## San Francisco Bay in meters: east +X, south +Z, Golden Gate midpoint at zero.

const PIXEL := 30.19036
const SPAN := 1280.0 * PIXEL
const GATE_UV := Vector2(0.293824, 0.508361092)
const ORIGIN := GATE_UV * SPAN
const RELIEF := preload("res://scenery/relief.png")
const BAY := preload("res://scenery/bay.jpg")
const CITY := preload("res://scenery/city.jpg")

var ground := ShaderMaterial.new()
var _heights: Image = RELIEF.get_image()


func _ready() -> void:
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
	var material := ground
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
	preload("res://scenery/terrain/detail.gd").apply(self, material)


func _city() -> void:
	preload("res://scenery/buildings/city.gd").build(self)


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
