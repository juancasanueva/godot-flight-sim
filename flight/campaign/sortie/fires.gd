extends Node3D
## What burns on the ground. Only the nearest fires have flames; smoke of the big ones
## stands over the Bay for an hour and a half.
const FLAMES := 10
const COLUMNS := 14
const PUFFS := 46

class Blaze:
	var at: Vector3
	var from: float # On the sortie clock; what burnt before has a negative one.
	var until: float
	var tall: bool

var blazes: Array[Blaze] = []
var _flames: Array[MultiMeshInstance3D] = []
var _lamps: Array[OmniLight3D] = []
var _columns: Array[MultiMeshInstance3D] = []
var _smoke := ShaderMaterial.new()


func setup(source: MultiMeshInstance3D, noise: Texture2D) -> void:
	_smoke.shader = preload("res://flight/campaign/sortie/smoke.gdshader")
	_smoke.set_shader_parameter("field", noise)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = QuadMesh.new()
	batch.instance_count = PUFFS
	for i in PUFFS:
		batch.set_instance_transform(i, Transform3D.IDENTITY)
	for i in FLAMES:
		var lamp := OmniLight3D.new()
		lamp.omni_range = 24
		lamp.light_color = Color("ff7237")
		lamp.position.y = 5
		_flames.append(_pool(source.multimesh, source.material_override, 125))
		_flames[-1].add_child(lamp)
		_lamps.append(lamp)
	for i in COLUMNS:
		_columns.append(_pool(batch, _smoke, 700))


func _pool(batch: MultiMesh, paint: Material, room: float) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	node.multimesh = batch
	node.material_override = paint
	node.extra_cull_margin = room
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.hide()
	add_child(node)
	return node


func clear() -> void:
	blazes.clear()
	for node in _flames + _columns:
		node.hide()


func light(at: Vector3, from: float, seconds: float, tall: bool) -> void:
	var blaze := Blaze.new()
	blaze.at = at
	blaze.from = from
	blaze.until = from + seconds
	blaze.tall = tall
	blazes.append(blaze)


func present(t: float, camera: Camera3D, night: float, wind: Vector3) -> void:
	_smoke.set_shader_parameter("night", night)
	_smoke.set_shader_parameter("wind", Vector3(wind.x, 0, wind.z) * .5 + Vector3(2.5, 0, .8))
	var burning := blazes.filter(func(b: Blaze) -> bool: return t >= b.from and t < b.until)
	var eye := camera.global_position
	burning.sort_custom(func(a: Blaze, b: Blaze) -> bool: return a.at.distance_squared_to(eye) < b.at.distance_squared_to(eye))
	for i in FLAMES:
		var on: bool = i < burning.size() and burning[i].at.distance_squared_to(eye) < 36e6
		_flames[i].visible = on
		if on:
			var age: float = t - burning[i].from
			_flames[i].position = burning[i].at + Vector3.UP * 3
			_flames[i].set_instance_shader_parameter("age", age if burning[i].from > 0 else age + 60)
			_lamps[i].visible = burning[i].at.distance_squared_to(eye) < 4e6
			_lamps[i].light_energy = 30 + 8 * sin(17 * age) + 5 * sin(29 * age)
	var tall := burning.filter(func(b: Blaze) -> bool: return b.tall)
	for i in COLUMNS:
		_columns[i].visible = i < tall.size()
		if i < tall.size():
			_columns[i].position = tall[i].at
			_columns[i].set_instance_shader_parameter("age", t - tall[i].from + (90.0 if tall[i].from <= 0 else 0.0))

