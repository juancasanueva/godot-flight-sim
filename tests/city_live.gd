extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("test")


func test() -> void:
	var game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	var harbor = game.harbor
	for hour in [22,12,2,10]:
		game.weather.set_hour(hour)
		game.sync_lights()
		check(game.coast.paint.get_shader_parameter("night") == harbor.paint.get_shader_parameter("night"),
			"Shared paint follows daylight on both sides of the waterfront")
	var yacht = harbor.fleet.get_node("Sail_1")
	game.weather.set_weather(0)
	harbor.seek(10, 10)
	var calm: Vector4 = harbor.ocean.get_shader_parameter("pacific")
	game.weather.set_weather(2)
	var initial: Transform3D = yacht.transform
	harbor.seek(10, 10)
	check(initial.is_equal_approx(yacht.transform), "Waves follow weather even before the next physics tick")
	var start: Transform3D = yacht.transform
	harbor.seek(13, 13)
	check(not is_equal_approx(start.origin.y, yacht.position.y) and
			not start.basis.y.is_equal_approx(yacht.basis.y), "Cutter rides the swell")
	harbor.seek(10, 10)
	check(start.is_equal_approx(yacht.transform), "Replay recovers vessel motion")
	for material in [harbor.ocean, harbor.spray, harbor.wash]:
		var swell: Vector4 = material.get_shader_parameter("pacific")
		check(material.get_shader_parameter("sea_time") == 10.0 and
				material.get_shader_parameter("storm") == 1.0 and
				swell.w > calm.w and swell.z == calm.z, "Storm raises waves without a phase jump")

	var flights = game.life.get_node_or_null("CivilFlights")
	check(flights != null and flights.get_child_count() >= 2, "Civilian flights above the bay")
	if flights:
		for plane in flights.get_children():
			var first: Transform3D = plane.transform
			game.life.update(1)
			var travel: Vector3 = plane.position - first.origin
			check(travel.length() > 80 and travel.normalized().dot(-first.basis.z) > 0.99,
					"Flight follows its heading")
			game.life.elapsed -= 1
			game.life.update(0)
			check(first.is_equal_approx(plane.transform), "Flight returns on rewind")

	var count := 0
	for batch in game.coast.get_node("Traffic").get_children():
		count += batch.multimesh.instance_count
	check(count > 4250 and harbor.traffic.instance_count > 250, "Denser street and bridge traffic")
	for darkness in [0.85, 0.0]:
		game.bay.set_street_weather(0.65, darkness)
		for region in ["CityFreeway", "AirportFreeway"]:
			var road = game.bay.get_node(region)
			var surface = road.mesh.surface_get_material(0)
			var cars = road.get_node("FreewayTraffic").material_override
			check(surface.get_shader_parameter("night") == darkness and
					surface.get_shader_parameter("wetness") == 0.65 and
					cars.get_shader_parameter("night") == darkness, "Freeway light and rain response")

	print("Bay motion and lighting: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
