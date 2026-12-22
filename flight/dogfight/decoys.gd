extends MultiMeshInstance3D
## Flares and chaff of both sides. A salvo is a closed-form function of the sortie
## clock, so seekers, live view and replay all see the same decoys.
enum { FLARE, CHAFF }
const LIFE := [4.2, 5.5]
const FLARES := 6
const SMOKE := 16 # Puffs of smoke behind each flare.
const CLOUD := 44 # Glints in each chaff cloud.
const RETAIN := 27.0 # Seconds kept for the replay.
const POOL := 1800

var salvos: Array[Salvo] = []
var lamp := OmniLight3D.new()
var _paint := ShaderMaterial.new()


class Salvo:
	var kind: int
	var start: float
	var frame: Transform3D
	var velocity: Vector3

	# Air stops the cartridges quickly; the burning ones then sink.
	func piece(i: int, t: float) -> Vector3:
		var age := maxf(0, t - start - (.07 * i if kind == FLARE else 0.0))
		var side := -1.0 if i % 2 else 1.0
		var throw := frame.basis * Vector3(side * (13 + 3 * (i / 2)), -16 + 3.5 * i, 6)
		var drag := 1.15 if kind == FLARE else 2.6
		var glide := (1 - exp(-drag * age)) / drag
		var place := frame.origin + (velocity + throw) * glide
		place += velocity * (.07 * i if kind == FLARE else 0.0) * minf(1, maxf(0, t - start) / .1)
		return place + Vector3.DOWN * (9.0 * age * age / (1 + age * .55) if kind == FLARE else 2.2 * age)

	func centre(t: float) -> Vector3:
		return (piece(2, t) + piece(3, t)) * .5

	func burning(t: float) -> bool:
		return t >= start and t < start + LIFE[kind]


func _init() -> void:
	_paint.shader = preload("res://flight/dogfight/decoy.gdshader")
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = QuadMesh.new()
	multimesh.instance_count = POOL
	multimesh.visible_instance_count = 0
	material_override = _paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3.ONE * -60000, Vector3.ONE * 120000)
	lamp.light_color = Color("ffe2b0")
	lamp.omni_range = 60
	lamp.hide()
	add_child(lamp)


func reset() -> void:
	salvos.clear()
	multimesh.visible_instance_count = 0
	lamp.hide()


func release(kind: int, t: float, frame: Transform3D, velocity: Vector3) -> Salvo:
	while not salvos.is_empty() and t - salvos[0].start > RETAIN:
		salvos.pop_front()
	var salvo := Salvo.new()
	salvo.kind = kind
	salvo.start = t
	salvo.frame = frame
	salvo.velocity = velocity
	salvos.append(salvo)
	return salvo


func present(t: float, night: float) -> void:
	_paint.set_shader_parameter("night", night)
	_paint.set_shader_parameter("clock", fposmod(t, 60))
	var count := 0
	var light := 0.0
	for salvo in salvos:
		if not salvo.burning(t):
			continue
		var age := t - salvo.start
		if salvo.kind == CHAFF:
			var centre := salvo.centre(t)
			for i in CLOUD:
				var spread := Vector3(sin(i * 2.4), cos(i * 3.7), sin(i * 5.3 + 1)) * (1 + 13 * (1 - exp(-age * 1.1)))
				count = _put(count, centre + spread, 2, age / LIFE[CHAFF], i)
			continue
		for i in FLARES:
			var burnt := (t - salvo.start - .07 * i) / LIFE[FLARE]
			if burnt < 0:
				continue
			for k in SMOKE:
				var born := t - (k + 1) * .06
				if born > salvo.start + .07 * i:
					count = _put(count, salvo.piece(i, born) + Vector3(1, 1.5, 0) * (t - born), 1, (t - born) / (SMOKE * .06), i * SMOKE + k)
			count = _put(count, salvo.piece(i, t), 0, burnt, i)
		var glow := 60.0 * (1 - smoothstep(.2, 1.4, age))
		if glow > light:
			light = glow
			lamp.position = salvo.centre(t)
	multimesh.visible_instance_count = count
	lamp.visible = light > 0
	lamp.light_energy = light


func _put(count: int, p: Vector3, layer: int, age: float, id: int) -> int:
	if count >= POOL:
		return count
	multimesh.set_instance_transform(count, Transform3D(Basis.IDENTITY, p))
	multimesh.set_instance_custom_data(count, Color(age, layer, 0, fposmod(id * .618034, 1)))
	return count + 1
