extends SceneTree

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	check_aircrew()
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects = preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	var trim = effects.trim
	var plane = preload("res://flight/motion.gd").new()
	var strip = preload("res://flight/runway.gd").new()
	strip.start(plane, false)
	check(trim.has_method("animate"), "Expected independent aircraft rig")
	if failed:
		quit(1)
		return

	var weather = preload("res://sky/weather.gd").new()
	root.add_child(weather)
	var bay = preload("res://scenery/bay.gd").new()
	trim.environment(weather, bay)
	weather.set_hour(14.0)
	trim.update(0.13, true, 0, false)
	trim.animate(plane, 0.13)
	for material in [trim.finish, trim.glass]:
		check(material.get_shader_parameter("field") == weather.atmosphere.get_shader_parameter("field")
			and material.get_shader_parameter("sun") == weather.direction, "Shared sky and sunlight")
	check(trim.glass.get_shader_parameter("bay") == bay.BAY, "Reflected landscape")
	for leg in trim.gear.get_children():
		var door: Node3D = trim.get_node(String(leg.name).replace("Gear","Door"))
		check(absf(door.rotation.z) < 0.4 and absf(leg.rotation.x) > 1, "Door opens before extension")
		if leg.visible:
			var folded := leg.get_node("Wheel") as MeshInstance3D
			check(absf(folded.global_position.x) < 0.7, "Tire tucks inside hull, not through wing")
	trim.update(1, true, 0, false)
	plane.speed = 43
	trim.animate(plane, 0.25)
	var hull := jet.get_node("jet")
	check(hull.position.y < -0.035 and is_equal_approx(plane.position.y, strip.FLOOR), "Visual squat only")
	for leg in trim.gear.get_children():
		var wheel := leg.get_node("Wheel") as MeshInstance3D
		check(absf(wheel.rotation.x) > 0.01, "Rolling wheel")
		check(absf(wheel.global_position.y - wheel.get_aabb().size.y*0.5 + 2.0) < 0.002,
			"Round tire stays on pavement while compressed")
		check(leg.get_node("Strut").scale.y < 1, "Loaded suspension")

	plane.position.y = 950
	plane.roll = 1.0
	trim.pose(0, plane.roll)
	trim.animate(plane, 1)
	check(absf(hull.position.y) < 0.001, "Suspension unloads in flight")
	for side in ["Port", "Starboard"]:
		var wing := jet.get_node(side + "Wing")
		var tab := jet.get_node(side + "Tab")
		check(signf(wing.position.x)*wing.rotation.z > 0.01
			and is_equal_approx(wing.rotation.z, tab.rotation.z), "Outboard wing and tab rise together")
	var pilot := jet.get_node("Pilot")
	var head := pilot.get_node("Helmet")
	check(absf(head.rotation.y) > 0.15 and absf(pilot.rotation.z) > 0.01, "Pilot leans into turn")
	plane.roll = 0
	trim.pose(0, 0)
	trim.animate(plane, 1)
	check(is_zero_approx(jet.get_node("PortWing").rotation.z), "Wing relaxes on rollout")
	check(absf(head.rotation.y) < 0.15 and absf(pilot.rotation.z) < 0.01, "Pilot looks ahead")
	bay.free()
	print("Flight rig: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_aircrew() -> void:
	const Aircraft := preload("res://flight/airframe/aircraft.gd")
	var rigs := [preload("res://models/jet.glb").instantiate()]
	for aircraft in Aircraft.available():
		rigs.append(Aircraft.create(aircraft))
	var crew := preload("res://models/aircrew.glb").instantiate()
	for model in rigs:
		root.add_child(model)
		var seats := [model.get_node("Pilot")]
		var heads := [model.get_node("Helmet")]
		if model.has_node("RearPilot"):
			seats.append(model.get_node("RearPilot"))
			heads.append(model.get_node("RearHelmet"))
		var necks := []
		for i in seats.size():
			necks.append(heads[i].position - seats[i].position)
		model.add_child(preload("res://flight/effects.gd").new())
		for i in seats.size():
			var body: MeshInstance3D = seats[i]
			var helmet: MeshInstance3D = heads[i]
			check(helmet.get_parent() == body and helmet.position.is_equal_approx(necks[i]),
				"Detailed crew retain the aircraft's neck pivot")
			check(body.mesh == crew.get_node("FlightSuit").mesh and
				helmet.mesh == crew.get_node("FlightHelmet").mesh,
				"All seats use the shared Blender suit and helmet")
		model.free()
	crew.free()
