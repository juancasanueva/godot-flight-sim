extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
var failed := false


func _initialize() -> void:
	call_deferred("test")


func check(ok: bool, label: String) -> void:
	if not ok:
		failed = true
		push_error(label)


func test() -> void:
	exercise(preload("res://models/jet.glb").instantiate())
	for model in Aircraft.PATHS:
		if ResourceLoader.exists(Aircraft.PATHS[model]):
			exercise(Aircraft.create(model))
	quit(1 if failed else 0)


func exercise(jet: Node3D) -> void:
	root.add_child(jet)
	var fx = preload("res://flight/effects.gd").new()
	jet.add_child(fx)
	var trim = fx.trim
	var plane := preload("res://flight/motion.gd").new()
	plane.spawn(Vector3.ZERO, 0)
	var tip: Vector3 = trim.trail_tip
	plane.speed = 325
	plane.throttle = 0
	fx.update(plane, false, null, 0, false)
	if trim.airframe == "Tomcat":
		for part in ["TomcatBody", "TomcatDeck", "TomcatLights"]:
			var skin := jet.get_node(part)
			for side in ["PortWing", "StarboardWing"]:
				var panel := skin.get_node(side) as MeshInstance3D
				var anchor := tip * Vector3(-1 if side == "PortWing" else 1, 1, 1)
				check((panel.transform * anchor).is_equal_approx(trim.tip_flashes[int(anchor.x>0)].position),
					part + ": moving mesh and emitter agree")
		check(trim.trail_tip.x < 7 and trim.trail_tip.z > 8, "Sweep carries trails aft")
		check(trim.port.position.x < 0 and trim.port.position.z > 7, "Lights follow sweep")
		check(trim.tip_flashes[1].position.is_equal_approx(trim.trail_tip), "Strobe follows tip")
		plane.speed = 240
		fx.update(plane, false, null, 0, false)
		check(trim.trail_tip.x > 7 and trim.trail_tip.x < 10, "Intermediate sweep")
	var split: bool = trim.airframe in ["Hornet", "Flanker", "Raptor", "Felon", "Lightning", "Widow", "Rafale"]
	if trim.airframe == "Typhoon":
		check(jet.get_node("TyphoonBody/Brake").rotation.x < -.7, "Dorsal brake deploys at idle")
	elif trim.airframe == "Fishbed":
		for part in ["PortFrontBrake", "StarboardFrontBrake"]:
			check(jet.get_node("FishbedBody/" + part).basis.get_rotation_quaternion().get_angle() > .4, part + " deploys at idle")
	elif trim.airframe == "Kurnass":
		for side in ["Port", "Starboard"]:
			var brake := jet.get_node_or_null("KurnassBody/" + side + "Airbrake") as Node3D
			check(brake and brake.rotation.x > .7, side + ": underwing brake deploys at idle")
	else:
		check(trim.brakes.visible != split, "Idle deploys conventional panels unless using rudders")
	for paint in trim.paints:
		if trim.local_body:
			check(paint.get_shader_parameter("braking") == 1.0, "Full braking at speed")
			check(paint.get_shader_parameter("landing") == 0.0, "Flaps up at speed")
	plane.speed = 70
	plane.roll = .45
	fx.gear_down = true
	trim.extension = 1.0 # Not every gear is down within a second.
	fx.update(plane, false, null, 1, false)
	check(not trim.brakes.visible, "Panels close on approach")
	if trim.local_body:
		for paint in trim.paints:
			check(paint.get_shader_parameter("landing") == 1.0, "Approach flaps")
			check(paint.get_shader_parameter("rudder") > 0, "Bank affects every paint surface")
	else:
		check(trim.tabs[0].rotation.x > 0 and trim.tabs[1].rotation.x > 0, "Flaperon droop")
	plane.spawn(Vector3.ZERO, 0)
	fx.update(plane, false, null, 0, false)
	check(trim.trail_tip.is_equal_approx(tip), "Seeking back restores wingtip without drift")
	trim.pedals = 1.0
	fx.update(plane, false, null, 0, false)
	check(trim.finish.get_shader_parameter("rudder") > 0, "Pedals move rudder at zero bank")
	if trim.local_body:
		check(trim.finish.get_shader_parameter("aileron") == 0.0, "Pedals leave ailerons alone")
	jet.free()
