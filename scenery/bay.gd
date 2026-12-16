extends Node3D
## San Francisco Bay in meters: east +X, south +Z, Golden Gate midpoint at zero.

const PIXEL := 30.19036
const SPAN := 1280.0 * PIXEL
const GATE_UV := Vector2(0.293824, 0.508361092)
const ORIGIN := GATE_UV * SPAN
const RELIEF := preload("res://scenery/relief.png")
const GATE := preload("res://scenery/relief/gate.png")
const Tiles := preload("res://scenery/relief/tiles.gd")
const FINE_START := Vector2(Tiles.FINE.position) * (SPAN / 40.0)
const FINE_SIZE := Vector2(Tiles.FINE.size) * (SPAN / 40.0)
const FEATHER := 150.0
const BAY := preload("res://scenery/bay.jpg")
const CITY := preload("res://scenery/city.jpg")

var facades: ShaderMaterial
var ground := ShaderMaterial.new()
var _tiles := Tiles.new()
var _heights: Image = RELIEF.get_image()
var _fine: Image = GATE.get_image()


func _ready() -> void:
	_landscape()
	_city()


func _sample(x: int, y: int, source: Image = _heights) -> float:
	var c := source.get_pixel(x, y)
	return (c.r * 256.0 + c.g) * (255.0 / 16.0) - 16.0


func height_at(x: float, z: float) -> float:
	var map := Vector2(x, z) + ORIGIN
	var p := map / PIXEL - Vector2(0.5, 0.5)
	if p.x < 0 or p.y < 0 or p.x >= 1279 or p.y >= 1279:
		return 0.0
	# Match the shader's texel centres and blend before clipping to sea level.
	var local := map - FINE_START
	var edge := local.min(FINE_SIZE - local)
	var weight := smoothstep(0.0, FEATHER, minf(edge.x, edge.y))
	var height := 0.0
	if weight < 1:
		height = _bilinear(_heights, p)
	if weight > 0:
		var q := local / (PIXEL / 8.0) - Vector2(0.5, 0.5)
		q = q.clamp(Vector2.ZERO, Vector2(_fine.get_size()) - Vector2.ONE)
		height = lerpf(height, _bilinear(_fine, q), weight)
	return maxf(0.0, height)


func _bilinear(source: Image, p: Vector2) -> float:
	var i := floori(p.x)
	var j := floori(p.y)
	var east := mini(i + 1, source.get_width() - 1)
	var south := mini(j + 1, source.get_height() - 1)
	var a := lerpf(_sample(i, j, source), _sample(east, j, source), p.x - i)
	var b := lerpf(_sample(i, south, source), _sample(east, south, source), p.x - i)
	return lerpf(a, b, p.y - j)


func _landscape() -> void:
	var material := ground
	material.shader = preload("res://scenery/ground.gdshader")
	material.set_shader_parameter("relief", RELIEF)
	material.set_shader_parameter("gate", GATE)
	material.set_shader_parameter("fine_start", FINE_START)
	material.set_shader_parameter("fine_size", FINE_SIZE)
	material.set_shader_parameter("feather", FEATHER)
	material.set_shader_parameter("bay", BAY)
	material.set_shader_parameter("streets", preload("res://scenery/lights/streets.png"))
	material.set_shader_parameter("city", CITY)
	material.set_shader_parameter("gate_uv", GATE_UV)
	material.set_shader_parameter("span", SPAN)

	_tiles.build(self, material)
	preload("res://scenery/terrain/detail.gd").apply(self, material)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera:
		_tiles.update(camera.global_position)


func _city() -> void:
	facades = preload("res://scenery/buildings/city.gd").build(self)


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
