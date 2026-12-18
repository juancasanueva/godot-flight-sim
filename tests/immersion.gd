extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	var game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	var view = game.get("presentation")
	if not view:
		push_error("Missing weather and lens presentation")
		quit(1)
		return
	var sky = game.weather
	var glass: ShaderMaterial = game.panel.glass
	game.start(5, game.FLYING)
	sky.set_hour(17.5)
	sky.set_weather(1)
	view.update(0.1)
	var slow: float = glass.get_shader_parameter("travel")
	check(glass.get_shader_parameter("airspeed") == game.plane.speed, "Canopy beads at rest")
	check(view.wetness > 0 and game.airport.lights.visible, "Rain enables runway lights")
	for mat in game.airport.pavement:
		check(mat.get_shader_parameter("wetness") == view.wetness, "Wet runway and taxiways")
	check(not view.spray.visible, "No spray at rest")
	game.plane.speed = 85
	view.update(0)
	check(glass.get_shader_parameter("airspeed") == 85.0 and glass.get_shader_parameter("travel") == slow,
		"Airflow changes the water shape without jumping the animation clock")
	view.update(0.1)
	check(view.spray.visible, "Wet takeoff spray")
	check(view.optics.get_shader_parameter("rush") > 0, "Motion blur follows speed")
	game.cinema.photo = true
	view.update(0.1)
	check(view.optics.get_shader_parameter("rush") == 0, "No blur in photo mode")
	game.cinema.photo = false
	check(glass.get_shader_parameter("rain") > 0 and glass.get_shader_parameter("travel") > slow*2, "Canopy slipstream")
	var gust: Vector3 = view.wind
	var rain: float = glass.get_shader_parameter("rain")
	sky._process(9)
	view.update(0.1)
	check(view.wind.y != gust.y and view.wind.x != gust.x and view.wind.z != 0, "Wind and turbulence")
	check(glass.get_shader_parameter("rain") != rain, "Rain band travels past the aircraft")
	var canopy: float = glass.get_shader_parameter("rain")
	game.camera.position = Vector3(9000,120,0)
	view.update(0)
	check(is_equal_approx(sky.drops.get_shader_parameter("intensity"), sky.local_rain_at(game.camera.position)*0.88)
		and glass.get_shader_parameter("rain") == canopy, "Local streaks follow the camera, glass follows the jet")
	game.start(6, game.FLYING)
	view.update(0.1)
	check(not view.spray.visible, "No spray in the air")
	for i in 2000:
		game.runway.step(game.plane, 1.0/60, Vector3.ZERO, -1.0)
		if game.runway.landed:
			break
	game.place_jet()
	view.update(0.1)
	check(game.runway.landed and view.spray.visible, "Landing spray")
	sky.set_weather(0)
	view.update(0.1)
	check(view.wind == Vector3.ZERO and view.wetness == 0 and not view.spray.visible, "Clear reset")
	var sea_level: float = sky.env.fog_density
	game.camera.position.y = 3500
	view.update(0.1)
	check(sky.env.fog_density < sea_level, "Less haze in the clear gap")
	var peak := 0.0
	for x in range(-8000, 17000, 300):
		game.camera.position = Vector3(x, 1890, 0)
		view.update(0.1)
		peak = maxf(peak, sky.env.fog_density)
	check(peak > sea_level*30, "Low visibility inside cloud")
	game.camera.position.y = 5400
	view.update(0.1)
	check(sky.env.fog_density < sea_level and sky.env.fog_sky_affect == 0, "Cloud exit")
	game.camera.look_at(game.camera.position + sky.direction*100)
	view.update(0.1)
	check(view.optics.get_shader_parameter("glint") > 0, "Daylight lens flare")
	sky.set_hour(23)
	view.update(0.1)
	check(view.optics.get_shader_parameter("glint") == 0, "No moon flare")
	check(game.camera.attributes != null and game.camera.attributes.auto_exposure_enabled, "Auto exposure")
	check(sky.env.ssao_light_affect > 0 and view.lens.z_index < game.hud.z_index, "Contact shading and clean HUD")
	# Pose the displayed jet independently of the live plane, as in replay.
	game.jet.transform = Transform3D(Basis(Vector3.FORWARD, 0.6), Vector3(-8000, 12, 0))
	game.jet.show()
	view.set_quality(0)
	view.update(0)
	check(not view.lens.visible and not sky.env.ssao_enabled, "Performance")
	check(sky.ocean.get_shader_parameter("aircraft_tip") == Vector3.ZERO, "No aircraft trace on Performance")
	var budget: int = sky.atmosphere.get_shader_parameter("samples")
	view.set_quality(2)
	view.update(0)
	check(view.lens.visible and sky.env.ssao_enabled and sky.atmosphere.get_shader_parameter("samples") > budget, "Ultra")
	check(sky.ocean.get_shader_parameter("aircraft_origin") == game.jet.global_position
		and sky.ocean.get_shader_parameter("aircraft_right") == game.jet.global_basis.x
		and sky.ocean.get_shader_parameter("aircraft_aft") == game.jet.global_basis.z
		and sky.ocean.get_shader_parameter("aircraft_tip") == game.effects.trim.starboard.position,
		"Reflection follows the displayed airframe, bank and wing pose")
	check_shadow_reach(sky.sunlight, 3200)
	view.set_quality(1)
	view.update(0)
	check(view.quality == 1, "Balanced")
	check_shadow_reach(sky.sunlight, 2300)
	check(sky.ocean.get_shader_parameter("aircraft_tip") == game.effects.trim.starboard.position,
		"Balanced retains the low pass reflection")
	game.jet.hide()
	view.update(0)
	check(sky.ocean.get_shader_parameter("aircraft_tip") == Vector3.ZERO, "No stale silhouette for a hidden jet")
	print("Immersion: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_shadow_reach(sun: DirectionalLight3D, reach: float) -> void:
	var near_end := sun.directional_shadow_split_1 * sun.directional_shadow_max_distance
	var middle_end := sun.directional_shadow_split_2 * sun.directional_shadow_max_distance
	check(sun.shadow_enabled and sun.directional_shadow_blend_splits
		and sun.directional_shadow_max_distance == reach
		and near_end >= 40 and near_end <= 46 and middle_end >= 150 and middle_end <= 210,
		"Near cascades cover chase views and approach detail without losing distant shadows")
