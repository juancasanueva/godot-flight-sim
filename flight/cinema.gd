extends RefCounted
## Record at the fixed physics tick. Playback owns a separate visual pose;
## the live aircraft, input state and collision simulation never rewind.
const SECONDS := 20
const Exposure := preload("res://flight/director/exposure.gd")
const Highlights := preload("res://flight/director/highlights.gd")
var frames: Array[Exposure] = []
var live: Exposure
var edit: Highlights
var current: Exposure
var escort_poses: Array[Transform3D] = []
var photo := false
var replay := false
var tracking := false
var shutter := 0
const Movie := preload("res://flight/director/movie.gd")
var movie: Movie
var bookmark: Dictionary
var warming := 0
var lens := 50.0
var orbit := Vector2(0.61,0.31)
var proxy := preload("res://flight/motion.gd").new()
var history: Array[Vector4] = []
var attitudes: Array[Vector4] = []
var cursor := 0
var play_time := 0.0
var gun_time := 0.0
var shot_age := 0.0
var anchor := Vector3.ZERO
var take := 0
var hint := ""
var hint_time := 0.0
var tick_rate := Engine.physics_ticks_per_second
var paused := false
var scrubbing := false
var rate := 1.0
var drone := false
var station := 0
var dof := 0
var capture_scale := 1
var target: SubViewport

func clear_recording() -> void:
	take = 0
	history.clear()
	frames.clear()
	edit = null
	live = null
	current = null
	escort_poses.clear()
	attitudes.clear()
	cursor = 0

func reset() -> void:
	clear_recording()
	tracking = false
	photo = false
	cancel_capture()
	drone = false
	station = 0
	scrubbing = false
	paused = false
	rate = 1.0
	replay = false
	shot_age = 0
	hint_time = 0

func record(plane: RefCounted, scene: Node = null) -> void:
	var frame := Exposure.new(scene) if scene else null
	var p: Vector3 = plane.position
	var sample := Vector4(p.x,p.y,p.z,plane.speed)
	var angles := Vector4(plane.pitch,plane.yaw,plane.roll,plane.throttle)
	if history.size() < SECONDS*tick_rate:
		frames.append(frame)
		history.append(sample)
		attitudes.append(angles)
	else:
		frames[cursor] = frame
		history[cursor] = sample
		attitudes[cursor] = angles
		cursor = (cursor+1) % history.size()

func enter(scene: Node, highlights: bool) -> void:
	toggle_replay()
	if not replay:
		return
	live = Exposure.new(scene)
	for node in [scene.weather,scene.airport,scene.harbor,scene.coast]:
		node.set_process(false)
	if highlights:
		var montage := Highlights.new()
		montage.edit(self)
		edit = montage
		rate = 0.5
		_playback()

func leave(scene: Node) -> void:
	if movie:
		end_movie(scene.get_window())
	replay = false
	edit = null
	if live:
		live.apply(scene,true)
		live = null
		for node in [scene.weather,scene.airport,scene.harbor,scene.coast]:
			node.set_process(true)

func toggle_replay() -> void:
	if not replay and history.size() < 2:
		notice("Fly a little farther to record a replay")
		return
	replay = not replay
	tracking = false
	station = 0
	scrubbing = false
	paused = false
	rate = 1.0
	shot_age = 0
	play_time = 0
	if replay:
		_playback()

func notice(message: String) -> void:
	hint = message
	hint_time = 3

func duration() -> float:
	return edit.length if edit else maxf(0,history.size()-1)/tick_rate

func seek(seconds: float) -> void:
	if not replay:
		return
	play_time = clampf(seconds,0,duration())
	paused = true
	shot_age = 0
	_playback()

func playback_key(key: Key) -> void:
	match key:
		KEY_LEFT: seek(play_time-1)
		KEY_RIGHT: seek(play_time+1)
		KEY_HOME: seek(0)
		KEY_END: seek(duration())
		KEY_DOWN: rate = maxf(0.25,rate*0.5)
		KEY_UP: rate = minf(1,rate*2)
		KEY_ENTER:
			if play_time >= duration():
				seek(0)
			paused = not paused

func timeline(size: Vector2) -> Rect2:
	var width := minf(760,size.x*0.78)
	return Rect2((size.x-width)*0.5,size.y-84,width,6)

func scrub(event: InputEvent, size: Vector2) -> bool:
	var bar := timeline(size)
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if not event.pressed:
			scrubbing = false
			return false
		scrubbing = bar.grow(12).has_point(event.position)
	elif not event is InputEventMouseMotion:
		return false
	if scrubbing:
		seek((event.position.x-bar.position.x)/bar.size.x*duration())
	return scrubbing

func _playback() -> void:
	var sample := (edit.original_time(play_time) if edit else play_time)*tick_rate
	var i := (cursor+floori(sample)) % history.size()
	current = frames[i]
	if current:
		gun_time = current.gun_time + fposmod(sample,1)/tick_rate
	var j := (i+1) % history.size()
	# Match the leader's sub-tick motion without blending across a join
	# or dismissal. Never write interpolated positions into the recording.
	escort_poses.clear()
	if current and not current.escorts.is_empty():
		var next := frames[j]
		for slot in current.escorts.size():
			var escort := current.escorts[slot]
			if next and slot < next.escorts.size():
				escort = escort.interpolate_with(next.escorts[slot], fposmod(sample,1))
			escort_poses.append(escort)
	var pose := history[i].lerp(history[j],fposmod(sample,1))
	var a := attitudes[i]
	var b := attitudes[j]
	var from := Basis.from_euler(Vector3(a.x, a.y, a.z))
	var to := Basis.from_euler(Vector3(b.x, b.y, b.z))
	proxy.position = Vector3(pose.x,pose.y,pose.z)
	proxy.speed = pose.w
	proxy.set_attitude(from.slerp(to, fposmod(sample,1)))
	proxy.throttle = lerpf(a.w, b.w, fposmod(sample,1))

func advance(dt: float) -> void:
	hint_time -= dt
	if not replay or paused:
		return
	play_time += dt*rate
	if play_time >= duration():
		replay = false
		shot_age = 0
	else:
		_playback()

func drag(camera: Camera3D, delta: Vector2) -> void:
	if drone:
		camera.rotation.y -= delta.x*0.004
		camera.rotation.x = clampf(camera.rotation.x-delta.y*0.004,-1.55,1.55)
	else:
		orbit.x -= delta.x*0.006
		orbit.y = clampf(orbit.y+delta.y*0.005,-1.35,1.35)

func drive(camera: Camera3D, bay: Node3D, input: Vector3, fast: bool, dt: float, bounds := Rect2(-9900,-16000,36400,50900), top := 6500.0) -> void:
	var motion := camera.basis.x*input.x + Vector3.UP*input.y + camera.basis.z*input.z
	var p := camera.position + motion.normalized()*(150.0 if fast else 24.0)*dt
	if not bay.stream:
		p.x = clampf(p.x,bounds.position.x,bounds.end.x)
		p.z = clampf(p.z,bounds.position.y,bounds.end.y)
	p.y = clampf(p.y,bay.height_at(p.x,p.z)+1.4,top)
	camera.position = p

var spots: Array = []

func toggle_spot(focus: Vector3, bay: Node3D) -> void:
	station = (station+1)%3
	tracking = station != 0
	shot_age = 0
	if not tracking:
		return
	# Select the local pair once. The tripod must not jump to another site
	# when the aircraft crosses a district boundary.
	var site := Vector2(-780,-1440) if station == 1 else Vector2(350,1500)
	var floor_m := 0.0
	if not spots.is_empty():
		var pair: Array = spots[0]
		var point := Vector2(focus.x,focus.z)
		for next in spots:
			if point.distance_squared_to(next[0]) < point.distance_squared_to(pair[0]):
				pair = next
		site = pair[station - 1]
	elif focus.z > 15000:
		site = Vector2(10490,22780) if station == 1 else Vector2(8160,21700)
		floor_m = preload("res://scenery/airport/field.gd").PAVEMENT
	elif focus.x > 4500:
		site = Vector2(6710,1780) if station == 1 else Vector2(7200,2990)
	anchor = Vector3(site.x,maxf(floor_m,bay.height_at(site.x,site.y))+2.2,site.y)

func focus_lens(camera: Camera3D, distance := 0.0) -> void:
	var eye := camera.attributes as CameraAttributesPractical
	if not eye:
		return
	var enabled := distance > 0 and dof > 0
	if not enabled and not (eye.dof_blur_near_enabled or eye.dof_blur_far_enabled):
		return
	eye.dof_blur_near_enabled = enabled
	eye.dof_blur_far_enabled = enabled
	if enabled:
		var depth := maxf(9.0,distance*(0.14 if dof == 1 else 0.045))
		eye.dof_blur_near_distance = maxf(0.1,distance-depth)
		eye.dof_blur_far_distance = distance+depth
		eye.dof_blur_near_transition = depth*2
		eye.dof_blur_far_transition = depth*4
		eye.dof_blur_amount = 0.055 if dof == 1 else 0.14

func frame(camera: Camera3D, plane: RefCounted, bay: Node3D, dt: float) -> void:
	camera.near = 0.18
	var focus: Vector3 = plane.position
	if photo:
		camera.fov = rad_to_deg(2*atan(12.0/lens))
		if drone:
			focus_lens(camera,camera.position.distance_to(focus))
			return
		var arm := Basis(Vector3.UP,plane.yaw+orbit.x) * Basis(Vector3.RIGHT,-orbit.y)
		camera.position = focus + arm.z * 24
		camera.position.y = maxf(camera.position.y,bay.height_at(camera.position.x,camera.position.z)+1.4)
		camera.look_at(focus,Vector3.UP)
		focus_lens(camera,camera.position.distance_to(focus))
		return

	if replay and edit:
		edit.track(camera,plane,bay,play_time)
		focus_lens(camera,camera.position.distance_to(focus))
		return
	var frame_flat := Basis(Vector3.UP,plane.yaw)
	if station == 0 and (shot_age <= 0 or shot_age > 4.0):
		take += 1
		var forward: Vector3 = -plane.attitude().z
		var side := 1 if take % 2 == 0 else -1
		anchor = focus + forward * plane.speed * 1.8 + frame_flat.x * 46 * side
		anchor.y += 14 if take % 3 == 0 else -9
		anchor.y = maxf(anchor.y,bay.height_at(anchor.x,anchor.z)+5)
		# A paused seek still needs exactly one camera cut.
		shot_age = 1.0/tick_rate if replay and (paused or movie) else 0.0
	if not replay or not paused:
		shot_age += dt*rate if replay else dt
	camera.position = anchor
	if not station and not replay and take % 3 != 1:
		# Film from a moving rig instead of zooming the entire sequence
		# from stationary points. Time is relative to each cut.
		var t := smoothstep(0,4,shot_age)
		var wing := Vector3(19-5*t,4+4*t,-12+26*t)
		var rise := Vector3(-13+19*t,3+19*t,15-11*t)
		camera.position = focus + frame_flat * (wing if take%3 == 2 else rise)
		camera.position.y = maxf(camera.position.y,bay.height_at(camera.position.x,camera.position.z)+3)
		camera.look_at(focus,Vector3.UP)
		camera.fov = 39 if take%3 == 2 else 43
		focus_lens(camera,camera.position.distance_to(focus))
		return
	var distance := maxf(1,focus.distance_to(anchor))
	if station:
		# Exclude vegetation at the tripod from the narrow telephoto view.
		camera.near = clampf(distance*0.16,0.18,320.0)
	camera.fov = clampf(rad_to_deg(2*atan(14.5/distance)),0.54 if station else 3.0,66.0)
	camera.look_at(focus,Vector3.UP)
	focus_lens(camera,distance)

func export_movie(screen: Viewport) -> void:
	if not replay or movie:
		return
	if DisplayServer.get_name() == "headless":
		notice("Movie export needs a display")
		return
	var clip := Movie.new()
	if not clip.begin(screen.get_texture().get_size(),ceili(duration()*Movie.FPS/rate)):
		clip.discard()
		notice("Unable to start movie export")
		return
	var window := screen.get_window()
	bookmark = {time=play_time, paused=paused, age=shot_age, anchor=anchor, take=take, title=window.title}
	movie = clip
	warming = 3
	scrubbing = false
	paused = false
	shot_age = 0
	take = 0
	play_time = 0
	_playback()
	window.title = "Exporting replay   /   0%   •   Esc to cancel"

# Capture the previous completed render. Drive the next pose by output
# frame number, not wall time: a slow encoder must never skip a shot.
func render_movie(screen: Viewport) -> float:
	if warming > 0:
		warming -= 1
		return 0.0
	var window := screen.get_window()
	if not movie.append(screen.get_texture().get_image()):
		end_movie(window,"Movie export failed — check window size and disk space")
		return 0.0
	var count := movie.index.size()
	if count == movie.frames:
		var message := "Saved   /   "+movie.path.get_file() if movie.finish() else "Unable to save movie"
		end_movie(window,message)
		return 0.0
	window.title = "Exporting replay   /   %d%%   •   Esc to cancel" % floori(100.0*count/movie.frames)
	play_time = count*rate/Movie.FPS
	_playback()
	return 1.0/Movie.FPS

func end_movie(window: Window, message := "Movie export cancelled") -> void:
	if not movie:
		return
	movie.discard()
	movie = null
	window.title = bookmark.title
	play_time = bookmark.time
	paused = bookmark.paused
	shot_age = bookmark.age
	anchor = bookmark.anchor
	take = bookmark.take
	_playback()
	notice(message)

func cancel_capture() -> void:
	shutter = 0
	if is_instance_valid(target):
		target.queue_free()
	target = null

func snap(screen: Viewport, camera: Camera3D) -> void:
	if shutter != 0:
		return
	shutter = 2
	if capture_scale != 2:
		return
	# A fresh full-scale render, not a resampled copy of the HUD viewport.
	var pixels := screen.get_texture().get_size()*2
	if pixels.x*pixels.y > 34000000 or maxf(pixels.x,pixels.y) > 16384:
		notice("Photo too large for 2× capture")
		cancel_capture()
		return
	target = SubViewport.new()
	target.size = Vector2i(pixels)
	target.world_3d = screen.world_3d
	target.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	target.use_taa = screen.use_taa
	target.msaa_3d = screen.msaa_3d
	screen.add_child(target)
	var lens_camera := Camera3D.new()
	lens_camera.transform = camera.global_transform
	lens_camera.set_perspective(camera.fov,camera.near,camera.far)
	lens_camera.keep_aspect = camera.keep_aspect
	lens_camera.cull_mask = camera.cull_mask
	lens_camera.attributes = camera.attributes
	lens_camera.environment = camera.environment
	target.add_child(lens_camera)
	shutter = 4

# Read back the last fully rendered frame after hiding the overlay.
func expose(screen: Viewport) -> void:
	if shutter == 0:
		return
	shutter -= 1
	if shutter != 0:
		return
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var path := "user://Skyline-" + stamp + ".png"
	var i := 1
	while FileAccess.file_exists(path):
		path = "user://Skyline-%s-%d.png" % [stamp,i]
		i += 1
	var source := target if target else screen
	var image := source.get_texture().get_image()
	cancel_capture()
	if image and image.save_png(path) == OK:
		notice("Saved   /   " + path.get_file())
	else:
		notice("Unable to save photo")
