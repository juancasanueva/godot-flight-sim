extends Node3D
## Physical switch rail and a guided, optional SFO start. Cockpit coordinates
## are in metres; hit areas follow the actual keys through lean and resizing.
const LEGENDS := ["BATT", "AVIO", "START", "BRAKE", "RADAR", "RANGE", "FLOOD", "NVG"]
const GREEN := Color("79ffce")
const GOLD := Color("ffcb73")
const DARK := Color("08151ef3")
const SPACING := .062
const SPOOL_TIME := 3.2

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
var keys: Array[MeshInstance3D] = []
var camera: Camera3D
var hovered := -1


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
	_refresh()


func suspend() -> void:
	guide.hide()
	starter.stream_paused = true


func advance(dt: float) -> void:
	guide.visible = active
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
	guide.queue_redraw()


func toggle_nv() -> void:
	if powered:
		goggles = not goggles
		_refresh()


func _press(index: int) -> void:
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
		4 when powered:
			radar = not radar
		5 when powered:
			km = 5 if km >= 40 else km * 2
		6 when battery:
			illumination = .38 if illumination == 1 else (0.0 if illumination > 0 else 1.0)
		7:
			toggle_nv()
	_refresh()


func _refresh() -> void:
	var states := [battery, powered, spool >= 1 or cranking, cold, powered and radar,
		powered, battery and illumination > 0, goggles]
	for i in keys.size():
		keys[i].rotation.x = -.25 if states[i] else .25
		keys[i].get_child(0).visible = states[i]
	guide.queue_redraw()


func center(index: int) -> Vector2:
	return camera.unproject_position(keys[index].global_position)


func _hit(point: Vector2) -> int:
	var radius := center(0).distance_to(center(1)) * .48
	for i in keys.size():
		if center(i).distance_to(point) < radius:
			return i
	return -1


func handle(game: Node, event: InputEvent) -> void:
	if event is InputEventMouse:
		hovered = _hit(event.position)
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			_press(hovered)
		else:
			return
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE and cold:
			game.start(5)
			return
		if event.keycode in [KEY_ESCAPE, KEY_I] and not cold:
			active = false
			guide.hide()
		elif event.keycode >= KEY_1 and event.keycode <= KEY_8:
			_press(event.keycode - KEY_1)
		else:
			return
	else:
		return
	game.move_camera(0)


func _label(text: String, at: Vector2, height: int, tint: Color) -> void:
	var font := ThemeDB.fallback_font
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	guide.draw_string(font, at + Vector2(-width * .5, height * .35), text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, tint)


func _draw_guide() -> void:
	var unit := minf(guide.size.x / 1280, guide.size.y / 720)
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
	var values := ["ON" if battery else "OFF", "ON" if powered else "OFF",
		"%d%%" % int(spool*100) if cranking else ("IDLE" if spool == 1 else "OFF"),
		"SET" if cold else "FREE", "ON" if radar else "STBY", "%d km" % km,
		"HI" if illumination == 1 else ("DIM" if illumination > 0 else "OFF"),
		"ON" if goggles else "OFF"]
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
