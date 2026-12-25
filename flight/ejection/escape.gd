extends Node3D
## One pilot leaving a jet: seat, rocket, parachute and landing. The whole path is worked
## out when the handle is pulled, so any moment can be shown in any order.
const Wake := preload("res://flight/dogfight/wake.gd")
const Model := preload("res://models/ejection.glb")
const IGNITE := .3 # The cockpit canopy leaves first.
const BURN := .42
const THRUST := 80.0
const OPEN := 1.7 # The parachute leaves the headrest and the seat falls away.
const FILL := 1.3
const SEAT_DRAG := 9.8 / (58.0 * 58)
const CHUTE_DRAG := 9.8 / (6.0 * 6)
const STEP := .02
const SETTLED := 10.0 # From here on the descent is a straight line.
const LEGS := 1.12 # Chest above the soles.
const FLOAT := .15 # Chest above the water.
const RISE := 7.2 # Chest to canopy.
const COLLAPSE := 3.5

static var _cloth: Mesh # Shared by every parachute.

var start := INF
var landed := INF
var afloat := false
var pilot := Node3D.new()
var seat: MeshInstance3D
var seated: MeshInstance3D
var hanging: MeshInstance3D
var parachute: MeshInstance3D
var _flame := MeshInstance3D.new()
var _smoke := Wake.new()
var _path := PackedVector3Array()
var _turn: Array[Quaternion] = []
var _seat_path := PackedVector3Array() # From the separation on.
var _steady: Vector3
var _seat_steady: Vector3
var _seat_floor := 0.0
var _drift := Vector3.BACK # Where the empty canopy falls.


func _init() -> void:
	var model := Model.instantiate()
	add_child(pilot)
	seated = _take(model, "Seated", pilot)
	hanging = _take(model, "Hanging", pilot)
	parachute = _take(model, "Parachute", pilot)
	seat = _take(model, "Seat", self)
	model.free()
	if not _cloth:
		_cloth = parachute.mesh.duplicate()
		for i in _cloth.get_surface_count():
			var skin := ShaderMaterial.new()
			skin.shader = preload("res://flight/ejection/cloth.gdshader")
			skin.set_shader_parameter("tint", (_cloth.surface_get_material(i) as BaseMaterial3D).albedo_color)
			_cloth.surface_set_material(i, skin)
	parachute.mesh = _cloth
	parachute.extra_cull_margin = 4
	var cone := CylinderMesh.new()
	cone.top_radius = .13
	cone.bottom_radius = .02
	cone.height = 2.6
	var fire := StandardMaterial3D.new()
	fire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	fire.albedo_color = Color(9, 4.6, 1.5, .8)
	cone.material = fire
	_flame.mesh = cone
	_flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_flame.position = Vector3(0, -2, .1)
	seat.add_child(_flame)
	add_child(_smoke)
	hide()


func _take(model: Node, part: String, to: Node3D) -> MeshInstance3D:
	var node := model.get_node(part) as MeshInstance3D
	node.owner = null
	model.remove_child(node)
	to.add_child(node)
	return node


func clear() -> void:
	start = INF
	landed = INF
	hide()


## frame is the pilot's chest in the cockpit; ground(point) and solid(point) end the descent.
func launch(frame: Transform3D, velocity: Vector3, now: float, ground: Callable, solid: Callable, wind: Vector3) -> void:
	clear()
	start = now
	_path.clear()
	_turn.clear()
	_seat_path.clear()
	var p := frame.origin
	var v := velocity
	var seat_speed := Vector3.ZERO
	var turn := frame.basis.orthonormalized().get_rotation_quaternion()
	# The seat steers itself towards the sky.
	var away := (frame.basis.y.normalized() + Vector3.UP * .7).normalized()
	var age := 0.0
	var parted := Vector3.ZERO
	while age <= SETTLED:
		_path.append(p)
		_turn.append(turn)
		if age >= OPEN:
			if _seat_path.is_empty():
				parted = p
				seat_speed = v + turn * Vector3(0, -3, 3)
			_seat_path.append(parted)
			seat_speed = _drag(seat_speed, Vector3.ZERO, SEAT_DRAG) + Vector3.DOWN * 9.8 * STEP
			parted += seat_speed * STEP
		var up := turn * Vector3.UP
		var goal := up
		if age >= IGNITE:
			var fill := _fill(age)
			v = _drag(v, wind * fill, lerpf(SEAT_DRAG, CHUTE_DRAG, fill * fill))
			v.y -= 9.8 * STEP
			if age < IGNITE + BURN:
				v += away * THRUST * STEP
			# The body hangs from the parachute, wherever that is being pulled.
			goal = (wind - v).normalized() if fill > 0 else (away - v * .002).normalized()
		if up.dot(goal) > -.99:
			turn = (Quaternion(up, up.slerp(goal, 1 - exp(-STEP * 4))) * turn).normalized()
		p += v * STEP
		age += STEP
		if _stops(p, ground, solid, age):
			_path.append(p)
			_turn.append(turn)
			break
	_steady = v
	_seat_steady = seat_speed
	while landed == INF:
		age += .25
		p += v * .25
		_stops(p, ground, solid, age)
		if age > 1800:
			landed = start + age
	_drift = Vector3(wind.x, 0, wind.z).normalized() if wind.length() > .3 else Vector3.BACK
	_seat_floor = ground.call(parted)


func _drag(v: Vector3, air: Vector3, drag: float) -> Vector3:
	var wind := v - air
	return air + wind / (1 + drag * wind.length() * STEP)


func _stops(p: Vector3, ground: Callable, solid: Callable, age: float) -> bool:
	if age < IGNITE + BURN:
		return false
	var floor_y: float = ground.call(p)
	var clear_of := FLOAT if floor_y <= .05 else LEGS
	if p.y > floor_y + clear_of and not solid.call(p - Vector3.UP * LEGS):
		return false
	landed = start + age
	if age > SETTLED:
		landed -= clampf((floor_y + clear_of - p.y) / maxf(1, -_steady.y), 0, .25) # Back to the moment of contact.
	afloat = floor_y <= .05 and p.y <= floor_y + clear_of
	return true


func _fill(age: float) -> float:
	return smoothstep(OPEN, OPEN + FILL, age)


## 0 with the parachute still packed, 1 with it full.
func opening(t: float) -> float:
	return _fill(t - start)


func pose(t: float) -> Transform3D:
	var age := clampf(minf(t, landed) - start, 0, INF)
	var last := _path.size() - 1
	var i := mini(floori(age / STEP), last)
	var f := clampf(age / STEP - i, 0, 1)
	var j := mini(i + 1, last)
	var at := _path[i].lerp(_path[j], f)
	if i == last:
		at += _steady * maxf(0, age - last * STEP)
	var frame := Basis(_turn[i].slerp(_turn[j], f))
	var fill := _fill(age)
	if fill > 0:
		# Swinging below the canopy, and turning slowly with it.
		var under := age - OPEN
		var swing := fill * (.24 * exp(-.3 * under) + .035) * smoothstep(-.5, 3, landed - t)
		var sway := Vector2(sin(1.15 * under), .6 * sin(.93 * under + 1)) * swing
		var tilt := Basis(Vector3.RIGHT, sway.x) * Basis(Vector3.BACK, sway.y)
		var hang := frame.y * RISE
		at += hang - tilt * hang
		frame = tilt * frame * Basis(Vector3.UP, .16 * maxf(0, under - 1))
	if t > landed:
		var rest := smoothstep(0, .8, t - landed)
		var ahead := Vector3(frame.z.x, 0, frame.z.z).normalized()
		frame = frame.slerp(Basis(Vector3.UP.cross(ahead), Vector3.UP, ahead), rest).orthonormalized()
	return Transform3D(frame, at)


func _seat_pose(t: float) -> Transform3D:
	var age := t - start - OPEN
	if age <= 0:
		return pose(t)
	var last := _seat_path.size() - 1
	var i := mini(floori(age / STEP), last)
	var at := _seat_path[i].lerp(_seat_path[mini(i + 1, last)], clampf(age / STEP - i, 0, 1))
	if i == last:
		at += _seat_steady * maxf(0, age - last * STEP)
	var tumble := Basis(Vector3(.9, .3, .2).normalized(), 2.6 * age)
	return Transform3D(Basis(_turn[mini(roundi(OPEN / STEP), _turn.size() - 1)]) * tumble, at)


func _burning(t: float) -> bool:
	return t >= start + IGNITE and t < start + IGNITE + BURN


func seek(t: float, night := 0.0) -> void:
	visible = t >= start + IGNITE
	if not visible:
		return
	var free := t >= start + OPEN
	pilot.transform = pose(t)
	seated.visible = not free
	hanging.visible = free
	parachute.visible = free
	seat.transform = _seat_pose(t)
	seat.visible = seat.position.y > _seat_floor
	_flame.visible = _burning(t)
	_flame.scale.y = 1 + .25 * sin(t * 190)
	if free:
		var fallen := smoothstep(0, COLLAPSE, t - landed) if t > landed else 0.0
		parachute.set_instance_shader_parameter("opening", opening(t) * (1 - .55 * fallen))
		parachute.set_instance_shader_parameter("clock", fposmod(t, 1000))
		# Without a load it sinks downwind, onto the ground.
		var axis := Vector3.UP.cross(_drift)
		parachute.basis = pilot.basis.inverse() * Basis(axis, 1.42 * fallen) * pilot.basis
	_smoke.begin(night)
	if t < start + IGNITE + BURN + Wake.LIFE:
		_smoke.trail(t, func(at: float) -> Vector3: return _seat_pose(at) * Vector3(0, -2, .1),
			func(at: float) -> Vector2: return Vector2(.28, 0) if _burning(at) else Vector2.ZERO)
	_smoke.finish()
