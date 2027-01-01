extends Node3D
## Physical switch rail and a guided, optional SFO start. Cockpit coordinates
## are in metres; hit areas follow the actual keys through lean and resizing.
## The F-16 and the A-10 have no rail: their own levers and knobs do the work, and the start-up
## turns the pilot's head from one to the next.
const LEGENDS := ["BATT", "AVIO", "START", "BRAKE", "RADAR", "RANGE", "FLOOD", "NVG"]
const TIP := Vector3(0, .02, 0) # Where the finger goes, above the base of a lever.
const GREEN := Color("79ffce")
const GOLD := Color("ffcb73")
const DARK := Color("08151ef3")
const SPACING := .062
const SPOOL_TIME := 3.2

const Page := preload("res://flight/cockpit/viper_page.gd")

var active := false
var cold := false
var field_name := "SFO"
var battery := true
var powered := true
var cranking := false
var spool := 1.0
var radar := true
var km := 10
var illumination := 1.0
var goggles := false
var guide := Control.new()
var starter := AudioStreamPlayer.new()
var tick := AudioStreamPlayer.new()
var parts: Array[Node3D] = [] # The switches of the cockpit itself, if it has them.
var keys: Array[MeshInstance3D] = []
var camera: Camera3D
var hovered := -1
var display := -1 # Side of the display under the pointer.
var _pointer := Vector2.INF
var _rested := INF # Seconds since the pointer moved.
var _cue := "" # What the pilot is looking at during the start-up.
var _wait := 0.0
var _borrowed := -1 # Page that the right display showed before the engine page.


func _ready() -> void:
	position = Vector3(0, -.401, -.529)
	rotation.x = -.62
	_block(Vector3.ZERO, Vector3(.523, .107, .03), Color("263340"))
	for i in LEGENDS.size():
		var x := (i - 3.5) * SPACING
		_block(Vector3(x, 0, .016), Vector3(.055,.058,.009), Color("070e14"))
		var cap := _block(Vector3(x, 0, .023), Vector3(.044,.045,.015), Color("3c4957"))
		keys.append(cap)
		var pin := _block(Vector3(0,.012,.008), Vector3(.028,.004,.002), GREEN)
		pin.reparent(cap, false)
		pin.material_override.emission_enabled = true
		pin.material_override.emission = GREEN
	add_child(starter)
	add_child(tick)
	tick.stream = _click()
	tick.volume_db = -9
	add_child(guide)
	guide.mouse_filter = Control.MOUSE_FILTER_IGNORE
	guide.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	guide.draw.connect(_draw_guide)
	guide.hide()
	_refresh()


func _block(at: Vector3, dimensions: Vector3, tint: Color) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	var shape := BoxMesh.new()
	shape.size = dimensions
	part.mesh = shape
	var finish := StandardMaterial3D.new()
	finish.albedo_color = tint
	finish.metallic = .34
	finish.roughness = .46
	part.material_override = finish
	part.position = at
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part


## Use the switches of the cockpit instead of the rail; none brings the rail back.
func fit(real: Array[Node3D]) -> void:
	parts = real
	_borrowed = -1


func _station() -> Node3D:
	return get_parent().dashboard


func on_rail() -> bool:
	return parts.is_empty()


func reset(on_range: bool) -> void:
	active = false
	cold = false
	battery = true
	powered = true
	spool = 1
	cranking = false
	radar = true
	km = 5 if on_range else 10
	goggles = false
	illumination = 1
	starter.stop()
	guide.hide()
	_leave()
	_refresh()


func enter(game: Node, parked: bool) -> void:
	active = true
	hovered = -1
	camera = game.camera
	game.cannon.release()
	game.mouse_aim.reset()
	game.dragging = false
	game.orbit = Vector2.ZERO
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if parked:
		cold = true
		spool = 0
		powered = false
		battery = false
		starter.stream = game.effects.startup
	_cue = ""
	_wait = .9
	if not on_rail():
		if cold:
			get_parent().face_front()
		else:
			get_parent().read_panel()
	_refresh()


# Back to flying: eyes to the front, displays as they were.
func _leave() -> void:
	var pit = get_parent()
	if on_rail() or not pit:
		return
	pit.face_front()
	_restore_page()


# The second display, or the only one.
func _spare_screen():
	var screens: Array = _station().displays.screens
	return screens[mini(1, screens.size() - 1)]


func _restore_page() -> void:
	if _borrowed >= 0:
		_spare_screen().page = _borrowed
		_borrowed = -1


func suspend() -> void:
	guide.hide()
	starter.stream_paused = true


func advance(dt: float) -> void:
	if not active:
		# In flight the names show only while the pointer moves over the controls.
		_rested += dt
		_seek(_pointer if _rested < 3 else Vector2.INF)
	guide.visible = active or hovered >= 0 or display >= 0
	guide.queue_redraw()
	if not active:
		return
	if cranking:
		starter.stream_paused = false
		spool = minf(1, spool + dt / SPOOL_TIME)
		starter.pitch_scale = .52 + .85 * spool
		starter.volume_db = lerpf(-32, -8, spool)
		if spool >= 1:
			cranking = false
			starter.stop()
			_refresh()
	if cold and not on_rail():
		_direct(dt)


# Turn the head to what matters next. Looking around by hand wins until the next step.
func _direct(dt: float) -> void:
	var step := pending()
	var cue: String = LEGENDS[step] if step >= 0 else "ENGINE"
	if step == 2 and _station().displays.screens[0].awake < Page.TEST + .6:
		cue = "DISPLAYS"
	if cue != _cue:
		_wait -= dt
		if _wait > 0:
			return
		_cue = cue
		_wait = .45 # Long enough to see the lever move.
		if cue == "ENGINE":
			var screen = _spare_screen()
			_borrowed = screen.page
			screen.page = screen.engine_page
		if cue in ["DISPLAYS", "ENGINE"]:
			get_parent().read_panel()
		else:
			get_parent().look_at_point(parts[step].position + TIP)


## The switch that the start-up waits for, or -1.
func pending() -> int:
	if not cold or cranking:
		return -1
	return 0 if not battery else (1 if not powered else (2 if spool < 1 else 3))


func states() -> Array:
	return [battery, powered, spool >= 1 or cranking, cold, powered and radar,
		powered, battery and illumination > 0, goggles]


func toggle_nv() -> void:
	if powered:
		goggles = not goggles
		_refresh()


func scale_map() -> void:
	_press(5)


func _press(index: int) -> void:
	var before := [states(), km, illumination]
	match index:
		0 when cold and not powered:
			battery = not battery
		1 when battery and cold and not cranking and spool == 0:
			powered = not powered
			if not powered:
				goggles = false
		2 when powered and cold and not cranking and spool == 0:
			cranking = true
			if starter.stream:
				starter.volume_db = -32
				starter.play()
		3 when cold and spool >= 1:
			cold = false
			active = false
			guide.hide()
			_leave()
		4 when powered:
			radar = not radar
		5 when powered:
			km = 5 if km >= 40 else km * 2
		6 when battery:
			illumination = .38 if illumination == 1 else (0.0 if illumination > 0 else 1.0)
		7:
			toggle_nv()
	if before != [states(), km, illumination] and tick.is_inside_tree():
		tick.play()
	_refresh()


func _refresh() -> void:
	var on := states()
	for i in keys.size():
		keys[i].rotation.x = -.25 if on[i] else .25
		keys[i].get_child(0).visible = on[i]
	guide.queue_redraw()


func center(index: int) -> Vector2:
	if on_rail():
		return camera.unproject_position(keys[index].global_position)
	return camera.unproject_position(_spot(index))


func _spot(index: int) -> Vector3:
	var part := parts[index]
	return part.global_transform * (TIP if part is MeshInstance3D else Vector3.ZERO)


## The pointer moved in flight, or the mouse went back to steering.
func hover(lens: Camera3D, point: Vector2) -> void:
	camera = lens
	_pointer = point
	_rested = 0


## Work the control or display at this point; false when there is none.
func use(lens: Camera3D, point: Vector2) -> bool:
	if on_rail():
		return false
	camera = lens
	var index := _hit(point)
	if index >= 0:
		_press(index)
		return true
	return get_parent().touch(camera, point)


func _seek(point: Vector2) -> void:
	hovered = -1
	display = -1
	if on_rail() or not camera or not point.is_finite():
		return
	hovered = _hit(point)
	if hovered < 0:
		display = _station().touch(camera, point).x


func _hit(point: Vector2) -> int:
	if not on_rail():
		var best := -1
		var nearest := INF
		for i in parts.size():
			var limit: float = parts[i].get_meta("reach", 30.0) * _unit() * get_parent().magnification
			# The first four only matter during the start-up.
			if (cold or i > 3) and not camera.is_position_behind(_spot(i)) and center(i).distance_to(point) < minf(nearest, limit):
				nearest = center(i).distance_to(point)
				best = i
		return best
	var radius := center(0).distance_to(center(1)) * .48
	for i in keys.size():
		if center(i).distance_to(point) < radius:
			return i
	return -1


func handle(game: Node, event: InputEvent) -> void:
	if event is InputEventMouse:
		hovered = _hit(event.position)
		if not on_rail():
			_seek(event.position)
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			if on_rail():
				_press(hovered)
			else:
				use(camera, event.position)
		else:
			return
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE and cold:
			game.start(5)
			return
		if event.keycode in [KEY_ESCAPE, KEY_I] and not cold:
			active = false
			guide.hide()
			_leave()
		elif event.keycode >= KEY_1 and event.keycode <= KEY_8:
			_press(event.keycode - KEY_1)
		elif on_rail() or not get_parent().press(event):
			return
	else:
		return
	game.move_camera(0)


func _label(text: String, at: Vector2, height: int, tint: Color) -> void:
	var font := ThemeDB.fallback_font
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	guide.draw_string(font, at + Vector2(-width * .5, height * .35), text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, tint)


func _unit() -> float:
	return minf(guide.size.x / 1280, guide.size.y / 720)


func _values() -> Array:
	return ["ON" if battery else "OFF", "ON" if powered else "OFF",
		"%d%%" % int(spool*100) if cranking else ("IDLE" if spool == 1 else "OFF"),
		"SET" if cold else "FREE", "ON" if radar else "STBY", "%d km" % km,
		"HI" if illumination == 1 else ("DIM" if illumination > 0 else "OFF"),
		"ON" if goggles else "OFF"]


# Without the rail: one line of help, and a name beside the switch in question.
func _draw_station() -> void:
	var unit := _unit()
	var step := pending()
	var help := "Click a switch, a display, or press 5–8   •   Right drag to look around   •   Esc to fly"
	if cold:
		var action := "%s starting   %d%%" % ["Engine" if _station().engines == 1 else "Engines", int(spool * 100)]
		if not cranking:
			action = "%d of 4   %s" % [step + 1, ["Main power on", "Avionics on", "Start the engine" if _station().engines == 1 else "Start the engines", "Release the parking brake"][step]]
		help = "%s   •   %s   •   Esc to cancel" % [field_name, action]
	if display >= 0:
		var edge: PackedVector2Array = _station().outline(camera, display)
		guide.draw_polyline(edge, Color(GREEN, .8), 1.6 * unit, true)
	if active:
		_draw_help(help, unit)
	if step >= 0 and _cue == LEGENDS[step]:
		_tag(step, "%d   %s" % [step + 1, _station().placards[step]], GOLD)
	if hovered >= 0 and hovered != step:
		_tag(hovered, "%s:  %s" % [_station().placards[hovered], _values()[hovered]], GREEN)


func _draw_help(help: String, unit: float) -> void:
	var size := roundi(15 * unit)
	var width := ThemeDB.fallback_font.get_string_size(help, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + 36 * unit
	var mid := Vector2(guide.size.x * .5, 40 * unit)
	guide.draw_rect(Rect2(mid - Vector2(width * .5, 17 * unit), Vector2(width, 34 * unit)), Color(DARK, .85))
	_label(help, mid, size, GOLD if cold else GREEN)


func _tag(index: int, text: String, tint: Color) -> void:
	var unit := _unit()
	var spot := _spot(index)
	var frame := Rect2(Vector2.ZERO, guide.size).grow(-60 * unit)
	var point := center(index)
	if camera.is_position_behind(spot) or not frame.has_point(point):
		if index == hovered:
			return
		# Out of view: point the way from the edge of the screen.
		var seen := camera.global_transform.affine_inverse() * spot
		var way := Vector2(seen.x, -seen.y).normalized()
		var half := frame.size * .5
		var edge := frame.get_center() + way * minf(half.x / maxf(absf(way.x), .001), half.y / maxf(absf(way.y), .001))
		var side := way.orthogonal() * 11 * unit
		guide.draw_colored_polygon([edge + way * 16 * unit, edge + side, edge - side], tint)
		return
	var ring := (21 + 2 * sin(Time.get_ticks_msec() * .005)) * unit
	guide.draw_arc(point, ring, 0, TAU, 40, tint, 1.6 * unit, true)
	var size := roundi(14 * unit)
	var width := ThemeDB.fallback_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + 18 * unit
	var out := 1.0 if point.x < guide.size.x * .6 else -1.0
	var elbow := point + Vector2(out, -1).normalized() * (ring + 26 * unit)
	guide.draw_line(point + Vector2(out, -1).normalized() * ring, elbow, tint, 1.6 * unit, true)
	var plate := Rect2(elbow - Vector2(0.0 if out > 0 else width, 13 * unit), Vector2(width, 26 * unit))
	guide.draw_rect(plate, Color(DARK, .8))
	guide.draw_line(plate.position + Vector2(0, plate.size.y), plate.end, tint, 1.6 * unit)
	_label(text, plate.get_center(), size, tint)


# A lever snapping over: two short knocks of filtered noise.
static func _click() -> AudioStreamWAV:
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 22050
	var data := PackedByteArray()
	data.resize(2 * 1600)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 1600:
		var t := i / 22050.0
		var knock := exp(-t * 420) + .7 * exp(-maxf(0, t - .021) * 260) * float(t > .021)
		var sound := rng.randf_range(-.5, .5) + .8 * sin(t * TAU * 1900) + .5 * sin(t * TAU * 730)
		data.encode_s16(2 * i, int(15000 * clampf(sound * knock, -1, 1)))
	clip.data = data
	return clip


func _draw_guide() -> void:
	if not on_rail():
		_draw_station()
		return
	var unit := _unit()
	var mid := Vector2(guide.size.x * .5, 48 * unit)
	var step := 0 if not battery else (1 if not powered else (2 if spool < 1 else 3))
	var prompt := "COCKPIT     /     Click a switch or press 5–8     •     Esc to fly"
	if cold:
		var action: String = ["Battery on", "Avionics on", "Start engine", "Release brake"][step]
		if cranking:
			action = "Starting engine   %d%%" % int(spool * 100)
		prompt = "%s    /    %d of 4     %s     •     Esc to cancel" % [field_name, step + 1, action]
	guide.draw_rect(Rect2(mid - Vector2(258,22)*unit, Vector2(516,44)*unit), DARK)
	_label(prompt, mid, roundi(16*unit), GOLD if cold else GREEN)
	var width := center(0).distance_to(center(1))
	var values := _values()
	for i in keys.size():
		var p := center(i)
		var accent := GOLD if cold and step == i else (GREEN if i == hovered else Color("c4d2da"))
		if i == hovered or (cold and step == i):
			guide.draw_rect(Rect2(p - Vector2.ONE * width*.45, Vector2.ONE * width*.9), accent, false, 2)
		for row in [-1, 1]:
			var anchor := p + Vector2(0, width * .64 * row)
			guide.draw_rect(Rect2(anchor - Vector2(.49,.17)*width, Vector2(.98,.34)*width), DARK)
			var text: String = str(i+1) + " " + LEGENDS[i] if row < 0 else values[i]
			if row > 0 and i >= 4 and not powered and not (i == 6 and battery):
				text = "—"
			_label(text, anchor, maxi(8, roundi(width*.195)), accent)
