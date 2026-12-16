extends RefCounted
## Record at the fixed physics tick. Playback owns a separate visual pose;
## the live aircraft, input state and collision simulation never rewind.
const SECONDS := 20
var photo := false
var replay := false
var tracking := false
var shutter := 0
var lens := 50.0
var orbit := Vector2(0.61,0.31)
var proxy := preload("res://flight/motion.gd").new()
var history: Array[Vector4] = []
var attitudes: Array[Vector4] = []
var cursor := 0
var play_time := 0.0
var shot_age := 0.0
var anchor := Vector3.ZERO
var take := 0
var hint := ""
var hint_time := 0.0
var tick_rate := Engine.physics_ticks_per_second

func reset() -> void:
	history.clear()
	attitudes.clear()
	cursor = 0
	tracking = false
	photo = false
	shutter = 0
	replay = false
	shot_age = 0
	hint_time = 0

func record(plane: RefCounted) -> void:
	var p: Vector3 = plane.position
	var sample := Vector4(p.x,p.y,p.z,plane.speed)
	var angles := Vector4(plane.pitch,plane.yaw,plane.roll,plane.throttle)
	if history.size() < SECONDS*tick_rate:
		history.append(sample)
		attitudes.append(angles)
	else:
		history[cursor] = sample
		attitudes[cursor] = angles
		cursor = (cursor+1) % history.size()

func toggle_replay() -> void:
	if not replay and history.size() < 2:
		notice("Fly a little farther to record a replay")
		return
	replay = not replay
	tracking = false
	shot_age = 0
	play_time = 0
	if replay:
		_playback()

func notice(message: String) -> void:
	hint = message
	hint_time = 3

func _playback() -> void:
	var sample := play_time*tick_rate
	var i := (cursor+floori(sample)) % history.size()
	var j := (i+1) % history.size()
	var pose := history[i].lerp(history[j],fposmod(sample,1))
	var angles := attitudes[i].lerp(attitudes[j],fposmod(sample,1))
	proxy.position = Vector3(pose.x,pose.y,pose.z)
	proxy.speed = pose.w
	proxy.pitch = angles.x
	proxy.yaw = angles.y
	proxy.roll = angles.z
	proxy.throttle = angles.w

func advance(dt: float) -> void:
	hint_time -= dt
	if not replay:
		return
	play_time += dt
	if play_time*tick_rate >= history.size()-1:
		replay = false
		shot_age = 0
	else:
		_playback()

func frame(camera: Camera3D, plane: RefCounted, bay: Node3D, dt: float) -> void:
	camera.near = 0.18
	var focus: Vector3 = plane.position
	if photo:
		var arm := Basis(Vector3.UP,plane.yaw+orbit.x) * Basis(Vector3.RIGHT,-orbit.y)
		camera.position = focus + arm.z * 24
		camera.position.y = maxf(camera.position.y,bay.height_at(camera.position.x,camera.position.z)+1.4)
		camera.fov = rad_to_deg(2*atan(12.0/lens))
		camera.look_at(focus,Vector3.UP)
		return

	var frame_flat := Basis(Vector3.UP,plane.yaw)
	if shot_age <= 0 or shot_age > 4.0:
		take += 1
		var forward: Vector3 = -plane.attitude().z
		var side := 1 if take % 2 == 0 else -1
		anchor = focus + forward * plane.speed * 1.8 + frame_flat.x * 46 * side
		anchor.y += 14 if take % 3 == 0 else -9
		anchor.y = maxf(anchor.y,bay.height_at(anchor.x,anchor.z)+5)
		shot_age = 0
	shot_age += dt
	camera.position = anchor
	var distance := maxf(1,focus.distance_to(anchor))
	camera.fov = clampf(rad_to_deg(2*atan(14.5/distance)),3.0,66.0)
	camera.look_at(focus,Vector3.UP)

# Read back the last fully rendered frame after hiding the overlay.
func expose(screen: Viewport) -> void:
	if shutter == 0:
		return
	shutter -= 1
	if shutter != 0:
		return
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var path := "user://Bay-" + stamp + ".png"
	var i := 1
	while FileAccess.file_exists(path):
		path = "user://Bay-%s-%d.png" % [stamp,i]
		i += 1
	var image := screen.get_texture().get_image()
	if image and image.save_png(path) == OK:
		notice("Saved   /   " + path.get_file())
	else:
		notice("Unable to save photo")
