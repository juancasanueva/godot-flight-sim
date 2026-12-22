extends MultiMeshInstance3D
## Smoke and engine fire of every damaged aircraft, rebuilt from recorded flight for
## any moment. Puffs are born at fixed times, so a seek always finds the same ones.
const LIFE := 2.8
const STEP := .028
const FLAMES := 8
const POOL := 560

var lamp := OmniLight3D.new()
var _paint := ShaderMaterial.new()
var _count := 0


func _init() -> void:
	_paint.shader = preload("res://flight/dogfight/wake.gdshader")
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = QuadMesh.new()
	multimesh.instance_count = POOL
	multimesh.visible_instance_count = 0
	material_override = _paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3.ONE * -60000, Vector3.ONE * 120000)
	lamp.light_color = Color("ff8a3c")
	lamp.omni_range = 26
	add_child(lamp)


func begin(night: float) -> void:
	_count = 0
	lamp.hide()
	_paint.set_shader_parameter("night", night)


## tail(t) is where the smoke leaves the jet; state(t) is Vector2(smoke, fire).
func trail(t: float, tail: Callable, state: Callable, drift := Vector3(2, 3, 0)) -> void:
	var first := maxi(0, ceili((t - LIFE) / STEP))
	for i in range(first, floori(t / STEP) + 1):
		var born := i * STEP
		var strength: Vector2 = state.call(born)
		if strength == Vector2.ZERO:
			continue
		var age := t - born
		_puff(tail.call(born) + drift * age, age / LIFE, strength, i)
	var now: Vector2 = state.call(t)
	if now.y <= 0:
		return
	# Flames stay on the jet between two puffs.
	var origin: Vector3 = tail.call(t)
	var back: Vector3 = (tail.call(t - .02) - origin).normalized()
	for i in FLAMES:
		var reach := i * 1.25 + fposmod(t * 9 + i * .37, 1)
		_puff(origin + back * reach, -.12 * reach - .001, Vector2(1, 1 - i * .1), roundi(t * 24) + i * 7)
	lamp.show()
	lamp.position = origin + Vector3.UP * 2
	lamp.light_energy = 30 + 8 * sin(t * 23) + 5 * sin(t * 41)


func finish() -> void:
	multimesh.visible_instance_count = _count


func _puff(p: Vector3, age: float, strength: Vector2, id: int) -> void:
	if _count == POOL:
		return
	multimesh.set_instance_transform(_count, Transform3D(Basis.IDENTITY, p))
	multimesh.set_instance_custom_data(_count, Color(age, strength.y, strength.x, fposmod(id * .618034, 1)))
	_count += 1
