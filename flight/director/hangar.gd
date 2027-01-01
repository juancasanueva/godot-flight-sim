extends Control
## A private viewport keeps the live aircraft, replay buffer and weather intact.
signal closed(launch: bool)

const Title := preload("res://flight/title.gd")
const Progress := preload("res://flight/progress.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Hud := preload("res://flight/hud.gd")
const DURATION := 5.8
const CLEAR_TIME := 1.65
const IGNITION := 1.8
const DEPARTURE := 3.8
const EAGLE_LIFT := .32
const VIEWS := ["Airframe","Canopy","Gear","Exhaust","Loadout"]
const FOCUS := [Vector3(0,.1,0),Vector3(0,.66,-3.73),Vector3(.78,-1.23,.54),Vector3(0,.07,5.94),Vector3(0,-.38,0)]
const ANGLES := [Vector2(-2.28,.215),Vector2(-2.06,.32),Vector2(1.0,.04),Vector2(.44,.16),Vector2(-2.78,-.079)]
const DISTANCE := [21.0,5.4,6.3,6.4,17.8]
var screen := SubViewport.new()
var stage := preload("res://flight/director/stage.gd").new()
var boarding := preload("res://flight/director/boarding.gd").new()
var maintenance := preload("res://flight/director/maintenance.gd").new()
var turbines := preload("res://flight/director/turbines.gd").new()
var servicing := true
var service_amount := 1.0
var camera := Camera3D.new()
var walk := preload("res://flight/director/walkaround.gd").new()
const Effects := preload("res://flight/effects.gd")
var effects: Effects
var choices := Aircraft.available()
var loadout := preload("res://flight/director/loadout.gd").new()
var idle := preload("res://flight/motion.gd").new()
var film := TextureRect.new()
var ui := Control.new()
var face := FontVariation.new()
var corner := GradientTexture2D.new()
var view := 0
var angles := Vector2.ZERO
var zoom := 1.0
var folded := false
var fold := 0.0
var starting := false
var elapsed := 0.0
var disabled_before := false
var from_flight := false
var livery := 0
var sound := AudioStreamPlayer.new()
var canopy_open := false
var lift := 0.0
var photo := false
var last_photo := ""
var message := ""
var notice_until := 0.0
const Canopy := preload("res://flight/director/canopy.gd")
var hinge: Canopy
# Canopy angle, engine dolly side and final pass per airframe.
const SHOTS := {
	"Falcon":[-2.28,.42,1.93],
	"Barak":[2.28,-.42,-1.93],
	"Hornet":[2.23,-.76,-1.68],
	"Eagle":[-1.42,.09,-2.04],
	"Strike":[1.68,.78,1.39],
	"Tomcat":[-1.85,.56,1.18],
	"Flanker":[1.98,-.38,-1.34],
	"Fulcrum":[-2.15,.52,1.56],
	"Flagon":[1.76,-.38,-1.92],
	"Warthog":[-2.38,.42,1.68],
	"Raptor":[1.92,.56,-1.62],
	"Felon":[-1.94,.39,1.52],
	"Lightning":[2.16,-.37,-1.58],
	"Widow":[-2.12,.44,1.66],
	"Kurnass":[-2.09,.36,1.52],
	"Typhoon": [-2.13,.37,1.63],
	"Mirage": [-2.20,.31,1.58],
	"Rafale": [-2.17,.34,1.60],
	"Gripen": [-2.25,.25,1.55],
	"Fishbed": [-2.12,.39,1.49],
}

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	face.base_font = ThemeDB.fallback_font
	face.variation_embolden = .86
	screen.own_world_3d = true
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(screen)
	screen.add_child(stage)
	stage.add_child(boarding)
	stage.add_child(maintenance)
	stage.add_child(turbines)
	screen.add_child(camera)
	_display("Falcon")
	camera.near = .055
	camera.far = 105
	camera.cull_mask &= ~stage.contact.GAUGES
	film.texture = screen.get_texture()
	film.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	for item in [film,ui]:
		add_child(item)
		item.mouse_filter = MOUSE_FILTER_IGNORE
		item.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	ui.draw.connect(_overlay)
	corner.width = 128
	corner.height = 128
	corner.fill = GradientTexture2D.FILL_RADIAL
	corner.fill_from = Vector2(1,0)
	corner.fill_to = Vector2(0,0)
	corner.gradient = Gradient.new()
	corner.gradient.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CUBIC
	corner.gradient.offsets = PackedFloat32Array([0,.45,1])
	corner.gradient.colors = PackedColorArray([Color(.01,.03,.06,.8),Color(.01,.03,.06,.62),Color(.01,.03,.06,0)])
	resized.connect(_resize)
	add_child(sound)
	_resize()

func _display(airframe: String) -> void:
	if effects and airframe == effects.trim.airframe:
		return
	Progress.during(_aircraft_label(airframe), _bring.bind(airframe))


func _bring(airframe: String) -> void:
	var show_pilots := false
	if effects:
		show_pilots = effects.trim.pilot.visible
		effects.get_parent().free()
	folded = false
	fold = 0.0
	var aircraft := Aircraft.create(airframe)
	effects = Effects.new()
	screen.add_child(aircraft)
	Progress.mark(.4)
	aircraft.add_child(effects)
	Progress.mark(.6)
	loadout.preview(aircraft)
	Progress.mark(.7)
	# Fit once at aircraft selection so the first press of O animates immediately.
	hinge = Canopy.new()
	hinge.fit(aircraft, effects.trim)
	effects.trim.pilot.visible = show_pilots
	effects.plume.hide()
	effects.trim.extension = 1.0 # A slow gear would stop halfway.
	effects.trim.update(1,true,0,false)
	var gear := effects.trim.gear
	if effects.trim.airframe == "Eagle":
		# Match the Strike Eagle's stance. Doors are hinged under trim,
		# separately from the legs, so keep both at their floor positions.
		aircraft.position.y += EAGLE_LIFT
		gear.position.y -= EAGLE_LIFT
		for leg in gear.get_children():
			leg.door.position.y -= EAGLE_LIFT
	Progress.mark(.8)
	boarding.fit(effects.trim)
	maintenance.fit(effects.trim)
	turbines.fit(effects)
	for group in [boarding, maintenance, turbines]:
		stage.keep_moving(group)
	stage.shade(screen.find_world_3d())
	effects.set_livery(get_parent().fleet.paint_for(effects.trim.airframe,livery))
	if airframe != effects.trim.airframe:
		choices.erase(airframe)


func _pick(index: int) -> void:
	if starting or choices.size() < 2:
		return
	var previous := effects.trim.airframe
	_display(choices[posmod(index, choices.size())])
	_select(0 if view == loadout.VIEW and previous != effects.trim.airframe else view)
	advance(1.0)


static func _aircraft_label(airframe: String) -> String:
	return "F-16C" if airframe == "Falcon" else Aircraft.LABELS[airframe]


func _compact_selector() -> bool:
	return size.x < 500 + 86 * ceili(choices.size() / 3.0)


func _slot(index: int) -> Rect2:
	# Fill the upper rows first, keeping the three row lengths within one tab.
	var columns := ceili(choices.size() / 3.0)
	var compact := _compact_selector()
	var width := minf(142, floorf((size.x - (0 if compact else 500)) / columns))
	var first := 0
	for row in 3:
		var count := ceili((choices.size() - first) / float(3 - row))
		if index < first + count:
			var x := floorf((size.x - count * width) * .5) + (index - first) * width
			return Rect2(x, row * 21 if compact else 5 + row * 27, width, 20 if compact else 25)
		first += count
	return Rect2()


func _resize() -> void:
	screen.size = Vector2i(size.max(Vector2(32,32)))

func open(index: int) -> void:
	from_flight = get_parent().state in [get_parent().PAUSED,get_parent().FLYING]
	disabled_before = get_viewport().disable_3d
	get_viewport().disable_3d = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	show()
	photo = false
	servicing = true
	service_amount = 1.0
	message = ""
	canopy_open = false
	folded = false
	fold = 0.0
	effects.trim.pilot.hide()
	lift = 0.0
	livery = index
	effects.set_livery(index)
	_select(0)
	starting = false
	elapsed = 0
	stage.reveal(1.7)
	advance(1)

func _close(launch: bool) -> void:
	walk.active = false
	sound.stop()
	hide()
	starting = false
	screen.render_target_update_mode = SubViewport.UPDATE_DISABLED
	get_viewport().disable_3d = disabled_before
	closed.emit(launch)

func _select(index: int) -> void:
	walk.active = false
	view = index
	angles = ANGLES[view]
	if effects.trim.airframe in ["Flanker", "Fulcrum", "Flagon", "Falcon", "Barak", "Hornet", "Eagle", "Warthog", "Kurnass", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"] and view == loadout.VIEW:
		angles.x = -3.02
	if effects.trim.airframe == "Kurnass" and view == 2:
		angles.x = -1.0 # See the strut from inboard, clear of the mechanic and pylons.
	elif effects.trim.airframe in ["Tomcat", "Flanker", "Fulcrum", "Flagon", "Warthog", "Raptor", "Felon", "Lightning", "Widow", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"] and view == 2:
		# Look back toward the main gear, clear of the ground crew.
		angles.x = 2.03
	if effects.trim.airframe == "Kurnass" and view == 3:
		angles = Vector2(.33, -.16) # Below the raised center fuselage.
	elif effects.trim.airframe == "Warthog" and view == 3:
		angles = Vector2(.12, .23) # Between the twin fins.
	elif effects.trim.airframe in ["Lightning", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"] and view == 3:
		angles = Vector2(.065, .095)
	elif effects.trim.airframe == "Widow" and view == 3:
		angles = Vector2(.085, .18) # Look down into the recessed exhausts.
	elif effects.trim.airframe == "Felon" and view == 3:
		angles = Vector2(.09, .11)
	elif effects.trim.airframe == "Raptor" and view == 3:
		angles = Vector2(.12, .045) # Along the flat exhaust ducts.
	zoom = 1

func _start() -> void:
	if starting or from_flight:
		_close(true)
		return
	canopy_open = false
	folded = false
	walk.active = false
	servicing = false
	effects.trim.pilot.show()
	starting = true
	elapsed = 0
	if not effects.sound.stream:
		return
	sound.stream = effects.startup
	sound.volume_db = -45
	sound.play()

func _button() -> Rect2:
	return Rect2(size.x-267,size.y-99,217,54)

func _loadout_input(event: InputEvent) -> bool:
	var editing := view == loadout.VIEW
	var index := -1
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_5:
			_select(0 if editing else loadout.VIEW)
			return true
		if editing:
			index = loadout.kit.shortcuts.find(event.keycode)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if loadout.button(size).has_point(event.position):
			_select(0 if editing else loadout.VIEW)
			return true
		if editing:
			for i in loadout.kit.get("slot_count", loadout.kit.shortcuts.size()):
				if loadout.slot(size, i).has_point(event.position):
					index = i
					break
	if index < 0:
		return false
	loadout.toggle(index, effects.get_parent())
	return true


func _save_photo() -> void:
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var path := "user://Hangar-" + stamp + ".png"
	var i := 1
	while FileAccess.file_exists(path):
		path = "user://Hangar-%s-%d.png" % [stamp,i]
		i += 1
	# All labels are drawn outside the hangar viewport.
	if DisplayServer.get_name() != "headless" and screen.get_texture().get_image().save_png(path) == OK:
		last_photo = path
		message = "Saved   /   " + path.get_file()
	else:
		message = "Unable to save photo"
	notice_until = elapsed + 2.0


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		walk.keys.clear()


func handle(event: InputEvent) -> void:
	if walk.active and walk.handle(event):
		return
	if not starting and event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_V:
				if walk.active:
					walk.active = false
				else:
					if view == loadout.VIEW:
						_select(0)
					walk.enter(effects.trim)
					walk.obstacles.append_array(stage.service.footprints())
				return
			KEY_O:
				canopy_open = not canopy_open
				return
			KEY_G:
				servicing = not servicing
				return
			KEY_Y:
				if effects.trim.airframe == "Hornet":
					folded = not folded
				return
			KEY_U:
				effects.trim.pilot.visible = not effects.trim.pilot.visible
				return
			KEY_T:
				stage.cycle_lighting()
				return
			KEY_J:
				_save_photo()
				return
			KEY_F:
				photo = not photo
				message = ""
				return
		if photo:
			match event.keycode:
				KEY_ESCAPE, KEY_TAB: photo = false
				KEY_1,KEY_2,KEY_3,KEY_4: _select(event.keycode-KEY_1)
			return
	if walk.active and event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		walk.active = false
		return
	if photo and event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		return
	if not starting and not photo and loadout.available and _loadout_input(event):
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_LEFT,KEY_RIGHT:
				_pick(choices.find(effects.trim.airframe) + (1 if event.keycode == KEY_RIGHT else -1))
			KEY_TAB,KEY_ESCAPE: _close(false)
			KEY_SPACE,KEY_ENTER: _start()
			KEY_1,KEY_2,KEY_3,KEY_4:
				if not starting:
					_select(event.keycode-KEY_1)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			if _button().has_point(event.position):
				_start()
			elif choices.size() > 1:
				for i in choices.size():
					if _slot(i).has_point(event.position):
						_pick(i)
						return
		elif not starting and not walk.active and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			zoom = clampf(zoom * (0.9 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.11),.52,1.37)
	elif not starting and event is InputEventMouseMotion and event.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT):
		angles.x -= event.relative.x*.006
		angles.y = clampf(angles.y + event.relative.y*.005,-.7,1.42)

func advance(dt: float) -> void:
	elapsed += dt
	stage.advance(dt)
	service_amount = move_toward(service_amount, float(servicing), dt / CLEAR_TIME)
	boarding.pose(service_amount)
	maintenance.advance(dt, service_amount)
	var spool := maxf(elapsed - IGNITION, 0) if starting else 0.0
	turbines.pose(spool)
	effects.pose_nozzles(.65 * smoothstep(0, 2.5, spool))
	lift = move_toward(lift, float(canopy_open), dt)
	var travel := smoothstep(0.0, 1.0, lift)
	hinge.pose(travel)
	var focus: Vector3 = FOCUS[view]
	var arm := angles
	var distance: float = DISTANCE[view]*zoom
	var lens := 30.0
	var canopy: Vector3 = FOCUS[1]
	if effects.trim.airframe == "Typhoon":
		canopy = Vector3(0,1.36,-3.88)
		focus = [FOCUS[0],canopy,Vector3(1.95,-1.13,1.57),Vector3(0,.363,6.904),Vector3(0,-.55,1.15)][view]
		if view == loadout.VIEW:
			distance *= .90
	elif effects.trim.airframe == "Rafale":
		canopy = Vector3(0,1.02,-3.52)
		focus = [FOCUS[0],canopy,Vector3(1.75,-1.13,1.98),Vector3(0,.37,6.72),Vector3(0,-.40,1.5)][view]
		if view == loadout.VIEW:
			distance *= .92
	elif effects.trim.airframe == "Fishbed":
		canopy = Vector3(0,.44,-2.75)
		focus = [FOCUS[0],canopy,Vector3(1.45,-1.13,1.2),Vector3(0,-.25,6.28),Vector3(0,-.75,.7)][view]
		if view == loadout.VIEW:
			distance *= .76
	elif effects.trim.airframe == "Mirage":
		canopy = Vector3(0,.61,-3.15)
		focus = [FOCUS[0],canopy,Vector3(1.67,-1.13,1.81),Vector3(0,.347,7.17),Vector3(0,-.62,1.1)][view]
		if view == loadout.VIEW:
			distance *= .82
	elif effects.trim.airframe == "Gripen":
		canopy = Vector3(0,.41,-3.04)
		focus = [FOCUS[0],canopy,Vector3(1.35,-1.15,2),Vector3(0,.071,7.61),Vector3(0,-.66,1.6)][view]
		if view == loadout.VIEW:
			distance *= .82
	elif effects.trim.airframe == "Widow":
		canopy = Vector3(0,1.30,-6.06)
		focus = [FOCUS[0],canopy,Vector3(1.99,-1.05,1.70),Vector3(0,.48,7.55),FOCUS[4]][view]
		if view == 0:
			distance *= 1.24
	elif effects.trim.airframe == "Lightning":
		canopy = Vector3(0,1.13,-4.47)
		focus = [FOCUS[0],canopy,Vector3(2.17,-1.05,2.07),Vector3(0,.398,6.21),FOCUS[4]][view]
	elif effects.trim.airframe == "Felon":
		canopy = Vector3(0,1.32,-5.78)
		focus = [FOCUS[0],canopy,Vector3(2.53,-1.05,2.57),Vector3(0,.34,8.45),FOCUS[4]][view]
		if view == 0:
			distance *= 1.18
	elif effects.trim.airframe == "Raptor":
		canopy = Vector3(0,1.02,-5.35)
		focus = [FOCUS[0],canopy,Vector3(1.58,-1.1,2.21),Vector3(0,.043,7.21),FOCUS[4]][view]
		if view == 0:
			distance *= 1.14
	elif effects.trim.airframe == "Warthog":
		canopy = Vector3(0,1.57,-4.73)
		focus = [Vector3(0,.36,0),canopy,Vector3(2.63,-1.02,.29),Vector3(0,1.31,4.82),Vector3(0,-.35,-.3)][view]
		if view == 0:
			distance *= 1.12
		elif view == loadout.VIEW:
			distance *= 1.15
	elif effects.trim.airframe == "Kurnass":
		canopy = Vector3(0,1.25,-4.65)
		focus = [Vector3(0,.12,-.89),canopy,Vector3(2.53,-1.03,.86),Vector3(0,.18,4.92),Vector3(0,-.74,-1.4)][view]
		if view == 0:
			distance *= 1.15
		elif view == loadout.VIEW:
			distance *= .82
	elif effects.trim.airframe == "Flagon":
		canopy = Vector3(0,.88,-4.55)
		focus = [Vector3(0,.05,-1.35),canopy,Vector3(2.15,-1.16,1.99),Vector3(0,-.5,7.63),Vector3(0,-.88,1.4)][view]
		if view == 0:
			distance *= 1.24
		elif view == loadout.VIEW:
			distance *= .80
	elif effects.trim.airframe == "Fulcrum":
		canopy = Vector3(0,.84,-3.39)
		focus = [FOCUS[0],canopy,Vector3(1.65,-1.09,2.19),Vector3(0,-.43,7.15),Vector3(0,-.27,2.55)][view]
		distance *= 1.10 if view == 0 else 1.0
	elif effects.trim.airframe == "Flanker":
		canopy = Vector3(0,1.88,-5.85)
		focus = [FOCUS[0],canopy,Vector3(2.13,-1.03,2.77),Vector3(0,.27,8.85), Vector3(0,.38,2.4)][view]
		distance *= 1.30 if view in [0, loadout.VIEW] else 1.18
		if view == 0:
			lens = 35.0
	elif effects.trim.airframe == "Tomcat":
		canopy = Vector3(0,1.18,-4.13)
		focus = [FOCUS[0],canopy,Vector3(2.28,-1.03,2.60),Vector3(0,-.02,8.94),FOCUS[4]][view]
		if view == 0:
			distance *= 1.28
			lens = 35.0
		elif view != loadout.VIEW:
			distance *= 1.32
	elif effects.trim.airframe == "Strike":
		canopy = Vector3(0,1.35,-4.24)
		focus = [FOCUS[0],canopy,Vector3(1.28,-1.02,2.25),Vector3(0,.40,8.1),FOCUS[4]][view]
		distance *= 1.12 if view == 0 else 1.24
	elif effects.trim.airframe == "Eagle":
		canopy = Vector3(0,1.13 + EAGLE_LIFT,-4.30)
		focus = [FOCUS[0],canopy,Vector3(1.27,-1.04,1.45),Vector3(0,.07 + EAGLE_LIFT,7.8),Vector3(0,0,1.6)][view]
		distance *= 1.12 if view == 0 else 1.22
	elif effects.trim.airframe == "Hornet":
		canopy = Vector3(0,1.22,-3.65)
		focus = [FOCUS[0],canopy,Vector3(1.15,-1.05,1.9),Vector3(0,.56,7.27),Vector3(0,0,1.6)][view]
		distance *= 1.055 if view == 0 else 1.16
	if view == 1:
		focus.y += travel*.49
		distance *= 1.0 + travel*.28
	if starting:
		var shots: Array = SHOTS[effects.trim.airframe]
		if elapsed >= DURATION:
			_close(true)
			return
		stage.reveal(elapsed)
		sound.pitch_scale = .48 + .9 * smoothstep(0, 3.3, spool)
		sound.volume_db = lerpf(-36, -5, smoothstep(0, 2.7, spool)) - 35*smoothstep(5, DURATION, elapsed)
		if elapsed < IGNITION:
			focus = canopy + Vector3(0, -.62 + travel*.56, .35)
			arm = Vector2(shots[0] + .28*elapsed, .17)
			distance = DISTANCE[1] * (1.55 if effects.trim.twin else 1.35) - .45*elapsed
		elif elapsed < DEPARTURE:
			focus = turbines.center
			lens = turbines.fov
		else:
			focus = FOCUS[0]
			arm = Vector2(shots[2] + signf(shots[2])*.47*(elapsed-DEPARTURE), .088)
			distance = 22 - 2*(elapsed-DEPARTURE)
	if walk.active:
		var worker := maintenance.worker.global_position
		walk.advance(camera, dt, service_amount > 0, Vector2(worker.x, worker.z))
	else:
		var offset := Basis(Vector3.UP,arm.x)*Basis(Vector3.RIGHT,-arm.y)
		var position3 := focus + offset.z*distance
		if starting and elapsed >= IGNITION and elapsed < DEPARTURE:
			var dolly := smoothstep(IGNITION, DEPARTURE, elapsed)
			var side: float = SHOTS[effects.trim.airframe][1]
			position3 = turbines.eye.lerp(focus, .1*dolly) + Vector3(.35*side, .08, 0)*dolly
		position3.y = clampf(position3.y,-1.72,9.3)
		position3.x = clampf(position3.x,-18.5,18.5)
		position3.z = clampf(position3.z,-21.5,21.5)
		var blend := 1.0 if starting else 1-exp(-12*dt)
		camera.position = camera.position.lerp(position3,blend)
		camera.basis = camera.basis.slerp(Basis.looking_at(focus-position3),blend).orthonormalized()
		camera.fov = lens / clampf(size.aspect()/1.6,.6,1)
	stage.clear_orbit(0.0 if walk.active or starting else camera.position.x)
	effects.trim.update(dt,true,0,false)
	if effects.trim.airframe == "Hornet":
		fold = move_toward(fold, float(folded), dt / 2.2)
		effects.trim.pose(0, 0, 160, .5, smoothstep(0, 1, fold))
	effects.trim.animate(idle,dt)
	ui.queue_redraw()

func _text(at: Vector2, text: String, px: int, color: Color, bold := false) -> void:
	ui.draw_string(face if bold else ThemeDB.fallback_font,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func _overlay() -> void:
	var y := size.y
	if not starting and not message.is_empty() and elapsed < notice_until:
		var toast := Rect2(size.x*.5-230, size.y-199, 460, 42)
		ui.draw_rect(toast,Color("101b26ed"))
		ui.draw_string(face,toast.position+Vector2(0,28),message,HORIZONTAL_ALIGNMENT_CENTER,460,18,Hud.GOLD)
	if photo:
		return
	if starting:
		var fade := maxf(1-smoothstep(0,.52,elapsed),smoothstep(5.36,DURATION,elapsed))
		ui.draw_rect(Rect2(Vector2.ZERO,size),Color(0,0,0,fade))
		ui.draw_rect(Rect2(0,0,size.x,69),Color.BLACK)
		ui.draw_rect(Rect2(0,y-69,size.x,69),Color.BLACK)
		ui.draw_rect(Rect2(0,y-69,size.x*elapsed/DURATION,2),Hud.GOLD)
		_text(Vector2(48,y-28),Title.TEXT + "      /      " + ["GROUND CLEAR","ENGINE START","DEPARTURE"][int(elapsed>=IGNITION)+int(elapsed>=DEPARTURE)],17,Hud.GOLD,true)
		_text(Vector2(size.x-208,y-28),"SPACE    Skip",17,Hud.CLOUD)
		return
	var shade: Texture2D = get_parent().hud.fade
	ui.draw_set_transform(Vector2(size.x,200),PI)
	ui.draw_texture_rect(shade,Rect2(0,0,size.x,200),false,Color(1,1,1,.75))
	# The walls are bright: both columns of text stand on a soft shade of their own.
	ui.draw_set_transform(Vector2.ZERO)
	ui.draw_texture_rect(corner,Rect2(size.x-560,0,560,440),false)
	ui.draw_set_transform(Vector2(560,0),0,Vector2(-1,1))
	ui.draw_texture_rect(corner,Rect2(0,0,560,300),false)
	ui.draw_set_transform(Vector2.ZERO)
	ui.draw_texture_rect(shade,Rect2(0,y-194,size.x,194),false)
	if choices.size() > 1:
		for i in choices.size():
			var slot := _slot(i)
			var active := choices[i] == effects.trim.airframe
			var hover := slot.has_point(get_local_mouse_position())
			var ink := Hud.GOLD if active else (Color.WHITE if hover else Hud.CLOUD)
			ui.draw_rect(slot, Color(0.03,0.06,0.09,0.92 if active else 0.68))
			ui.draw_rect(Rect2(slot.position,Vector2(slot.size.x,2)), ink if active else Color(1,1,1,.25))
			var label := Aircraft.NAMES.Barak if choices[i] == "Barak" else _aircraft_label(choices[i])
			var compact := slot.size.y == 20
			var baseline := 16 if compact else 19
			var font_size := 14 if compact else (16 if slot.size.x < 92 else 18)
			ui.draw_string(face, slot.position + Vector2(0,baseline), label,
				HORIZONTAL_ALIGNMENT_CENTER, slot.size.x, font_size, ink)
			if not compact and slot.size.x >= 132 and (i == 0 or i == choices.size() - 1):
				_text(slot.position + Vector2(11 if i == 0 else slot.size.x-33,baseline), "←" if i == 0 else "→",18,ink)
	# On narrow screens the third row spans the title and Return columns.
	if choices.size() >= 3 and _compact_selector():
		ui.draw_set_transform(Vector2(0, 21))
	_text(Vector2(50,62),"SFO    /    HANGAR  07",18,Hud.GOLD,true)
	_text(Vector2(48,115),_aircraft_label(effects.trim.airframe),48,Hud.CLOUD,true)
	_text(Vector2(52,147),effects.livery_name(effects.livery),19,Hud.CLOUD)
	_text(Vector2(size.x-222,62),"ESC    Return",18,Hud.CLOUD,true)
	_text(Vector2(size.x-222,98),"O    " + ("Close canopy" if canopy_open else "Open canopy"),17,Hud.CLOUD)
	_text(Vector2(size.x-222,128),"U    " + ("Hide pilots" if effects.trim.pilot.visible else "Show pilots"),17,Hud.CLOUD)
	_text(Vector2(size.x-222,158),"T     " + stage.LIGHTING[stage.lighting],17,Hud.CLOUD)
	_text(Vector2(size.x-222,188),"F     Photo    /    J  Save",17,Hud.CLOUD)
	_text(Vector2(size.x-222,218),"G    " + ("Clear ground crew" if servicing else "Call ground crew"),17,Hud.CLOUD)
	if effects.trim.airframe == "Hornet":
		_text(Vector2(size.x-222,278),"Y    " + ("Unfold wings" if folded else "Fold wings"),17,Hud.CLOUD)
	_text(Vector2(size.x-222,248),"V    " + ("Orbit view" if walk.active else "Walk around"),17,Hud.CLOUD)
	ui.draw_set_transform(Vector2.ZERO)
	var title := "WALK-AROUND" if walk.active else "0%d   /   %s" % [view+1,VIEWS[view].to_upper()]
	_text(Vector2(50,y-92),title,20,Hud.GOLD,true)
	var hint := "Drag   Orbit      Wheel   Zoom" if view == loadout.VIEW else "1–4   Views       Drag   Orbit       Wheel   Zoom"
	if walk.active:
		hint = "WASD   Move      Shift   Faster      Drag   Look      V   Orbit"
	_text(Vector2(50,y-53),hint,18,Hud.CLOUD)
	if loadout.available:
		loadout.draw(ui,face,view == loadout.VIEW)
	ui.draw_rect(_button(), Color.WHITE if _button().has_point(get_local_mouse_position()) else Hud.GOLD)
	_text(_button().position+Vector2(21,34),"SPACE     Resume" if from_flight else "SPACE     Start flight",18,Hud.INK,true)
