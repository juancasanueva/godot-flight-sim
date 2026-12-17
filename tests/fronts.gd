extends SceneTree

class Flight extends Node3D:
	var weather := preload("res://sky/weather.gd").new()
	var monitor := preload("res://flight/settings/monitor.gd").new()
	var settings := preload("res://flight/settings/preferences.gd").new()
	var presentation := preload("res://sky/immersion/presentation.gd").new()

var failed := false
var camera := Camera3D.new()

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	var game := Flight.new()
	root.add_child(game)
	var sky = game.weather
	game.add_child(sky)
	sky.set_process(false)
	game.add_child(game.monitor)
	game.monitor.set_process(false)
	game.add_child(game.settings)
	game.add_child(game.presentation)
	game.presentation.game = game
	game.presentation.add_child(game.presentation.lens)
	game.presentation.add_child(game.presentation.spray)
	root.add_child(camera)
	camera.far = 60000
	camera.fov = 54
	camera.position = Vector3(-1100,260,-200)
	camera.look_at(Vector3(6000,320,-1000))
	gpu_budget(game)
	await weather_pass(sky)
	print("Fronts: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func gpu_budget(game: Flight) -> void:
	var monitor := game.monitor
	game.settings.values[2] = 1 # 60 Hz
	var viewport := game.get_viewport()
	game.presentation.set_quality(1)
	monitor.configure()
	for i in 8:
		monitor.record_gpu_time(500 if i == 0 else 16,0.05,true)
	check(game.presentation.cloud_samples == 30, "Reject a slow frame and CPU stalls under the GPU budget")
	for i in 7:
		monitor.record_gpu_time(32,0.05,false)
	for i in 5:
		monitor.record_gpu_time(32,0.05,true)
	check(game.presentation.cloud_samples == 30, "Replay timings do not count toward live overload")
	monitor.configure()
	for i in 16:
		monitor.record_gpu_time(32,0.05,true)
	check(game.presentation.cloud_samples == 16 and viewport.scaling_3d_scale == 1, "Cut clouds before resolution on a large overrun")
	for i in 2:
		monitor.adapt(32)
	check(is_equal_approx(viewport.scaling_3d_scale,0.9), "Sustained severe overload cuts ten scale points")
	for i in 2:
		monitor.adapt(17.2)
	check(is_equal_approx(viewport.scaling_3d_scale,0.85), "Small sustained misses of 60 FPS cost only five points")
	for i in 3:
		monitor.adapt(5)
	check(is_equal_approx(viewport.scaling_3d_scale,0.9) and game.presentation.cloud_samples == 16, "Recover scale gradually before adding cloud samples")
	for preset in 3:
		game.presentation.set_quality(preset)
		monitor.configure()
		var sky := game.weather
		var ceiling: int = [18,30,44][preset]
		monitor.adapt(32)
		monitor.adapt(16)
		monitor.adapt(0)
		check(sky.atmosphere.get_shader_parameter("samples") == ceiling, "Reject isolated GPU spike")
		for i in 12:
			monitor.adapt(32)
		var lower: int = sky.atmosphere.get_shader_parameter("samples")
		check(is_equal_approx(viewport.scaling_3d_scale,0.6), "Sustained severe overload stops at the resolution floor")
		check(lower == [12,16,22][preset], "Sustained overload lowers cloud cost to the preset floor")
		check(sky.cloud_tops.get_shader_parameter("samples") == lower, "Both passes use the same budget")
		monitor.adapt(5)
		check(sky.atmosphere.get_shader_parameter("samples") == lower, "Wait for sustained headroom")
		for i in 40:
			monitor.adapt(5)
		check(sky.atmosphere.get_shader_parameter("samples") == ceiling, "Recover to preset ceiling")
	game.settings.values[2] = 0
	monitor.configure()
	for i in 10:
		monitor.adapt(32)
	check(game.weather.cloud_tops.get_shader_parameter("samples") == 44, "Manual samples held")
	check(is_equal_approx(viewport.scaling_3d_scale,1.0), "Off holds manual resolution")
	game.presentation.set_quality(1)

func weather_pass(sky) -> void:
	sky.seek_weather(0,7,1,true)
	var wet: float = sky.precipitation_at(Vector3.ZERO)
	check(sky.local_rain_at(Vector3.ZERO) > 0 and sky.local_rain_at(Vector3(-600,0,0)) == 0, "Rain and a nearby dry break")
	sky.visibility_at(Vector3.ZERO)
	var haze: float = sky.env.fog_density
	var light: float = sky.sunlight.light_energy
	check(sky.front_at(Vector3.ZERO) > 0.9 and sky.front_at(Vector3(9000,0,0)) < 0.1, "Bay-wide front")
	await capture("showers")
	sky.seek_weather(700,7,1,true)
	sky.visibility_at(Vector3.ZERO)
	check(sky.rain_at(Vector3.ZERO) > wet*0.5, "Weather visuals do not scale the arcade wind band")
	check(sky.precipitation_at(Vector3.ZERO) < wet*0.45 and sky.env.fog_density < haze, "Clearing behind the front")
	check(sky.sunlight.light_energy > light, "Sun returns in the wake of a front")
	check(is_equal_approx(sky.precipitation_at(Vector3(-9100,0,0)),wet), "Advection with the lower deck")
	check(sky.local_rain_at(Vector3(-9700,0,0)) == 0, "The dry break travels with the showers")
	sky.seek_weather(0,7,0,false)
	check(not sky.rain.visible and not sky.env.volumetric_fog_enabled and sky.precipitation_at(Vector3.ZERO) == 0, "Manual fair reset")
	await capture("ridges")
	for altitude in [1890,4600]:
		var peak := 0.0
		var center := Vector3.ZERO
		for x in range(-8000,16000,125):
			var eye := Vector3(x,altitude,0)
			sky.visibility_at(eye)
			if sky.cloud_amount > peak:
				center = eye
				peak = sky.cloud_amount
		camera.position = center
		sky.visibility_at(center)
		check(peak > 0.8 and sky.env.fog_sky_affect == 0, "Cloud interiors preserve shading")
		await capture("deck%d" % altitude)
	sky.visibility_at(Vector3(0,3500,0))
	check(sky.cloud_amount == 0.0 and sky.env.fog_sky_affect == 0, "Clear between decks")
	var strike := Vector3(1100,1820,-3000)
	sky.seek_weather(8,19,2,false,0.02,strike)
	check(sky.bolt.visible and sky.bolt.global_position == strike and sky.bolt.delay == 0, "Seek lightning silently")
	sky.seek_weather(0,7,1,true)
	check(not sky.bolt.visible and sky.precipitation_at(Vector3.ZERO) == wet, "Scrub back to rain")
	for mat in [sky.atmosphere,sky.cloud_tops,sky.curtain,sky.drops,sky.shafts]:
		check(mat.get_shader_parameter("drift") == 0.0, "All weather passes use replay time")

func capture(label: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	for i in 8:
		await process_frame
	var folder := OS.get_environment("BAY_CAPTURE")
	if not folder.is_empty():
		root.get_texture().get_image().save_png(folder.path_join(label+".png"))
