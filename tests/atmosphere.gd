extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	var sky = load("res://sky/weather.gd").new()
	root.add_child(sky)
	var camera := Camera3D.new()
	camera.far = 60000
	camera.position = Vector3(-1550, 260, -160)
	root.add_child(camera)
	sky.set_process(false)
	if not sky.has_method("set_day"):
		push_error("Missing solar calendar")
		quit(1)
		return

	sky.set_hour(17.65)
	check(sky.direction.x < -0.95 and sky.direction.y > 0 and sky.direction.y < 0.14, "Default dusk")
	sky.set_day(172)
	sky.set_hour(12)
	check(absf(rad_to_deg(asin(sky.direction.y))-75.6) < 0.5, "June solstice at the Gate")
	var noon: float = sky.marine.get_shader_parameter("inflow")
	sky.set_day(355)
	check(absf(rad_to_deg(asin(sky.direction.y))-28.7) < 0.5 and sky.direction.z > 0, "Winter noon")
	sky.set_hour(7)
	check(sky.night_amount > 0.5, "Winter dawn")
	sky.set_day(172)
	check(sky.direction.x > 0 and sky.direction.z < 0 and sky.night_amount == 0, "Summer dawn in northeast")
	check(sky.marine.get_shader_parameter("inflow") > noon, "Morning marine layer")
	sky.set_day(366)
	check(sky.day_of_year == 365, "Calendar upper bound")
	sky.set_day(0)
	check(sky.day_of_year == 1, "Calendar lower bound")

	sky.set_day(264)
	sky.set_weather(1)
	var dry := 0
	var downpour := 0
	var flank := Vector3.ZERO
	for x in range(-3600,3601,100):
		var pt := Vector3(x,0,0)
		var water: float = sky.local_rain_at(pt)
		if water == 0:
			dry += 1
		elif water > 0.4:
			downpour += 1
		elif water > 0.1 and water < 0.3:
			flank = pt
	check(dry >= 5 and downpour >= 5, "Dry breaks and downpours within one front")
	check(flank != Vector3.ZERO and is_equal_approx(sky.local_rain_at(flank),
		sky.local_rain_at(flank+Vector3(160,1000,-60))), "Continuous tilted rain column")
	check(sky.local_rain_at(flank+Vector3(256,1600,-96)) == 0, "Rain tapers into the cloud base")
	check(sky.local_rain_at(Vector3(12200,146,23759)) > 0.1, "Dusk arrival starts in rain")
	check(is_equal_approx(sky.rain_at(Vector3.ZERO),0.55*0.78), "Existing rain band for flight handling")
	var peak := 0.0
	var low := 1.0
	for x in range(-8000,16000,200):
		var wet: float = sky.shower_at(Vector3(x,0,0))
		peak = maxf(peak,wet)
		low = minf(low,wet)
	check(peak-low > 0.32, "Distinct shower cores and gaps")
	var source: float = sky.shower_at(Vector3.ZERO)
	var edge: float = sky.local_rain_at(flank)
	sky._process(10)
	check(is_equal_approx(edge,sky.local_rain_at(flank-Vector3(130,0,0)))
		and not is_equal_approx(edge,sky.local_rain_at(flank)), "Rain edge travels with the curtain")
	check(is_equal_approx(source,sky.shower_at(Vector3(-130,0,0))), "Shear follows the low deck")
	for mat in [sky.curtain,sky.marine,sky.atmosphere,sky.cloud_tops]:
		check(mat.get_shader_parameter("drift") == sky.drift, "Synchronized fog, clouds and showers")
		check(mat.get_shader_parameter("field") == sky.atmosphere.get_shader_parameter("field"), "One noise field")
		check(mat.get_shader_parameter("sun").is_equal_approx(sky.direction), "One light direction")
	check(sky.showers.visible and sky.curtain.get_shader_parameter("bow") > 0.5, "Sunlit rain")
	camera.look_at(camera.position - sky.direction*200 + Vector3.UP*100)
	for i in 5:
		await process_frame
	sky.set_hour(23)
	check(sky.curtain.get_shader_parameter("bow") == 0, "No rainbow at night")
	sky.set_weather(0)
	check(not sky.showers.visible, "No curtains in fair weather")
	print("Atmosphere: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
