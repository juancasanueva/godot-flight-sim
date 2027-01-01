extends Node3D

enum { READY, FLYING, PAUSED, CRASH, LIMIT }
const Deck := preload("res://flight/deck.gd")
const GunRange := preload("res://flight/gunnery/range.gd")
const Wind := preload("res://flight/wind.gd")
const Progress := preload("res://flight/progress.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const LAUNCH := 12
const RECOVERY := 13
const RANGE := RECOVERY + 1
const STARTS := [
	[Vector3(-1640, 310, -250), 123.0, "Golden Gate"],
	[Vector3(7980, 354, 2240), 231.0, "Downtown"],
	[Vector3(3640, 550, -1200), 255.0, "Pacific approach"],
	[Vector3(0, 3220, 5500), 152.0, "Above the clouds"],
	[Vector3(-1950, 135, 0), 90.0, "Bridge pass"],
	[Vector3.ZERO, 0.0, "SFO departure"],
	[Vector3.ZERO, 0.0, "SFO approach"],
	[Vector3(4200,160,-1270), 126.0, "Alcatraz"],
	[Vector3(8640,155,3440), 301.0, "Bay Bridge"],
	[Vector3.ZERO,0.0,"Rain at dusk"],
	[Vector3(-2150,320,380),80.0,"Strait circuit"],
	[Vector3(11100,370,23800),346.4,"Peninsula run"],
	[Deck.CENTER,0.0,"Carrier launch"],
	[Deck.CENTER,0.0,"Carrier approach"],
	[GunRange.START, 0.0, "SF Bay range"],
	[Vector3.ZERO,0.0,"Custom start"],
]
const CUSTOM := RANGE + 1
const REGIONAL := CUSTOM + 1
const HOURS := [7.0, 12.0, 17.5, 23.0]
const BAY_FAIR_DENSITY := 0.000014
var nyc := false
var paris := false
var rio := false
var cape := false
var regional_city: bool:
	get: return landmarks != null
var starts := STARTS
var regional_fields := preload("res://scenery/airport/sites.gd").FIELDS
var flight_bounds := Rect2(-9900, -16000, 36400, 50900)
var landmarks: Node3D
var pad := preload("res://flight/pilot/controller.gd").new()
var audio := preload("res://flight/pilot/soundscape.gd").new()
var radio := preload("res://flight/radio/radio.gd").new()
var book := preload("res://flight/activity/logbook.gd").new()
var beacon := preload("res://flight/activity/beacon.gd").new()
var chart := preload("res://flight/activity/chart.gd").new()
var missions := preload("res://flight/missions/director.gd").new()
var presentation := preload("res://sky/immersion/presentation.gd").new()
var life := preload("res://scenery/life/world.gd").new()
var plane := preload("res://flight/motion.gd").new()
var obstacles := preload("res://flight/obstacles.gd").new()
var bay := preload("res://scenery/bay.gd").new()
var weather := preload("res://sky/weather.gd").new()
var coast := preload("res://scenery/waterfront/coast.gd").new()
var harbor := preload("res://scenery/harbor/harbor.gd").new()
var cinema := preload("res://flight/cinema.gd").new()
var formation := preload("res://flight/director/formation.gd").new()
var airport := preload("res://scenery/airport/field.gd").new()
var deck := Deck.new(ResourceLoader.exists(Deck.ENTERPRISE))
var carrier := preload("res://scenery/carrier.gd").new()
var runway := preload("res://flight/runway.gd").new()
var jet := preload("res://flight/airframe/aircraft.gd").create()
var bridge := preload("res://models/gate.glb").instantiate()
var camera := Camera3D.new()
var panel := preload("res://flight/cockpit/interior.gd").new()
const Fleet := preload("res://flight/director/fleet.gd")
var fleet := Fleet.new()
var settings := preload("res://flight/settings/menu.gd").new()
var monitor := preload("res://flight/settings/monitor.gd").new()
var controls := preload("res://flight/controls.gd").new()
var hud := preload("res://flight/hud.gd").new()
var effects := preload("res://flight/effects.gd").new()
var contrails := preload("res://flight/contrails.gd").new()
var cannon := preload("res://flight/gunnery/cannon.gd").new()
var mouse_aim := preload("res://flight/mouse_aim.gd").new()
var impact := preload("res://flight/impact.gd").new()
var ejection := preload("res://flight/ejection/ejection.gd").new()
const Hangar := preload("res://flight/director/hangar.gd")
var hangar: Hangar
var loadout: Fleet.Loadout
const Benchmark := preload("res://flight/director/benchmark.gd")
var benchmark: Benchmark
var camera_surge := 0.0
var last_speed := 0.0
var state := READY
var route := 0
var last_night := -1.0
var sun_preset := 0
var view := 0
var profile_view := false
var instruments := false
var show_hud := true
var lens_speed := 0.0
var sway := Vector2.ZERO
var strain := preload("res://flight/pilot/strain.gd").new()
var orbit := Vector2.ZERO
var clock := 0.0
var dragging := false
var chase_frame := Basis.IDENTITY
var clearance := 0.0

func _ready() -> void:
	Input.joy_connection_changed.connect(pad.connection)
	Input.joy_connection_changed.connect(settings.device_changed)
	pad.disconnected.connect(cannon.trigger.bind(false, cannon.Trigger.JOYSTICK))
	for id in Input.get_connected_joypads():
		pad.connection(id, true)
	Progress.mark(.44, "Weather and sea")
	add_child(audio)
	if not regional_city:
		weather.fair_air_density = BAY_FAIR_DENSITY
	add_child(weather)
	add_child(impact)
	add_child(ejection)
	impact.setup(weather.ocean.get_shader_parameter("field"))
	Progress.mark(.46, "Streets and buildings")
	Progress.part(.70, add_child.bind(bay))
	weather.light_ground(bay.ground, bay.peninsula)
	bay.street.set_shader_parameter("field", bay.ground.get_shader_parameter("field"))
	Progress.mark(.70, "Landmarks")
	if regional_city:
		bridge.hide()
		carrier.hide()
		add_child(landmarks)
		landmarks.setup(bay)
	else:
		obstacles.build(bay)
	bridge.rotation.y = 0.10
	add_child(bridge)
	if not regional_city:
		bay.landmarks.dress.apply(bridge.get_node("gate"))
	Progress.mark(.73, "Harbour and ships")
	add_child(harbor)
	harbor.setup(bay, weather)
	add_child(coast)
	if not regional_city:
		coast.setup(bay)
	add_child(beacon)
	add_child(carrier)
	if not regional_city:
		Progress.part(.84, carrier.setup.bind(deck, weather.ocean.get_shader_parameter("field")))
	Progress.mark(.84, "Airports")
	add_child(airport)
	airport.setup(bay)
	Progress.mark(.86, "Traffic")
	add_child(life)
	life.setup(self)
	Progress.mark(.87, "Aircraft")
	_attach_aircraft()
	add_child(contrails)
	contrails.setup(airport.apron.stands.finish)
	Progress.mark(.94, "Cockpit")
	add_child(formation)
	camera.far = 60000
	camera.near = 0.25
	add_child(camera)
	add_child(panel)
	add_child(hud)
	add_child(radio)
	add_child(cannon)
	add_child(mouse_aim)
	add_child(strain)
	Progress.mark(.96, "Missions")
	add_child(missions)
	add_child(chart)
	add_child(controls)
	add_child(presentation)
	presentation.setup(self)
	add_child(monitor)
	add_child(settings)
	Progress.mark(.98, "Ready for departure")
	settings.restore()
	fleet.restore(self)
	# Space can launch the Falcon before the hangar has been created.
	loadout = fleet.loadout()
	loadout.preview(jet)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	start(0)
	Progress.close()
	if "--benchmark" in OS.get_cmdline_user_args():
		if DisplayServer.get_name() == "headless":
			printerr("The graphics benchmark needs a display.")
			get_tree().quit(1)
			return
		benchmark = Benchmark.new()
		benchmark.begin(self,true)

# Each field adds a departure/approach pair after the original route IDs.
func _regional_site(index: int) -> int:
	return floori((index - REGIONAL) / 2.0)

func start_name(index: int) -> String:
	if index < REGIONAL:
		return starts[index][2]
	var site: Dictionary = regional_fields[_regional_site(index)]
	return site.code + (" approach" if (index - REGIONAL) % 2 == 1 else " departure")

func start(index: int, mode := READY, mission := -1) -> void:
	panel.switches.reset(not regional_city and index == RANGE)
	if cinema.replay:
		cinema.leave(self)
	route = index
	state = mode
	impact.clear()
	ejection.clear()
	mouse_aim.reset()
	pad.release_lever()
	missions.reset()
	cannon.reset(effects.trim.airframe, not regional_city and route == RANGE)
	formation.clear(self)
	cinema.reset()
	contrails.clear()
	audio.reset()
	runway.reset()
	deck.reset()
	if index == 9:
		weather.cycling = false
		sun_preset = 2
		weather.set_hour(weather.solar_clock(17.65))
		weather.set_weather(1)
		sync_lights()
	if mission >= 0:
		Progress.during(missions.Board.TITLES[mission], missions.begin.bind(mission))
	elif not regional_city and index in [LAUNCH, RECOVERY]:
		deck.start(plane, index == RECOVERY)
	elif index == CUSTOM:
		plane.spawn(chart.custom,chart.heading)
	elif index >= REGIONAL:
		runway.start(plane, (index - REGIONAL) % 2 == 1, _regional_site(index))
	elif index in [5,6,9]:
		runway.start(plane,index != 5)
	else:
		plane.spawn(starts[index][0], starts[index][1])
	if not regional_city:
		carrier.advance(deck, plane.position, 0)
	book.begin(plane,index)
	effects.trim.pedals = 0.0
	effects.trim.extension = 1.0 if runway.rolling or runway.arrival or (not regional_city and index in [LAUNCH,RECOVERY]) else 0.0
	effects.vapor.clear()
	instruments = false
	sway = Vector2.ZERO
	lens_speed = 0.0
	camera_surge = 0.0
	last_speed = plane.speed
	chase_frame = plane.attitude(.27)
	orbit = Vector2.ZERO
	clock = 0
	view = 0
	profile_view = false
	place_jet()
	move_camera(0)
	radio.begin(self)

func toggle() -> void:
	cannon.release()
	match state:
		READY, PAUSED: state = FLYING
		FLYING: state = PAUSED
		_:
			if not missions.sortied: # The campaign goes on to its report.
				start(route, FLYING, missions.id)

func _exit_tree() -> void:
	if cinema.movie:
		cinema.end_movie(get_window())
	cinema.cancel_capture()
	Input.joy_connection_changed.disconnect(pad.connection)
	Input.joy_connection_changed.disconnect(settings.device_changed)

func prepare_overlay() -> void:
	missions.board.hide()
	panel.suspend()
	cannon.release()
	missions.quiet()
	cinema.cancel_capture()
	cinema.scrubbing = false
	dragging = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	audio.reset()
	radio.hold()
	effects.wind.stop()
	effects.sound.stop()

func _attach_aircraft() -> void:
	add_child(jet)
	jet.add_child(effects)
	effects.trim.environment(weather, bay)
	effects.trim.strip_test = runway.strip_index
	runway.main_wheels = effects.trim.main_wheels
	if regional_city:
		effects.trim.glass.set_shader_parameter("bay", bay.map_texture)
		effects.trim.glass.set_shader_parameter("gate_uv", -flight_bounds.position / flight_bounds.size)
		effects.trim.glass.set_shader_parameter("regional_size", flight_bounds.size)
	effects.shimmer.set_shader_parameter("field", weather.atmosphere.get_shader_parameter("field"))

func _switch_aircraft(airframe: String) -> void:
	Progress.during(Aircraft.LABELS[airframe], _replace_jet.bind(airframe))


func _replace_jet(airframe: String) -> void:
	var paint := fleet.paint_for(airframe, effects.livery)
	var extension := effects.trim.extension
	jet.free()
	jet = Aircraft.create(airframe)
	effects = preload("res://flight/effects.gd").new()
	Progress.mark(.5)
	_attach_aircraft()
	Progress.mark(.9)
	effects.set_livery(paint)
	settings.values[7] = paint
	effects.trim.extension = extension
	effects.trim.update(0, extension > 0.5, 0, false)
	place_jet()
	if not formation.wingmen.jets.is_empty():
		var pattern := formation.wingmen.pattern
		formation.wingmen.join(self)
		formation.wingmen.pattern = pattern
	# Previous replay samples carry the former airframe's wake and wheels.
	cinema.clear_recording()
	contrails.clear()
	cannon.reset(effects.trim.airframe, not regional_city and route == RANGE)
	sync_flight_model()


## The jet flies by the model chosen in the settings.
func sync_flight_model() -> void:
	plane.fly(effects.trim.airframe if settings.realistic else "")
	if state == READY and plane.speed > 0:
		if runway.arrival or (not regional_city and route == RECOVERY):
			plane.arrive(-.07)
		else:
			plane.cruise()


## Another jet for the player, in the dress chosen for it.
func change_aircraft(airframe: String) -> void:
	_switch_aircraft(airframe)
	loadout.apply(jet)

func _open_hangar() -> void:
	if missions.id == missions.Board.WAR:
		cinema.notice("The tasking order sets the aircraft of this flight")
		return
	prepare_overlay()
	if not hangar:
		hangar = Hangar.new()
		hangar.loadout = fleet.loadout()
		Progress.during("Hangar", add_child.bind(hangar))
		hangar.closed.connect(_leave_hangar)
	hangar.open(effects.livery)

func _leave_hangar(launch: bool) -> void:
	loadout = hangar.loadout
	if hangar.effects.trim.airframe != effects.trim.airframe:
		_switch_aircraft(hangar.effects.trim.airframe)
		if missions.id >= 0:
			missions.launch(missions.id)
	loadout.apply(jet)
	var masks := loadout.masks
	if not fleet.remember_artwork(masks.Strike, masks.Tomcat, masks.Flanker, masks):
		cinema.notice("Could not save hangar selection")
	if launch and state != FLYING:
		toggle()
	move_camera(0)

func _switch_view(cold: bool) -> void:
	if cold:
		start(5, FLYING)
	formation.leave_shot(self)
	cinema.tracking = false
	profile_view = false
	show_hud = true
	instruments = true
	panel.switches.enter(self, cold)
	move_camera(0)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and pad.layout.stick:
		pad.buttons.clear()

# The mouse has a pointer over a cockpit in flight, instead of steering.
func _pointing() -> bool:
	return state == FLYING and panel.visible and not cinema.photo and not cinema.replay and not mouse_aim.accepts(self)

# The wheel brings the instruments closer.
func _zoom_cockpit(event: InputEvent) -> bool:
	if not (event is InputEventMouseButton and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]) \
			or not panel.visible or state != FLYING or cinema.photo or cinema.replay:
		return false
	if event.pressed:
		# Some mice send parts of a step, and some do not say how much.
		var step: float = event.factor if event.factor > 0 else 1.0
		panel.magnify(step if event.button_index == MOUSE_BUTTON_WHEEL_UP else -step)
	return true

# The right button drags the view.
func _drag_view(event: InputEvent) -> bool:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		dragging = event.pressed
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if dragging or mouse_aim.accepts(self) else Input.MOUSE_MODE_VISIBLE
		return true
	if event is InputEventMouseMotion and dragging:
		_look_around(event.relative)
		return true
	return false

func _look_around(delta: Vector2) -> void:
	if cinema.photo:
		cinema.drag(camera, delta)
		return
	panel.release_gaze()
	delta *= panel.poise()
	orbit.x -= delta.x * 0.005
	if instruments and not profile_view:
		orbit.x = clampf(orbit.x, -1.92, 1.92)
	orbit.y = clampf(orbit.y + delta.y * 0.004, -1.04 if instruments else -0.65, 1.13 if instruments else 1.15)

func _briefing() -> void:
	missions.open()

func _unhandled_input(event: InputEvent) -> void:
	if cinema.movie:
		if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
			cinema.end_movie(get_window())
		return
	if benchmark:
		if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
			benchmark.close(self)
		return
	var controller := event is InputEventJoypadMotion or event is InputEventJoypadButton
	if controller:
		var action := pad.accept(event)
		if settings.page.visible:
			settings.page.sense(event) # There its buttons are being set up.
			return
		if action == KEY_NONE:
			if missions.fight and state == FLYING and not (cinema.photo or cinema.replay or missions.modal):
				if pad.action == pad.Functions.FLARES:
					missions.fight.dispense(missions.fight.Decoys.FLARE)
				elif pad.action == pad.Functions.CHAFF:
					missions.fight.dispense(missions.fight.Decoys.CHAFF)
			return
		if action == KEY_J and (cinema.photo or cinema.replay or settings.visible or (hangar and hangar.visible)):
			return # There the key saves pictures; the stick only looks at the instruments.
		var button := InputEventKey.new()
		button.keycode = action & KEY_CODE_MASK
		button.shift_pressed = action & KEY_MASK_SHIFT != 0
		button.pressed = event.pressed
		event = button
	var cold_start: bool = event is InputEventKey and event.pressed and not event.echo and event.shift_pressed and event.keycode == KEY_6
	if hangar and hangar.visible:
		if cold_start and not hangar.starting:
			hangar._close(false)
			_switch_view(true)
			return
		hangar.handle(event)
		return
	if missions.modal:
		missions.handle(event)
		return
	if settings.visible:
		settings.handle(event)
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F2:
		if event.shift_pressed and state == READY and not (cinema.photo or chart.visible or controls.visible):
			prepare_overlay()
			benchmark = Benchmark.new()
			benchmark.begin(self)
			return
		prepare_overlay()
		settings.open()
		return
	if event is InputEventKey and not controller:
		event = settings.translate(event)
		if not event:
			return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F1:
		if controls.visible:
			controls.hide()
		else:
			prepare_overlay()
			controls.show()
		return
	if controls.visible:
		controls.handle(event)
		return
	if chart.visible:
		chart.handle(event)
		return
	if _zoom_cockpit(event):
		return
	if panel.switches.active:
		if panel.switches.on_rail() or not _drag_view(event):
			panel.switches.handle(self, event)
		return
	if not cinema.photo and not cinema.replay and event is InputEventKey and event.pressed and not event.echo and event.shift_pressed:
		if cold_start:
			if missions.sure(KEY_6):
				_switch_view(true)
			return
		if event.keycode == KEY_I and state == FLYING:
			_switch_view(false)
			return
		if event.keycode == KEY_N and panel.visible:
			panel.switches.toggle_nv()
			move_camera(0)
			return
	if cinema.replay and show_hud and cinema.scrub(event,hud.size):
		return
	if cinema.photo and event is InputEventMouseButton and event.pressed:
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom_photo(1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
			return
	if _drag_view(event):
		return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed and _pointing() \
				and panel.switches.use(camera, event.position):
			move_camera(0)
			return
		if event.button_index == MOUSE_BUTTON_LEFT and state == FLYING and not cinema.photo and not cinema.replay:
			cannon.trigger(event.pressed)
			return
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed and state != FLYING and not cinema.photo and not cinema.replay:
			if hud.visible and hud.city_rect.has_point(event.position):
				prepare_overlay()
				get_tree().change_scene_to_file.call_deferred("res://flight/destinations/picker.tscn")
			elif hud.visible and hud.hangar_rect.has_point(event.position):
				_open_hangar()
			elif hud.visible and hud.missions_rect.has_point(event.position):
				_briefing()
			elif hud.visible and hud.settings_rect.has_point(event.position):
				prepare_overlay()
				settings.open()
			elif hud.visible and hud.controls_rect.has_point(event.position):
				prepare_overlay()
				controls.show()
			elif hud.fly_rect.has_point(hud.get_local_mouse_position()):
				toggle()
	if event is InputEventMouseMotion and _pointing():
		panel.switches.hover(camera, event.position)
	if event is InputEventMouseMotion and mouse_aim.accepts(self):
		mouse_aim.move_pointer(self, event.relative)
		return
	# The button that starts and pauses sends the same key as the trigger.
	if event is InputEventKey and event.keycode == KEY_SPACE and (not controller or pad.action == KEY_SPACE) \
			and state == FLYING and not cinema.photo and not cinema.replay:
		if not event.echo:
			cannon.trigger(event.pressed, cannon.Trigger.JOYSTICK if controller else cannon.Trigger.SPACE)
		return
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if cinema.photo and event.keycode not in [KEY_P,KEY_H,KEY_U,KEY_F,KEY_B,KEY_BRACKETLEFT,KEY_BRACKETRIGHT,KEY_F11]:
		match event.keycode:
			KEY_ESCAPE:
				cinema.photo = false
				cinema.drone = false
				cinema.cancel_capture()
			KEY_TAB:
				cinema.drone = not cinema.drone
			KEY_J:
				if DisplayServer.get_name() != "headless":
					cinema.snap(get_viewport(),camera)
			KEY_EQUAL, KEY_PLUS, KEY_KP_ADD: zoom_photo(1)
			KEY_MINUS, KEY_KP_SUBTRACT: zoom_photo(-1)
		return
	if cinema.replay and event.keycode not in [KEY_L, KEY_H, KEY_F11]:
		if event.keycode in [KEY_ESCAPE,KEY_SPACE]:
			stop_replay()
		elif event.keycode == KEY_G:
			cannon.lens.cycle(cinema,cannon.rounds)
		elif event.keycode == KEY_J:
			cinema.export_movie(get_viewport())
		else:
			cinema.playback_key(event.keycode)
		return
	if panel.press(event):
		if panel.reading:
			mouse_aim.reset() # Leaning in frees the mouse for the switches.
		return
	if not missions.sure(event.keycode):
		return
	if event.keycode in [KEY_G, KEY_C, KEY_I, KEY_V, KEY_X]:
		formation.leave_shot(self)
	match event.keycode:
		KEY_COMMA, KEY_PERIOD:
			if missions.id == missions.Board.WAR:
				if state == FLYING:
					cinema.notice(missions.campaign.sortie.command(event.keycode == KEY_COMMA))
					radio.war.order(missions.campaign.sortie.answer)
			elif missions.id == missions.Board.DUEL:
				cinema.notice(missions.Board.TITLES[missions.id] + "    /    No wingmen available")
			elif state == FLYING:
				formation.command(self, event.keycode, event.shift_pressed)
				move_camera(0)
		KEY_TAB: _open_hangar()
		KEY_F3: _briefing()
		KEY_M:
			if event.shift_pressed:
				_briefing()
			elif not missions.chart():
				prepare_overlay()
				chart.open()
		KEY_P:
			cannon.release()
			cinema.cancel_capture()
			cinema.drone = false
			cinema.photo = not cinema.photo
			cinema.shot_age = 0
			move_camera(0)
		KEY_L:
			if cinema.replay:
				stop_replay()
			else:
				cannon.release()
				cannon.lens.clear()
				cinema.enter(self,event.shift_pressed)
				if cinema.replay:
					formation.leave_shot(self)
		KEY_X:
			if missions.fight and state == FLYING:
				missions.fight.dispense(missions.fight.Decoys.CHAFF if event.shift_pressed else missions.fight.Decoys.FLARE)
			elif state == FLYING:
				cinema.toggle_spot(plane.position,bay)
				move_camera(0)
		KEY_G:
			var next: bool = event.shift_pressed and cinema.tracking and cinema.station == 0
			cinema.tracking = next or cinema.station != 0 or not cinema.tracking
			if not next:
				cinema.take = 0
			cinema.station = 0
			cinema.shot_age = 0
		KEY_SPACE, KEY_ENTER, KEY_ESCAPE: toggle()
		KEY_Z:
			if state == FLYING:
				cinema.notice(cannon.cycle_weapon())
		KEY_T:
			if state == FLYING and show_hud and not cinema.tracking:
				cannon.cycle_target()
		KEY_R: start(route, FLYING, missions.id)
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9: start(event.keycode - KEY_1, FLYING if state == FLYING else READY)
		KEY_0: start(9,FLYING)
		KEY_O: start(11 if route == 10 else 10,FLYING)
		KEY_V:
			cinema.tracking = false
			cinema.station = 0
			profile_view = not profile_view
			orbit = Vector2.ZERO
			move_camera(0)
		KEY_I:
			cinema.tracking = false
			cinema.station = 0
			instruments = not instruments
			profile_view = false
			orbit = Vector2.ZERO
			move_camera(0)
		KEY_C:
			cinema.tracking = false
			cinema.station = 0
			instruments = false
			profile_view = false
			view = (view + 1) % 3
			orbit = Vector2.ZERO
			move_camera(0)
		KEY_J: panel.centering = true # The panel takes this key unless H hides it.
		KEY_H:
			show_hud = not show_hud
			move_camera(0)
		KEY_U:
			sun_preset = (sun_preset + 1) % HOURS.size()
			weather.set_hour(weather.solar_clock(HOURS[sun_preset]))
			sync_lights()
		KEY_Y:
			weather.cycling = not weather.cycling
			cinema.notice("Time lapse on" if weather.cycling else "Time lapse off")
		KEY_B:
			weather.set_weather((weather.condition+1)%3)
			cinema.notice(["Fair","Rain","Thunderstorm"][weather.condition])
		KEY_BRACKETLEFT, KEY_BRACKETRIGHT:
			weather.cycling = false
			weather.set_hour(weather.hour + (0.25 if event.keycode == KEY_BRACKETRIGHT else -0.25))
			sync_lights()
		KEY_F:
			weather.env.volumetric_fog_enabled = not weather.env.volumetric_fog_enabled
		KEY_K:
			var quality := (presentation.quality + 1) % 3
			presentation.set_quality(quality)
			bay.set_quality(quality)
			life.set_quality(quality)
			cinema.notice(["Performance","Balanced","Ultra"][quality])
		KEY_N:
			radio.enabled = not radio.enabled
			cinema.notice("Radio on" if radio.enabled else "Radio off")
		KEY_F11:
			var win := get_window()
			win.mode = Window.MODE_WINDOWED if win.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		KEY_W, KEY_S, KEY_A, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT:
			if state == READY:
				toggle()

func zoom_photo(direction: int) -> void:
	cinema.lens = clampf(cinema.lens * pow(1.1,direction),15,135)

func stop_replay() -> void:
	cinema.leave(self)
	place_jet()
	move_camera(0)

func held(key: Key) -> float:
	return float(Input.is_physical_key_pressed(settings.bound(key)))

func _physics_process(dt: float) -> void:
	if panel.switches.cold or missions.modal:
		return
	var falling: bool = state == CRASH and ejection.active
	if benchmark or (state != FLYING and not falling) or (hangar and hangar.visible) or cinema.photo or cinema.replay or chart.visible or controls.visible or settings.visible:
		return
	if bay.stream and not bay.stream.covered(plane.position):
		# Never treat missing terrain as open water. Retry remains available.
		var status := "Waiting for terrain" if bay.stream.source.online else "Terrain not cached — F2 for Online"
		if not missions.question.open():
			cinema.notice(status + "    /    R   Retry flight")
			cinema.hint_time = .15
		return
	if falling:
		ejection.step(self, dt)
		return
	var keys := Vector3(
		maxf(held(KEY_D),held(KEY_RIGHT)) - maxf(held(KEY_A),held(KEY_LEFT)),
		held(KEY_DOWN) - held(KEY_UP), held(KEY_E) - held(KEY_Q))
	var stick := plane.select_controls(keys, pad.stick(), settings.rate_based, settings.sensitivity)
	var throttle := held(KEY_W)-held(KEY_S)
	if throttle != 0 or deck.arresting:
		pad.release_lever() # In the wire, so that where it stands is no order to leave.
	if throttle == 0:
		throttle = pad.power()
	var power := pad.follow(plane.throttle, dt)
	if power > plane.throttle: # As with W, to accelerate is to take over.
		runway.assist = false
		deck.assist = false
	plane.throttle = power
	if settings.mouse_controls and not panel.switches.active:
		stick = mouse_aim.steer(self, stick, throttle)
	if missions.fight:
		stick = missions.fight.handle(plane, stick)
	effects.trim.pedals = move_toward(effects.trim.pedals, stick.z, dt * 5.0)
	if plane.aero:
		plane.aero.gear = move_toward(plane.aero.gear, float(effects.gear_down), dt * .4)
	var previous := plane.position
	var wind := Wind.new(weather, previous)
	if regional_city or not deck.drive(plane, dt, stick, throttle):
		if not runway.rolling:
			plane.roll += wind.roll_rate * dt
			plane.pitch += wind.pitch_rate * dt
		runway.step(plane, dt, stick, throttle, wind.velocity)
	plane.limit_altitude()
	if not regional_city:
		deck.contact(plane, previous)
		carrier.advance(deck, plane.position, dt)
	place_jet()
	advance_combat(dt)
	cannon.advance(dt,jet.transform,(plane.position-previous)/dt)
	formation.advance(self, dt)
	cinema.record(plane,self)
	contrails.elapsed += dt
	var p := plane.position
	if deck.hard_contact or runway.hard_contact or clearance < 2.0 or _contact(p) or missions.exploded():
		state = CRASH
		# Anchor at the surface even if the last physics step passed through it.
		# Keep elevated obstacles (including bridges over water) at contact height.
		if deck.hard_contact:
			p.y = maxf(Deck.DECK, p.y - 2)
		elif runway.hard_contact:
			p.y = runway.FLOOR - 2.0
		elif clearance < 2.0:
			p.y = bay.height_at(p.x, p.z)
		var sea := not runway.hard_contact and p.y == 0.0
		impact.ignite(p, plane.yaw, sea, wind.velocity, weather.night_amount)
	elif not bay.stream and not flight_bounds.grow(missions.margin()).has_point(Vector2(p.x,p.z)):
		state = LIMIT
	if state == FLYING:
		book.advance(plane,runway,dt)
		var handle := held(KEY_BACKSPACE) > 0 and KEY_BACKSPACE not in settings.keys
		ejection.handle(self, handle or pad.sticks_pressed() or pad.holding(KEY_BACKSPACE) > 0, (p - previous) / dt, dt)
	elif not formation.wingmen.jets.is_empty():
		formation.clear(self)
	missions.advance(dt)

func advance_combat(dt: float) -> void:
	if missions.id in [0, 1]:
		missions.combat.advance(self, dt)
	elif missions.fight:
		missions.fight.advance(self, dt)

func _contact(p: Vector3) -> bool:
	if regional_city:
		return landmarks.contact(p) or bay.contact(p)
	return obstacles.contact(p, bridge) or coast.contact(p)

func place_jet() -> void:
	var p := plane.position
	jet.transform = Transform3D(plane.attitude(), p)
	clearance = p.y - maxf(0, bay.height_at(p.x, p.z))

func sync_lights() -> void:
	var darkness := weather.night_amount
	if darkness == last_night:
		return
	bay.facades.set_shader_parameter("night", darkness)
	var night := darkness > 0.5
	if last_night < 0 or night != (last_night > 0.5):
		if regional_city:
			landmarks.set_night(night)
		else:
			coast.set_night(night)
		harbor.set_night(night)
		airport.set_night(night)
	last_night = darkness

func _process(dt: float) -> void:
	if benchmark:
		benchmark.step(self,Time.get_ticks_usec())
		dt = 1.0/60
	if hangar and hangar.visible:
		strain.quiet()
		radio.hold()
		hangar.advance(dt)
		return
	if missions.modal or chart.visible or controls.visible or settings.visible:
		strain.quiet()
		radio.hold()
		return
	sync_lights()
	var playing := cinema.replay
	if cinema.movie:
		dt = cinema.render_movie(get_viewport())
	else:
		cinema.advance(dt)
	cinema.expose(get_viewport())
	if playing and not cinema.replay:
		stop_replay()
	if not cinema.photo and not cinema.replay:
		clock += dt
	var subject := cinema.proxy if cinema.replay else plane
	if cinema.replay:
		jet.transform = Transform3D(subject.attitude(), subject.position)
	if state == CRASH and impact.age < impact.DURATION:
		impact.visible = not cinema.replay
		impact.sound.stream_paused = cinema.photo or cinema.replay
		if not cinema.photo and not cinema.replay:
			impact.advance(dt)
	move_camera(dt)
	ejection.present(self, sortie_time())
	var moving := not cinema.paused if cinema.replay else (state == FLYING and not cinema.photo and not panel.switches.cold)
	var inbound := subject.position.z > Deck.CENTER.z - 165 or subject.position.y < 40
	effects.gear_down = (subject.position.y < 190 and runway.near_field(subject.position)) or (not regional_city and inbound and deck.nearby(subject.position))
	effects.trim.trap = 0.0 if regional_city else deck.hook(subject.position)
	effects.trim.on_deck = not regional_city and deck.on_deck(subject.position)
	# The exposure already contains the integrated effect clocks and wake.
	var visual_dt := 0.0 if cinema.replay else dt
	if cinema.replay and cinema.current:
		cinema.current.apply(self)
	effects.vapor.wind = presentation.wind
	effects.vapor.humidity = clampf(.65 * weather.storm + .35 * weather.precipitation_at(subject.position), 0.0, 1.0)
	effects.update(subject, moving, camera, visual_dt, weather.night_amount > 0.5)
	contrails.present(cinema, effects, camera, weather.night_amount)
	effects.trim.animate(subject, visual_dt if moving else 0.0)
	cannon.present(self,moving)
	# The air breaks away from the wings before they let go.
	var rough := maxf(weather.storm, plane.aero.strain * 1.3 if plane.aero and not cinema.replay else 0.0)
	audio.update(self, subject, moving, rough, dt, deck.launching or deck.arresting)
	strain.present(self, dt)
	if moving and audio.mix.bump > 0 and not cinema.replay and not cinema.tracking:
		var bump := audio.mix.bump
		var shake := Vector3(sin(clock*42),cos(clock*55),0)
		var catapult: bool = deck.launching or deck.arresting
		panel.jolt(camera, shake*(bump if catapult else audio.mix.buffet)*(0.012 if instruments else 0.06))
		# The runway is smooth: about a pixel. Turning the view stays smooth far from the
		# origin, where positions move in steps of 2 mm.
		var tremor := Vector3.ZERO if catapult else shake * audio.mix.tremor * .0009 * panel.poise()
		camera.rotate_object_local(Vector3.RIGHT, tremor.y)
		camera.rotate_object_local(Vector3.UP, tremor.x)
		if pad.device >= 0 and pad.device in Input.get_connected_joypads():
			Input.start_joy_vibration(pad.device,minf(bump*0.42,1),minf(bump*0.18,1),0.07)
	if moving and panel.visible and audio.mix.burner > 0:
		# The afterburner comes through the seat. Leaning in to read, the head is steadier.
		var rumble := audio.mix.rumble(clock) * audio.mix.burner * (1 - .6 * panel.closeness)
		panel.jolt(camera, Vector3(rumble.x, rumble.y, 0) * .0009)
		rumble *= panel.poise()
		camera.rotate_object_local(Vector3.RIGHT, rumble.y * .0014)
		camera.rotate_object_local(Vector3.UP, rumble.x * .001)
	if not cinema.replay:
		life.update(dt)
		if regional_city:
			landmarks.seek(life.elapsed)
	presentation.update(visual_dt)
	bay.set_aircraft_focus(jet.global_position)
	bay.set_traffic_time(coast.elapsed)
	bay.set_street_weather(weather.precipitation_at(camera.global_position),weather.night_amount)
	beacon.visible = show_hud and not cinema.replay and not cinema.photo and not cinema.tracking
	if beacon.visible:
		beacon.refresh(book,camera.position)
	missions.present()
	radio.advance(self, dt)
	hud.queue_redraw()

func sortie_time() -> float:
	return cinema.gun_time if cinema.replay else cannon.rounds.elapsed

func move_camera(dt: float) -> void:
	var hat := Vector2.ZERO
	if not benchmark and not cinema.movie and not cinema.replay and not (panel.switches.active and panel.switches.on_rail()) \
			and (cinema.photo or (state == FLYING and not cinema.tracking)):
		hat = pad.hat()
		if hat != Vector2.ZERO:
			_look_around(hat * 420.0 * dt)
	if state == CRASH and not cinema.replay and not cinema.photo:
		panel.hide()
		cinema.focus_lens(camera)
		if ejection.active:
			jet.show()
			hud.visible = show_hud and ejection.over(sortie_time())
			ejection.frame(camera, bay, sortie_time(), orbit)
			return
		jet.hide()
		hud.visible = show_hud and impact.age > 1.4
		impact.frame(camera, bay)
		return
	if cinema.photo or cinema.replay or (cinema.tracking and state == FLYING):
		panel.visible = false
		jet.visible = state != CRASH or cinema.replay or ejection.active
		hud.visible = show_hud and cinema.shutter == 0 and not cinema.movie
		if formation.shot >= 0 and not cinema.photo and not cinema.replay:
			formation.frame(self, dt)
			return
		if cinema.photo and cinema.drone:
			var axes := Vector3(held(KEY_D)-held(KEY_A),held(KEY_E)-held(KEY_Q),held(KEY_S)-held(KEY_W))
			cinema.drive(camera,bay,axes,held(KEY_SHIFT)>0,dt,flight_bounds,21500.0 if plane.aero else 6500.0)
		if cinema.replay and cannon.lens.frame(camera,cinema.gun_time,bay):
			cinema.focus_lens(camera)
			return
		cinema.frame(camera,ejection.subject(cinema.proxy if cinema.replay else plane, sortie_time()),bay,dt)
		return
	cinema.focus_lens(camera)
	var rush := smoothstep(160, 325, plane.speed)
	var lag := 1.0 - exp(-dt * lerpf(5.2,3.8,rush))
	if state == FLYING and dt > 0:
		var kick := clampf((plane.speed-last_speed)*.045,-.62,.62)
		camera_surge = clampf(camera_surge*exp(-dt*5.2)+kick,-.62,.62)
		last_speed = plane.speed
	chase_frame = chase_frame.slerp(plane.attitude(.27), lag).orthonormalized()
	var inside := instruments and not profile_view
	if not dragging and hat == Vector2.ZERO:
		orbit = panel.settle(orbit, lag) if inside else orbit.lerp(Vector2.ZERO, lag)
	panel.visible = show_hud and inside and state == FLYING
	hud.visible = show_hud and (not inside or state != FLYING)
	var showcase := state == READY and not profile_view and not inside
	var turn := orbit.x
	if showcase:
		var angle: float = 0.02 if regional_city or route >= REGIONAL else [0.375, -0.024, 0.17, 0.77, -0.02, 0.19, 0.055, 0.1, -0.16, 0.055, 0.04, 0.15, -0.5, 0.05, 0.0, 0.05][route]
		turn += angle + 0.10 * sin(clock * 0.14)
	if profile_view:
		turn += 1.49
	var frame := chase_frame
	var offset := Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, -orbit.y)
	var behind := Vector3(0, 6.6, 23.8) if view == 0 else Vector3(0, 12, 35)
	if showcase:
		behind = Vector3(0, 6.1, 21.0) if route != 3 else Vector3(0, 10.1, 27.0)
	if profile_view:
		behind = Vector3(0, 9.5, 37.5)
	var aspect := get_viewport().get_visible_rect().size.aspect()
	# Smooth the lens and lateral displacement independently from attitude:
	# the camera catches up more slowly than a change in bank.
	lens_speed = lerpf(lens_speed, rush, 1.0-exp(-dt*3.2))
	var drift := Vector2(plane.view_bank() * 1.48, -plane.attitude().z.dot(frame.y)*4.0)
	sway = sway.lerp(drift, 1.0-exp(-dt*2.7))
	var phase := clock*41 + 1.8*sin(clock*3.7)
	var vibration := Vector2(sin(phase)+0.4*sin(clock*76.0),sin(phase*1.29))
	vibration *= (.004 + .040*rush + .013*absf(camera_surge)) if state == FLYING else 0.0
	var lens := 35.0 if profile_view else 47.0 + 8.0*lens_speed
	camera.near = 0.045 if inside else 0.25
	if inside:
		lens = 66.0
		var depression := panel.view_depression(effects.trim.airframe)
		if panel.switches.active and panel.switches.on_rail():
			lens = 58.0
			offset = Basis(Vector3.RIGHT, -.39)
		elif depression > 0.0:
			# Keep the displays in view with the higher sightline.
			var near := panel.approach(dt, 60.0, -depression)
			lens = near.x
			offset *= Basis(Vector3.RIGHT, near.y)
	panel.usual = clampf(lens / minf(aspect / 1.45, 1.0), lens, 94)
	camera.fov = minf(panel.usual / panel.magnification, 94)
	jet.visible = not inside and (view != 2 or showcase or profile_view)
	if not jet.visible:
		camera.transform = Transform3D(plane.attitude(1.0 if inside else 0.65) * offset, plane.position)
		camera.translate_object_local(Vector3(vibration.x*.08,vibration.y*.08,camera_surge*.028))
		if panel.visible:
			panel.select_aircraft(effects.trim.airframe)
			panel.fly(self, dt)
		return
	if not profile_view:
		behind += Vector3(sway.x + vibration.x, sway.y + vibration.y, 1.3*lens_speed+camera_surge)
	camera.position = plane.position + frame * offset * behind
	var lift := 2.3 if showcase else (3.4 if view == 0 else 4.8)
	if profile_view:
		lift = 0.9
	var focus := plane.position + frame * offset * Vector3(0, lift, 0)
	camera.look_at(focus, frame.y)
