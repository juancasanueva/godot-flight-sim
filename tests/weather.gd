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
	root.add_child(Camera3D.new())
	if not sky.has_method("set_hour") or not sky.has_method("set_weather"):
		push_error("Missing continuous time or weather controls")
		quit(1)
		return
	sky.set_process(false)
	sky.visibility_at(Vector3.ZERO)
	check(absf(sky.env.fog_density - 0.000046) < 0.0000001, "Default regional fair-weather density")
	var terrain := ShaderMaterial.new()
	terrain.shader = preload("res://scenery/ground.gdshader")
	sky.light_ground(terrain)
	sky.set_sun(9.0, true)
	check(sky.sunlight.global_basis.z.x > 0.0, "Manual morning direction")
	for crossing in [6.0, 18.0, 24.0]:
		sky.set_hour(crossing - 0.001)
		var before: Vector3 = sky.sunlight.global_basis.z
		var energy: float = sky.sunlight.light_energy
		sky.set_hour(crossing + 0.001)
		check(before.distance_to(sky.sunlight.global_basis.z) < 0.003, "Abrupt sun direction")
		check(absf(energy - sky.sunlight.light_energy) < 0.01, "Abrupt lighting")
	sky.set_hour(18.0)
	check(sky.night_amount > 0 and sky.night_amount < 1, "Twilight")
	for material in [sky.atmosphere, sky.cloud_tops, sky.ocean, sky.marine, terrain]:
		check(material.get_shader_parameter("night") == sky.night_amount, "Night binding")
		check(material.get_shader_parameter("field") == sky.atmosphere.get_shader_parameter("field"), "Shared noise")
	sky.set_hour(-0.05)
	sky.cycling = true
	sky._process(1.0)
	check(is_equal_approx(sky.hour, 0.05) and sky.night_amount == 1, "Cycle past midnight")
	sky.cycling = false
	sky.set_hour(12)
	sky.env.volumetric_fog_enabled = false
	var clear_density: float = sky.env.fog_density
	sky.set_weather(1)
	sky._process(1.0)
	check(sky.hour == 12 and sky.night_amount == 0, "Manual time held")
	check(sky.condition == 1 and sky.rain.visible and sky.env.fog_density > clear_density, "Rain")
	check(not sky.bolt.visible and not sky.env.volumetric_fog_enabled, "Ordinary rain, independent fog")
	sky.set_weather(2)
	for i in 180:
		sky._process(1.0/60)
		if sky.bolt.visible:
			break
	check(sky.bolt.visible and sky.atmosphere.get_shader_parameter("flash") > 0.0, "Lightning")
	sky.set_weather(0)
	check(not sky.rain.visible and not sky.bolt.visible and sky.env.fog_density == clear_density, "Clear reset")
	check(sky.atmosphere.get_shader_parameter("flash") == 0.0, "No lingering flash")
	print("Weather checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
