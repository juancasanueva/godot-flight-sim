extends RefCounted
## A floor-level camera for Hangar 07. X/Z metres, with Y fixed above the slab.

const EYE := -2.0 + 1.66
const SPEED := 2.25
const LIMIT := Vector2(10.3, 20.5) # Inside the tug and scissor-lift lanes.
var active := false
var keys := {}
var point: Vector2
var yaw: float
var pitch: float
var obstacles: Array[Rect2] = []
var ladder: Rect2


func enter(trim: Node3D) -> void:
	active = true
	keys.clear()
	var jet := trim.get_parent().get_parent()
	var body: MeshInstance3D = jet.get_node(trim.airframe + "Body" if trim.local_body else "jet")
	var hull := body.get_aabb()
	var cockpit: float = trim.helmet.global_position.z
	point = Vector2(-6, cockpit - 5)
	yaw = atan2(point.x, point.y - cockpit - 1.25)
	pitch = .09
	# Keep the aisle under high wings open. Protect the fuselage, wheels
	# and the two fixed staff positions without colliders on the live jet.
	var width := 1.15 if not trim.twin else 1.85
	obstacles = [
		Rect2(-.92, hull.position.z - .3, 1.84, hull.size.z + .6),
		Rect2(-width, cockpit + 1.35, 2 * width, hull.end.z - cockpit - 1.35),
		Rect2(-6.95, 3.35, 1.1, 1.1),
		Rect2(4.45, -4.65, 1.1, 1.1),
	]
	for leg in trim.gear.get_children():
		var wheel: Vector3 = leg.wheel.global_position
		obstacles.append(Rect2(wheel.x - .59, wheel.z - .91, 1.18, 1.82))
	ladder = Rect2(-2.75, cockpit - .65, 2.15, 1.3)


func handle(event: InputEvent) -> bool:
	if event is InputEventMouseMotion and event.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT):
		yaw -= event.relative.x * .004
		pitch = clampf(pitch - event.relative.y * .004, -1.42, 1.42)
		return true
	if event is InputEventKey:
		var code: Key = event.physical_keycode if event.physical_keycode else event.keycode
		if code in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_SHIFT]:
			if event.pressed:
				keys[code] = true
			else:
				keys.erase(code)
			return true
	return false


func _clear(p: Vector2, serviced: bool, mechanic: Vector2) -> bool:
	for area in obstacles:
		if area.has_point(p):
			return false
	# A returning ladder or rolling mechanic can enter a stationary walker’s
	# space. Block entry, but always let the walker step back out.
	if serviced and ladder.has_point(p) and not ladder.has_point(point):
		return false
	if p.distance_squared_to(mechanic) < .81 and point.distance_squared_to(mechanic) >= .81:
		return false
	return true


func advance(camera: Camera3D, dt: float, serviced: bool, mechanic: Vector2) -> void:
	var move := Vector2(int(keys.has(KEY_D)) - int(keys.has(KEY_A)),
		int(keys.has(KEY_S)) - int(keys.has(KEY_W)))
	if not move.is_zero_approx():
		move = move.normalized().rotated(-yaw) * SPEED * (2 if keys.has(KEY_SHIFT) else 1) * dt
		# Slide against obstacles and never jump a wheel on a long frame.
		var steps := ceili(move.length() / .15)
		for i in steps:
			var goal := (point + move / steps).clamp(-LIMIT, LIMIT)
			if _clear(Vector2(goal.x, point.y), serviced, mechanic):
				point.x = goal.x
			if _clear(Vector2(point.x, goal.y), serviced, mechanic):
				point.y = goal.y
	camera.position = Vector3(point.x, EYE, point.y)
	camera.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	camera.fov = 66
