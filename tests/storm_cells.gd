extends SceneTree

var failed := false
var sky := preload("res://sky/weather.gd").new()

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	# Keep pixel probes on the same rays even when a window manager tiles the test.
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.add_child(sky)
	root.add_child(Camera3D.new())
	sky.set_process(false)
	check_cells()
	check_strike()
	check_front()
	await check_storm_light()
	print("Storm cells: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func storm_frame(hour: int, mode: int, size: int = 64) -> Image:
	sky.seek_weather(0,hour,mode,false)
	sky.rain.visible = false # Isolate distant rain from the close streaks.
	for i in 4:
		await process_frame
	var frame := root.get_texture().get_image()
	frame.resize(size,size,Image.INTERPOLATE_TRILINEAR)
	return frame

func noon_core(mode: int) -> float:
	var frame := await storm_frame(12,mode)
	var core := 0.0
	for x in range(15,27):
		core += frame.get_pixel(x,32).get_luminance() / 12.0
	return core

func check_storm_light() -> void:
	# Look north into the wet core at z = -4 km, between lightning pulses.
	var camera := root.get_camera_3d()
	camera.position = Vector3(0,670,0)
	camera.fov = 58
	camera.far = 60000
	# Switch out of a storm and change time: showers must not retain
	# the previous mode's fog colour, including on replay seeks.
	for state in [[2,12],[1,7],[1,23],[0,7],[0,23],[2,23]]:
		sky.seek_weather(0,state[1],state[0],false)
		check((sky.env.volumetric_fog_sky_affect < 1.0) == (state[0] != 2),
			"Fair and rainy skies compensate for light shafts at the horizon")
		for material in [sky.atmosphere, sky.cloud_tops, sky.curtain, sky.ocean]:
			check(material.get_shader_parameter("distance_haze") == sky.env.fog_light_color,
				"Sky and distant terrain use the same haze at %s" % str(state))
	check(sky.drops.get_shader_parameter("storm") == 1.0, "Close streaks follow storm mode")
	if DisplayServer.get_name() == "headless":
		return
	var frame := await storm_frame(23,2,32)
	var belly := 0.0
	var rain := 0.0
	for x in range(12,20):
		belly += frame.get_pixel(x,6).get_luminance() / 8.0
		rain += frame.get_pixel(x,15).get_luminance() / 8.0
	check(belly > 0.025 and belly < 0.2, "Unlit storm base retains dim reflected light")
	check(rain > 0.05 and rain < 0.25, "Night rain reads as haze rather than a black curtain")

	# Isolate the open-water horizon from nearby rain streaks.
	camera.rotation.y = deg_to_rad(-350)
	for mode in [2,1,0]:
		for hour in [7,23]:
			sky.seek_weather(0,hour,mode,false)
			sky.rain.visible = false
			var seam := await horizon_step(camera,Vector2(10,20)/64)
			check(seam < (0.08 if hour == 7 else 0.02),
				"Sky blends into sea fog in mode %d at %d:00" % [mode,hour])
	camera.rotation.y = deg_to_rad(-210)
	var core := await noon_core(2)
	check(core > 0.18 and core < 0.43, "Noon rain core scatters daylight but remains shaded")
	var shower := await noon_core(1)
	check(shower > core, "Ordinary rain is lighter than a thunderstorm in the same column")
	await check_storm_horizon(camera)
	await check_sunward_horizon(camera)

func check_storm_horizon(camera: Camera3D) -> void:
	# Cross the rain/cloud overlap, then look
	# through a thinner bank where the sun lights the distant haze.
	for eye in [Vector3(0,1450,-4000),Vector3(9000,3500,0)]:
		camera.position = eye
		for hour in [7,23]:
			sky.seek_weather(0,hour,2,true)
			sky.rain.visible = false
			var heading := Vector3(sky.direction.x,0,sky.direction.z).normalized()
			for side in [1,-1]:
				camera.look_at(camera.position + heading.rotated(Vector3.UP,deg_to_rad(15))*100*side)
				var seam := await horizon_step(camera,Vector2(0.25,0.75),true)
				check(seam < (0.02 if hour == 7 else 0.01),
					"Storm horizon from %s at %s, side %d: %.3f" % [eye,hour,side,seam])

func check_sunward_horizon(camera: Camera3D) -> void:
	# The strongest discontinuity is just beside the sun, outside its halo.
	camera.position = Vector3(13000,778,1000)
	for hour in [7.0,12.0,16.0,17.65,18.25,23.0]:
		for mode in [0,1,2]:
			sky.seek_weather(0,hour,mode,true)
			sky.rain.visible = false
			var heading := Vector3(sky.direction.x,0,sky.direction.z).normalized()
			camera.look_at(camera.position + heading.rotated(Vector3.UP,deg_to_rad(15))*100)
			var seam := await horizon_step(camera)
			check(seam < 0.025, "Sunward horizon at %s (mode %d): %.3f" % [hour,mode,seam])

	sky.fair_air_density = preload("res://flight/main.gd").BAY_FAIR_DENSITY
	camera.rotation = Vector3.ZERO
	for hour in [12,23]:
		sky.seek_weather(0,hour,0,true)
		var seam := await horizon_step(camera)
		check(seam < 0.025, "Bay horizon at %s: %.3f" % [hour,seam])

	await check_sky_parallax(camera)

func check_sky_parallax(camera: Camera3D) -> void:
	# Without terrain, moving horizontally must not reveal a shifting skyline.
	# At 310 m these rays stay below the cloud deck for the full 32 km pass.
	camera.fov = 8
	for hour in [12.0, 17.65, 23.0]:
		var frames: Array[Image] = []
		for eye in [Vector3(0, 310, -320), Vector3(8100, 310, 22600)]:
			camera.position = eye
			sky.seek_weather(0, hour, 0, false)
			for i in 6:
				await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			frame.resize(256, 160, Image.INTERPOLATE_TRILINEAR)
			frames.append(frame)
		var drift := 0.0
		for y in range(50, 78):
			var row := 0.0
			for x in range(32, 224):
				row += absf(frames[0].get_pixel(x, y).get_luminance()
						- frames[1].get_pixel(x, y).get_luminance()) / 192.0
			drift = maxf(drift, row)
		check(drift < 0.01, "Unexpected sky parallax at %s: %.4f" % [hour, drift])

func horizon_step(camera: Camera3D, span := Vector2.ZERO, in_cloud := false) -> float:
	for i in 6:
		await process_frame
	var frame := root.get_texture().get_image()
	var x := frame.get_width() / 2
	var y := roundi(frame.get_height() * (0.5 + camera.position.y / camera.far
		/ (2.0 * tan(deg_to_rad(camera.fov * 0.5)))))
	var seam := 0.0
	# Stay close to the far edge. Lower rows already reflect the sun.
	# Average across the bank: cloud detail varies per ray, but a seam
	# shifts the entire row in the same direction.
	var start := roundi(span.x*frame.get_width()) if span != Vector2.ZERO else x-10
	var end := roundi(span.y*frame.get_width()) if span != Vector2.ZERO else x+11
	for column in range(start,end):
		var above := frame.get_pixel(column,y-2).get_luminance()
		var below := frame.get_pixel(column,y+2).get_luminance()
		seam += (above-below) if in_cloud else absf(above-below)
	return absf(seam) / (end-start)

func check_cells() -> void:
	sky.seek_weather(0,12,2,false)
	var cell := Vector3(0,0,-4000)
	var column := true
	for altitude in [1820, 3080, 3500, 4100, 4900, 5500]:
		column = column and sky.cloud_at(cell + Vector3.UP*altitude) > 0.6
	check(column and sky.shower_at(cell) > 0.9, "A wet core connects both decks and rises above the upper deck")
	sky.visibility_at(cell + Vector3.UP*3500)
	var interior := sky.env.fog_density
	check_storm_haze()
	sky.visibility_at(Vector3(9000,3500,0))
	check_storm_haze()
	check(sky.cloud_amount == 0 and sky.env.fog_density*10 < interior, "Clear air beside the thunderhead")
	for mode in [0,1]:
		sky.seek_weather(0,12,mode,false)
		check(sky.drops.get_shader_parameter("storm") == sky.storm, "Clear and ordinary rain reset streak mode")
		check(sky.cloud_at(cell + Vector3.UP*3500) == 0 and not sky.bolt.visible,
			"Fair and rain skies keep the gap between decks")

func check_storm_haze() -> void:
	for material in [sky.atmosphere, sky.cloud_tops, sky.curtain, sky.ocean]:
		check(material.get_shader_parameter("distance_haze") == sky.env.fog_light_color,
			"Storm haze follows the camera into and out of a wet core")

func check_strike() -> void:
	sky.set_weather(2)
	sky.bolt.rng.seed = 634
	sky._process(1.0)
	var source := sky.bolt.global_position
	check(sky.bolt.visible and sky.shower_at(source) > 0.8
		and sky.cloud_at(Vector3(source.x,3500,source.z)) > 0.6, "Lightning chooses an active tower")
	check(sky.until_strike >= 5.5 and sky.until_strike <= 11, "Unchanged interval between strikes")
	check(sky.bolt.get_aabb().end.y > 1500, "Upper discharge above the base")
	var state := sky.bolt.rng.state
	sky.seek_weather(1,12,2,false,0.0,source)
	check(sky.bolt.visible and sky.bolt.delay == 0 and sky.bolt.rng.state == state, "Silent deterministic replay")
	for material in [sky.atmosphere, sky.cloud_tops, sky.curtain]:
		check(material.get_shader_parameter("strike") == source*0.001
			and material.get_shader_parameter("flash") > 0.9, "Shared local flash in clouds and rain")
	sky.seek_weather(1.18,12,2,false,0.18,source)
	check(sky.bolt.visible and sky.bolt.rng.state == state, "Second flash is seekable")
	sky.set_weather(0)
	check(not sky.bolt.visible and sky.lightning_energy == 0 and sky.bolt.delay == 0, "Fair clears thunder")

func check_front() -> void:
	# Ride with the low deck to separate changes of shape from advection.
	var edge := Vector3(4900,0,0)
	var flank := Vector3(3300,0,0)
	var motion := Vector3.LEFT*13*65
	sky.seek_weather(0,12,1,false)
	sky.visibility_at(edge)
	var boundary := sky.front_at(edge)
	var strength := sky.front_at(flank)
	var rain := sky.precipitation_at(edge)
	var sun := sky.sunlight.light_energy
	sky.seek_weather(65,12,1,false)
	sky.visibility_at(edge + motion)
	check(sky.front_at(edge + motion) > boundary + 0.1 and sky.front_at(flank + motion) < strength - 0.1,
		"The leading edge broadens while the old flank weakens")
	check(sky.precipitation_at(edge + motion) > rain and sky.sunlight.light_energy < sun,
		"More moisture and less sunlight under the advancing edge")
	var cycle: Vector2 = sky.atmosphere.get_shader_parameter("front_cycle")
	for material in [sky.curtain, sky.cloud_tops, sky.ocean, sky.shafts]:
		check(cycle != Vector2.ZERO and material.get_shader_parameter("front_cycle") == cycle,
			"Rain, clouds, shadows and sunbeams share the same surge")
	sky.set_weather(0)
	check(sky.atmosphere.get_shader_parameter("front_cycle") == Vector2.ZERO, "No surge in fair weather")
	sky.seek_weather(0,12,1,false)
	check(sky.precipitation_at(edge) == rain and sky.front_at(flank) == strength, "Rewind restores the front")
