extends Control
## Mouse Stick holds a screen offset. Mouse Aim holds a world direction.

const MAX_PITCH := deg_to_rad(40.0)
const MAX_BANK := deg_to_rad(58.0)
const TRAVEL := .46
const DEAD_ZONE := .015
var deflection := Vector2.ZERO
var direction := Vector3.ZERO
var pointer: Vector2:
	get:
		var game := get_parent()
		if game.settings.mouse_aim:
			return _aim_point(game)
		return size * (Vector2(.5, .5) + deflection)
var captured := false
var focused := true
var braking := false

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()

func reset() -> void:
	deflection = Vector2.ZERO
	direction = Vector3.ZERO
	braking = false

func accepts(game: Node) -> bool:
	return focused and game.settings.mouse_controls and game.state == game.FLYING \
		and not (game.dragging or game.profile_view or game.benchmark or game.cinema.tracking or game.panel.switches.active or game.panel.reading \
		or game.cinema.photo or game.cinema.replay or game.chart.visible or game.controls.visible \
		or game.settings.visible or game.missions.modal or (game.hangar and game.hangar.visible))

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		focused = false
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		focused = true

func _exit_tree() -> void:
	if captured:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _process(_dt: float) -> void:
	var game := get_parent()
	var active := accepts(game)
	if active and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif captured and not active and not game.dragging:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	captured = active
	visible = active and game.show_hud
	if visible:
		queue_redraw()

func move_pointer(game: Node, delta: Vector2) -> void:
	if size.x <= 0 or size.y <= 0 or delta.is_zero_approx():
		return
	var offset: Vector2 = delta * game.settings.mouse_sensitivity
	if not game.settings.mouse_aim:
		deflection = (deflection + offset / size).clampf(-TRAVEL, TRAVEL)
		return
	# Don't pull an off-screen aim into a sideways free-look camera: turn it by as much
	# as the same movement would on screen.
	var point := pointer
	var ray: Vector3
	var turn := Vector2.ZERO
	if Rect2(Vector2.ZERO, size).has_point(point):
		ray = game.camera.project_ray_normal((point + offset).clamp(size * .04, size * .96))
	else:
		ray = direction if direction != Vector3.ZERO else _ahead(game.plane)
		turn = offset * deg_to_rad(game.camera.fov) / size.y
	var pitch := clampf(asin(clampf(ray.y, -1, 1)) - turn.y, -MAX_PITCH, MAX_PITCH)
	direction = -Basis.from_euler(Vector3(pitch, atan2(-ray.x, -ray.z) - turn.x, 0)).z

# With real forces a jet does not fly where its nose points.
func _ahead(plane: RefCounted) -> Vector3:
	return plane.path() if plane.aero else -plane.attitude().z

func _aim_point(game: Node) -> Vector2:
	var camera: Camera3D = game.camera
	var ray: Vector3 = direction if direction != Vector3.ZERO else _ahead(game.plane)
	if ray.dot(-camera.global_basis.z) <= 0:
		return Vector2.INF
	return camera.unproject_position(camera.global_position + ray * 1000.0)

func _follow_direction(game: Node) -> Vector3:
	var plane = game.plane
	if direction == Vector3.ZERO:
		if game.runway.assist or game.deck.assist or plane.launched:
			return Vector3.ZERO
		direction = _ahead(plane)
	var heading: float = plane.yaw
	if plane.aero:
		var way: Vector3 = plane.path()
		heading = atan2(-way.x, -way.z)
	var error := angle_difference(heading, atan2(-direction.x, -direction.z))
	# Ease out of bank before crossing the desired heading.
	var bank := clampf(2.65 * error - .28 * sin(plane.roll), -MAX_BANK, MAX_BANK)
	var pitch := clampf(asin(clampf(direction.y, -1, 1)), -MAX_PITCH, MAX_PITCH)
	return Vector3(-bank / plane.BANK_LIMIT, pitch / plane.PITCH_LIMIT, 0)

func _axis(value: float, dead_zone: float) -> float:
	# Independent dead zones allow a level turn even slightly off the centerline.
	return signf(value) * maxf(0, absf(value) - dead_zone) / (TRAVEL - dead_zone)

func steer(game: Node, manual: Vector3, throttle: float) -> Vector3:
	var plane = game.plane
	var deck = game.deck
	var slow_down := throttle < 0 and not braking
	braking = throttle < 0
	# Both glide assists need a neutral stick. A fresh mouse movement
	# takes control back, just as a deliberate keyboard input would.
	var p: Vector3 = plane.position
	var approach: bool = slow_down and (deck.nearby(p) or (p.y < 240 and game.runway.near_field(p)))
	if manual != Vector3.ZERO or approach or deck.restrained or deck.launching or deck.arresting or deck.landed:
		deflection = Vector2.ZERO
		direction = Vector3.ZERO
		return manual
	if game.settings.mouse_aim:
		return _follow_direction(game)
	if deflection == Vector2.ZERO or size.x <= 0 or size.y <= 0:
		return Vector3.ZERO
	var neutral := minf(size.x, size.y) * DEAD_ZONE
	var bank := _axis(deflection.x, neutral / size.x) * MAX_BANK
	var pitch := _axis(-deflection.y, neutral / size.y) * MAX_PITCH
	return Vector3(bank / plane.BANK_LIMIT, pitch / plane.PITCH_LIMIT, 0)

func _draw() -> void:
	var point := pointer
	if not point.is_finite():
		return
	point = point.clamp(size * .02, size * .98)
	var factor := clampf(size.y / 900, .85, 1.65)
	var ink := Color(.02,.04,.06,.82)
	draw_arc(point, 10 * factor, 0, TAU, 48, ink, 4 * factor, true)
	draw_arc(point, 10 * factor, 0, TAU, 48, Color.WHITE, 2 * factor, true)
