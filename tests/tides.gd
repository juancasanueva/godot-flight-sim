extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func check_air_traffic(life, paint: ShaderMaterial) -> void:
	var jets := "res://models/regional.glb::"
	var helis := "res://models/helicopter.glb::"
	check(life.flights.get_child_count() == 2, "Both regional flights")
	for jet in life.flights.get_children():
		check(jet.mesh.resource_path.begins_with(jets) and jet.mesh.get_surface_count() == 1,
				"Bundled regional aircraft")
		check(jet.material_override == paint, "Regional aircraft lighting")
	check(life.helicopters.size() == 3, "All helicopter orbits")
	for craft in life.helicopters:
		var main := craft.get_node("MainRotor") as MeshInstance3D
		var tail := craft.get_node("TailRotor") as MeshInstance3D
		check(main.position.is_equal_approx(Vector3(0, 2.398, 0))
				and main.basis.y.is_equal_approx(Vector3.UP), "Main shaft alignment")
		check(tail.position.is_equal_approx(Vector3(0.422, 2.075, 8.506))
				and tail.basis.x.is_equal_approx(Vector3.RIGHT), "Tail shaft alignment")
		for part in [craft, main, tail]:
			check(part.mesh.resource_path.begins_with(helis) and part.mesh.get_surface_count() == 1,
					"Bundled helicopter and rotors")
			check(part.material_override == paint, "Helicopter lighting")
		check(main.mesh != tail.mesh, "Distinct main and tail rotors")


func test() -> void:
	var game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	var life = game.get_node_or_null("BayLife")
	if not life:
		push_error("Missing bay life")
		quit(1)
		return

	var field = game.airport
	check_air_traffic(life, game.harbor.paint)
	game.weather.set_hour(7.0)
	life.update(0)
	var first: Vector3 = field.liner.position
	check(field.liner.visible, "Morning service")
	var helicopter: Vector3 = life.helicopters[0].position
	var main = life.helicopters[0].get_child(0)
	var tail = life.helicopters[0].get_child(1)
	var hub: Transform3D = main.transform
	var shaft: Transform3D = tail.transform
	var gulls: Vector3 = life.flocks[0].position
	life.update(2)
	check(life.helicopters[0].position.distance_to(helicopter) > 25, "Helicopter orbit")
	check(not main.basis.is_equal_approx(hub.basis) and main.position == hub.origin,
			"Main rotor spins about its hub")
	check(not tail.basis.is_equal_approx(shaft.basis) and tail.position == shaft.origin,
			"Tail rotor spins about its shaft")
	life.update(-2)
	check(main.transform.is_equal_approx(hub) and tail.transform.is_equal_approx(shaft),
			"Both rotors rewind with the flight clock")
	life.update(2)
	check(life.flocks[0].position.distance_to(gulls) > 6, "Gulls in flight")

	game.weather.set_hour(2.0)
	life.update(0)
	check(not field.liner.visible and not field.shuttle.visible, "Overnight break")
	var sparse: float = game.coast.traffic.get_shader_parameter("density")
	var speed: float = game.harbor.commute
	game.weather.set_hour(17.5)
	life.update(0)
	check(game.coast.traffic.get_shader_parameter("density") > sparse, "Rush hour traffic")
	check(game.harbor.commute < speed, "Bridge slows during the commute")
	check(game.coast.junctions > 100, "Signal phases assigned to block ends")
	check(game.bay.facades.get_shader_parameter("hour") == 17.5, "Evening windows")
	game.weather.set_hour(7.0)
	life.update(0)
	check(field.liner.visible and first.is_equal_approx(field.liner.position), "Repeatable timetable")

	var fleet = game.harbor.fleet
	var yacht = fleet.get_node("Sail_1")
	# Advance the freighter to the first bend, then hold a stern sample
	# across the next twelve seconds of the turn.
	game.harbor._process(670)
	var initial: Vector3 = yacht.position
	var wake = fleet.get_child(0).get_node("Trail")
	game.harbor._process(1)
	var point: Vector3 = wake.history.front().origin
	for i in 12:
		game.harbor._process(1)
	check(wake.history[12].origin == point, "Wake persists in world coordinates")
	check(wake.history[12].basis != wake.history.front().basis, "Wake follows the turn")
	check(yacht.position.distance_to(initial) > 30, "Sailing fleet under way")
	var poses = game.weather.ocean.get_shader_parameter("vessels")
	check(poses.size() == fleet.get_child_count() and
			is_equal_approx(poses[0].x, fleet.get_child(0).position.x), "Reflections follow vessels")
	life.set_quality(0)
	check(game.weather.ocean.get_shader_parameter("quality") == 0, "Reduced ocean shading")
	life.set_quality(2)
	check(game.weather.ocean.get_shader_parameter("quality") == 2, "Full ocean shading")
	print("Tides and city life: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
