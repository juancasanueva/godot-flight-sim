extends SceneTree
## Resolve the edge of the Paris survey separately from the camera far plane.

const City := preload("res://scenery/paris/terrain/city.gd")
const Weather := preload("res://sky/weather.gd")
const Harbor := preload("res://scenery/paris/harbor.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if DisplayServer.get_name() == "headless":
		print("Horizon pixel checks require a display")
		quit()
		return
	var view := SubViewport.new()
	view.size = Vector2i(384, 320)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var camera := Camera3D.new()
	camera.far = 60000
	camera.position.y = 1050
	camera.fov = 7
	view.add_child(camera)
	var city := City.new()
	view.add_child(city)
	city.set_process(false)
	var sky := Weather.new()
	view.add_child(sky)
	sky.set_process(false)
	sky.light_ground(city.ground, city.peninsula)
	sky.atmosphere.set_shader_parameter("coastal_ridges", false)
	var harbor := Harbor.new()
	view.add_child(harbor)
	harbor.setup(city, sky)
	harbor.set_process(false)
	for hour in [6.0, 7.0, 12.0, 17.5, 18.1, 23.0]:
		camera.rotation.y = -PI / 2 if hour <= 12 else PI / 2
		for mode in 3:
			sky.seek_weather(0, hour, mode, true)
			sky.rain.visible = false
			city.set_street_weather(sky.precipitation_at(camera.position), sky.night_amount)
			for i in 6:
				await RenderingServer.frame_post_draw
			var frame := view.get_texture().get_image()
			# The hills lift the survey edge up to 19 rows above sea level.
			var edge := roundi(camera.unproject_position(Vector3(25748, 0, 0)
					* (1 if hour <= 12 else -1)).y)
			for x in range(128, 256, 32):
				var step := _contrast(frame, edge, x)
				if step > 0.035:
					push_error("Hard land edge at hour %s, mode %d, x=%d: %.3f" % [hour, mode, x, step])
					failed = true
	# Backlit clouds straddle the camera far plane. A switch in shading
	# resolution shows up as a sudden increase in horizontal contrast.
	camera.position.y = 3220
	camera.fov = 20
	for hour in [6.25, 17.5]:
		camera.rotation.y = -PI / 2 if hour < 12 else PI / 2
		for mode in [0, 1]:
			sky.seek_weather(0, hour, mode, true)
			sky.rain.visible = false
			for i in 6:
				await RenderingServer.frame_post_draw
			var frame := view.get_texture().get_image()
			var edge := roundi(camera.unproject_position(Vector3(camera.far, 0, 0)
					* (1 if hour < 12 else -1)).y)
			var jump := absf(_grain(frame, edge - 1) - _grain(frame, edge))
			if jump > 0.015:
				push_error("Cloud seam at hour %s, mode %d: %.3f" % [hour, mode, jump])
				failed = true

	camera.fov = 8.0
	camera.position = Vector3(750, 910, 2300)
	camera.rotation.y = PI
	var south := roundi(camera.unproject_position(Vector3(750, 0, 25748)).y)
	for mode in 3:
		sky.seek_weather(120, 6, mode, true)
		sky.rain.visible = false
		city.set_street_weather(sky.precipitation_at(camera.position), sky.night_amount)
		for i in 5:
			await RenderingServer.frame_post_draw
		var frame := view.get_texture().get_image()
		if _contrast(frame, south, 176) > 0.035:
			push_error("Hard southern survey edge in mode %d" % mode)
			failed = true

	camera.fov = 40
	camera.rotation = Vector3(deg_to_rad(10), PI, 0)
	for base in [1350, 2900, 4100]:
		var delta := 0.0
		for offset in [-1, 1]:
			camera.position = Vector3(750, base + offset, 2300)
			sky.seek_weather(120, 12, 1, true)
			sky.rain.visible = false
			for i in 5:
				await RenderingServer.frame_post_draw
			var frame := view.get_texture().get_image()
			for y in range(0, 220, 4):
				delta += offset * _grain(frame, y) / 55.0
		print("Crossing ",base," grain ",delta)
		if absf(delta) > 0.006:
			push_error("Cloud grain pops at %d m" % base)
			failed = true
	view.free()
	print("Survey horizon: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _contrast(frame: Image, edge: int, x: int) -> float:
	var largest := 0.0
	for y in range(edge - 21, edge + 2):
		var delta := 0.0
		for column in range(x, x + 32):
			delta += absf(frame.get_pixel(column, y).get_luminance()
					- frame.get_pixel(column, y + 4).get_luminance())
		largest = maxf(largest, delta / 32.0)
	return largest


func _grain(frame: Image, y: int) -> float:
	var total := 0.0
	for x in range(1, frame.get_width()):
		total += absf(frame.get_pixel(x, y).get_luminance()
				- frame.get_pixel(x - 1, y).get_luminance())
	return total / (frame.get_width() - 1)
