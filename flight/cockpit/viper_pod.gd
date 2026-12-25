extends Node
## A second camera for the TGP page: it holds the locked target, the next waypoint or a
## point on the ground, and rides the player's missile until the hit. It renders only
## while a display shows it, without sky, fog or reflections.
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const CABIN := 1 << 18 # The cockpit's own layer, as in optics.gd.
const EYE := Vector3(.9, -1.7, -3.5) # The pod under the intake.
const NOSE := Vector3(0, -.4, -9) # Ahead of the airframe, for the camera along the nose.
const SPAN := 16.0 # Metres across a fighter.
const SKY := Color(.80, .82, .84) # Cold sky is bright, so that a hot jet stands out dark.
const HOLD := .9 # Seconds of lost picture after a hit.
enum { IDLE, TARGET, STEER, GROUND, MISSILE, LOST, AHEAD }

var view := SubViewport.new()
var lens := Camera3D.new()
var mode := IDLE
var focus := Vector3.ZERO
var bearing := 0.0 # From the nose, clockwise.
var part := 1.0 # Share of the picture under the symbols; the lens opens for the rest.
var _shot: RefCounted
var _lost := -INF
var _held := false # `focus` is a point on the ground that is still in front.


func _ready() -> void:
	view.name = "Pod"
	view.size = Vector2i(448, 448)
	view.gui_disable_input = true
	view.positional_shadow_atlas_size = 0
	view.mesh_lod_threshold = 3
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(view)
	var plain := Environment.new()
	plain.background_mode = Environment.BG_COLOR
	plain.background_color = SKY
	plain.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	plain.ambient_light_color = Color.WHITE
	plain.ambient_light_energy = .55
	lens.environment = plain
	lens.cull_mask &= ~CABIN
	lens.near = 1
	view.add_child(lens)


func suspend() -> void:
	mode = IDLE
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED


func sees() -> bool:
	return mode not in [IDLE, LOST]


## True while a missile of the player flies, and for a moment after it.
func riding(see: Picture) -> bool:
	return see.shot != null or (_shot != null and see.now >= _shot.end and see.now - _shot.end < HOLD)


func follow(see: Picture, ground: Callable) -> void:
	if see.shot:
		_shot = see.shot
	elif not riding(see):
		_shot = null
	if _shot:
		if _shot.resolved:
			mode = LOST
			view.render_target_update_mode = SubViewport.UPDATE_DISABLED
			return
		_ride(see)
	else:
		_point(see, ground)
	if DisplayServer.get_name() != "headless":
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS


## A fixed camera along the nose, as wide as the head-up display.
func look_ahead(see: Picture, across: float) -> void:
	mode = AHEAD
	_held = false
	lens.transform = Transform3D(see.frame, see.position + see.frame * NOSE)
	lens.fov = across
	lens.far = 24000
	if DisplayServer.get_name() != "headless":
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _ride(see: Picture) -> void:
	mode = MISSILE
	var t: float = maxf(see.now, _shot.start)
	var at: Vector3 = _shot.point(t)
	var ahead: Vector3 = _shot.point(t + .05) - at
	focus = _shot.destination(t)
	var way := focus - at
	if way.length() < 1:
		way = ahead if ahead.length() > .01 else -see.frame.z
	# In front of the nose, so its own body stays out of the picture.
	_aim(at + way.normalized() * 6, focus, clampf(rad_to_deg(2 * atan(45 / way.length())), 4, 40), see)


func _point(see: Picture, ground: Callable) -> void:
	var eye := see.position + see.frame * EYE
	if see.target:
		mode = TARGET
		focus = see.target.place
		_held = false
		_aim(eye, focus, clampf(rad_to_deg(2 * atan(SPAN * 1.15 / maxf(eye.distance_to(focus), 1))), .9, 24), see)
		return
	if not see.nav.route.is_empty():
		mode = STEER
		var next := see.nav.route[0]
		focus = Vector3(next.x, maxf(0, ground.call(next.x, next.y)) + 15, next.y)
		_held = false
	else:
		mode = GROUND
		var away := focus - eye
		if not _held or away.length() > 9000 or away.normalized().dot(-see.frame.z) < -.2:
			var ahead := -see.frame.z
			ahead.y = 0
			var spot := see.position + ahead.normalized() * clampf(see.position.y * 3.2, 1500, 6500)
			focus = Vector3(spot.x, maxf(0, ground.call(spot.x, spot.z)) + 10, spot.z)
			_held = true
	_aim(eye, focus, clampf(rad_to_deg(2 * atan(160 / maxf(eye.distance_to(focus), 1))), 3, 24), see)


func _aim(eye: Vector3, at: Vector3, fov: float, see: Picture) -> void:
	var way := (at - eye).normalized()
	if way.length() < .5:
		return
	lens.look_at_from_position(eye, eye + way * 100, Vector3.UP if absf(way.y) < .985 else see.frame.y)
	lens.fov = rad_to_deg(2 * atan(tan(deg_to_rad(fov) * .5) / part))
	lens.far = clampf(eye.distance_to(at) * 1.8, 4000, 24000)
	bearing = wrapf(atan2(way.x, -way.z) - see.heading, -PI, PI)


## Share of the symbols' area that the target fills.
func size_of_target() -> float:
	return SPAN / (2 * maxf(lens.position.distance_to(focus), 1) * tan(deg_to_rad(lens.fov) * .5) * part)
