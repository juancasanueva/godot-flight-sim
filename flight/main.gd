extends Node3D

enum { READY, FLYING, PAUSED, CRASH, LIMIT }
const STARTS := [
	[Vector3(-1640, 310, -250), 99.0, "Golden Gate"],
	[Vector3(8900, 430, 1770), 213.0, "Downtown"],
	[Vector3(3640, 550, -1200), 286.0, "Pacific approach"],
]
const SUN_ANGLES := [9.0, 47.0, 6.0]
var plane := preload("res://flight/motion.gd").new()
var obstacles := preload("res://flight/obstacles.gd").new()
var bay := preload("res://scenery/bay.gd").new()
var weather := preload("res://sky/weather.gd").new()
var jet := preload("res://models/jet.glb").instantiate()
var bridge := preload("res://models/gate.glb").instantiate()
var camera := Camera3D.new()
var hud := preload("res://flight/hud.gd").new()
var effects := preload("res://flight/effects.gd").new()
var state := READY
var route := 0
var sun_preset := 0
var view := 0
var orbit := Vector2.ZERO
var clock := 0.0
var dragging := false
var camera_yaw := 0.0
var camera_pitch := 0.0
var camera_bank := 0.0
var clearance := 0.0

func _ready() -> void:
	add_child(weather)
	add_child(bay)
	obstacles.build(bay)
	bridge.rotation.y = 0.10
	add_child(bridge)
	add_child(jet)
	jet.add_child(effects)
	camera.far = 60000
	camera.near = 0.25
	add_child(camera)
	add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	start(0)

func start(index: int, mode := READY) -> void:
	route = index
	state = mode
	plane.spawn(STARTS[index][0], STARTS[index][1])
	camera_yaw = plane.yaw
	camera_pitch = 0
	camera_bank = 0
	orbit = Vector2.ZERO
	clock = 0
	view = 0
	place_jet()
	move_camera(0)

func toggle() -> void:
	match state:
		READY, PAUSED: state = FLYING
		FLYING: state = PAUSED
		_: start(route, FLYING)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT:
			dragging = event.pressed
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if dragging else Input.MOUSE_MODE_VISIBLE
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed and state != FLYING:
			if hud.fly_rect.has_point(hud.get_local_mouse_position()):
				toggle()
	if event is InputEventMouseMotion and dragging:
		orbit.x -= event.relative.x * 0.005
		orbit.y = clampf(orbit.y + event.relative.y * 0.004, -0.65, 1.15)
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	match event.keycode:
		KEY_SPACE, KEY_ENTER, KEY_ESCAPE: toggle()
		KEY_R: start(route, FLYING)
		KEY_1, KEY_2, KEY_3: start(event.keycode - KEY_1, FLYING if state == FLYING else READY)
		KEY_C:
			view = (view + 1) % 3
			orbit = Vector2.ZERO
			move_camera(0)
		KEY_H: hud.visible = not hud.visible
		KEY_T:
			sun_preset = (sun_preset + 1) % SUN_ANGLES.size()
			weather.set_sun(SUN_ANGLES[sun_preset], sun_preset == 0)
		KEY_F11:
			var win := get_window()
			win.mode = Window.MODE_WINDOWED if win.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		KEY_W, KEY_S, KEY_A, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT:
			if state == READY:
				toggle()

func held(key: Key) -> float:
	return float(Input.is_physical_key_pressed(key))

func _physics_process(dt: float) -> void:
	if state != FLYING:
		return
	var stick := Vector3(
		maxf(held(KEY_D),held(KEY_RIGHT)) - maxf(held(KEY_A),held(KEY_LEFT)),
		held(KEY_DOWN) - held(KEY_UP), held(KEY_E) - held(KEY_Q))
	plane.step(dt, stick, held(KEY_W) - held(KEY_S))
	place_jet()
	var p := plane.position
	if clearance < 2.0 or obstacles.contact(p, bridge):
		state = CRASH
	elif p.x < -9900 or p.x > 21000 or p.z < -16000 or p.z > 16000 or p.y > 5800:
		state = LIMIT

func place_jet() -> void:
	var p := plane.position
	jet.transform = Transform3D(plane.attitude(), p)
	clearance = p.y - maxf(0, bay.height_at(p.x, p.z))

func _process(dt: float) -> void:
	clock += dt
	move_camera(dt)
	effects.update(plane.throttle, state == FLYING)
	hud.queue_redraw()

func move_camera(dt: float) -> void:
	var lag := 1.0 - exp(-dt * 5.0)
	camera_yaw = lerp_angle(camera_yaw, plane.yaw, lag)
	camera_pitch = lerpf(camera_pitch, plane.pitch, lag)
	camera_bank = lerpf(camera_bank, plane.roll * 0.27, lag)
	if not dragging:
		orbit = orbit.lerp(Vector2.ZERO, lag)
	var showcase := state == READY
	var turn := orbit.x
	if showcase:
		turn += -0.143 + 0.07 * sin(clock * 0.16)
	var frame := Basis.from_euler(Vector3(camera_pitch, camera_yaw, camera_bank))
	var offset := Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, -orbit.y)
	var behind := Vector3(0, 5.6, 20.0) if view == 0 else Vector3(0, 8, 29)
	if showcase:
		behind = Vector3(0, 6.0, 18.5)
	var aspect := get_viewport().get_visible_rect().size.aspect()
	camera.fov = clampf(47.0 / minf(aspect / 1.45, 1.0), 47, 94)
	jet.visible = view != 2 or showcase
	if not jet.visible:
		camera.transform = Transform3D(plane.attitude(0.65) * offset, plane.position)
		return
	camera.position = plane.position + frame * offset * behind
	var focus := plane.position + frame * offset * Vector3(0, 1.65, 0)
	camera.look_at(focus, frame.y)
