extends "res://tests/lighting.gd"

const Stream := preload("res://scenery/world/stream.gd")


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	var sky = game.weather
	sky.set_process(false)
	sky.seek_weather(71, 12, 2, true)
	game._process(0.01)
	var expected: Vector2 = sky.ground.get_shader_parameter("front_cycle")
	var trim = game.effects.trim
	for mat in [trim.paints[0], trim.glass]:
		check(expected != Vector2.ZERO and mat.get_shader_parameter("front_cycle") == expected,
			"Aircraft shadows and reflections follow the terrain front")
	# Exercise the tile lighting pass without downloading a map.
	var stream := Stream.new(Vector2.ZERO, 7728, Callable(), false)
	root.add_child(stream)
	var page := Stream.Aerial.new(7728)
	stream._pages[Vector3i(658, 1582, 12)] = page
	stream.sync_lighting(sky.ground, game.bay.facades)
	var tint = sky.ocean.get_shader_parameter("distance_haze")
	for surface in [sky.ground, sky.peninsula, page.material, game.bay.facades, stream._material]:
		check(tint != null and surface.get_shader_parameter("distance_haze") == tint,
			"Local and streamed terrain and buildings share the ocean haze")
	check(page.material.get_shader_parameter("cloud_time") == sky.drift and
		page.material.get_shader_parameter("front_cycle") == expected, "Streamed land follows the same front")

	# A turn can expose a newly published tile between lighting updates.
	var key := Vector3i(658, 1583, 12)
	var focus := Vector3i(key.x * 4, key.y * 4, 14)
	stream._plan(focus, focus, 1)
	var dem := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	dem.fill(Color8(130, 168, 0))
	stream._job = Stream.Build.new()
	stream._job.key = key
	stream._job.elevation(dem.save_png_to_buffer(), 7728, {})
	stream._next_lighting = Time.get_ticks_msec() + 1000
	stream._publish()
	stream.sync_lighting(sky.ground, game.bay.facades)
	var incoming: ShaderMaterial = stream.resident[key].material_override
	check(incoming.get_shader_parameter("distance_haze") == tint,
		"New terrain must match the horizon on its first visible frame")

	sky.set_weather(0)
	sky.set_hour(7)
	game._process(0.01)
	key(KEY_P)
	var fire = game.life.wildfires[0]
	var time: float = fire.material.get_shader_parameter("elapsed")
	key(KEY_B)
	for i in 3:
		key(KEY_U)
	game._process(0.1)
	check(game.cinema.photo and sky.night_amount > .95 and sky.storm > .5, "Rain at night in photo mode")
	check(fire.material.get_shader_parameter("elapsed") == time, "Smoke stays frozen")
	check(is_equal_approx(fire.material.get_shader_parameter("night"), sky.night_amount), "Photo lighting follows time selection")
	check(is_equal_approx(fire.material.get_shader_parameter("rain"), sky.precipitation_at(fire.position)),
		"Photo fires follow weather selection")
	print("Environment seams: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
