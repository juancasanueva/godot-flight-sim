extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var cockpit = load("res://flight/cockpit/interior.gd").new()
	root.add_child(cockpit)
	if not cockpit.has_method("select_aircraft"):
		push_error("Missing aircraft-specific cockpit selection")
		quit(1)
		return
	var layouts := {}
	var sounds := {}
	var responses := {}
	var atlas = cockpit.atlas
	var voices = load("res://flight/pilot/voices.gd")
	for aircraft in ["Falcon", "Hornet", "Eagle", "Strike", "Tomcat", "Flanker", "Fulcrum", "Flagon", "Warthog", "Raptor", "Felon", "Lightning", "Widow", "Kurnass", "Gripen", "Typhoon", "Mirage"]:
		cockpit.select_aircraft(aircraft)
		var dash = cockpit.dashboard
		cockpit.select_aircraft(aircraft)
		check(cockpit.dashboard == dash and cockpit.atlas == atlas, "Stable mounts and live atlas")
		var signature := []
		for part: GeometryInstance3D in dash.find_children("*", "GeometryInstance3D", false, false):
			signature.append(part.get_aabb())
			signature.append(part.transform)
		check(not signature.is_empty() and not layouts.has(signature), aircraft + " has unique 3D geometry")
		layouts[signature] = true
		if aircraft in ["Flanker", "Raptor", "Felon", "Lightning", "Widow", "Gripen", "Typhoon"]:
			check(cockpit.panel.digital and dash.screens.get_surface_count() == 4,
				aircraft + " uses a digital instrument panel")
		if aircraft in ["Tomcat", "Kurnass", "Mirage"]:
			check(not cockpit.panel.digital and dash.screens.get_surface_count() == 4,
				aircraft + " mounts both analog dials and auxiliary displays")
		var voice = voices.for_aircraft(aircraft)
		check(voice.response > 0 and not responses.has(voice.response), aircraft + " power response")
		responses[voice.response] = true
		for clip in [voice.startup, voice.engine, voice.exhaust]:
			var samples: PackedByteArray = clip.data
			var peak := 0
			for i in range(0, samples.size(), 128):
				peak = maxi(peak, absi(samples.decode_s16(i)))
			check(peak > 1000 and peak < 32767 and not sounds.has(hash(samples)), aircraft + " distinct PCM")
			sounds[hash(samples)] = true
		check(voice.startup.loop_mode == AudioStreamWAV.LOOP_DISABLED and
			voice.engine.loop_mode == AudioStreamWAV.LOOP_FORWARD, "Single start and continuous idle")
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects = load("res://flight/effects.gd").new()
	jet.add_child(effects)
	var plane = load("res://flight/motion.gd").new()
	plane.spawn(Vector3.ZERO, 0)
	plane.speed = 250
	plane.roll = 0.6
	var camera := Camera3D.new()
	root.add_child(camera)
	effects.update(plane, true, camera, 0.04, false)
	var dry: float = effects.trim.vapor.get_shader_parameter("strength")
	var dim: float = effects.spill.light_energy
	plane.throttle = 1.0
	effects.vapor.humidity = 1.0
	effects.update(plane, true, camera, 0.04, false)
	var wet: float = effects.trim.vapor.get_shader_parameter("strength")
	check(wet > dry and is_equal_approx(effects.vapor.history.front().alpha, wet),
		"Humid turns intensify both the mist and the trail")
	plane.roll = 0
	check(effects.vapor.condensation(plane) == 0, "Level flight clears even in the rain")
	check(effects.spill.light_energy > dim, "Flame lights nearby surfaces at high power")
	var bright: float = effects.spill.light_energy
	effects.update(plane, false, camera, 0.5, false)
	check(effects.spill.light_energy == bright, "Photo mode freezes reflected light")
	effects.plume.hide()
	check(not effects.spill.is_visible_in_tree(), "Hiding the flame hides its light")
	await process_frame
	print("Aircraft live: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
