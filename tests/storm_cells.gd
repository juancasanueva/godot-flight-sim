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
	root.add_child(sky)
	root.add_child(Camera3D.new())
	sky.set_process(false)
	check_cells()
	check_strike()
	check_front()
	print("Storm cells: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_cells() -> void:
	sky.seek_weather(0,12,2,false)
	var cell := Vector3(0,0,-4000)
	var column := true
	for altitude in [1820, 3080, 3500, 4100, 4900, 5500]:
		column = column and sky.cloud_at(cell + Vector3.UP*altitude) > 0.6
	check(column and sky.shower_at(cell) > 0.9, "A wet core connects both decks and rises above the upper deck")
	sky.visibility_at(cell + Vector3.UP*3500)
	var interior := sky.env.fog_density
	sky.visibility_at(Vector3(9000,3500,0))
	check(sky.cloud_amount == 0 and sky.env.fog_density*10 < interior, "Clear air beside the thunderhead")
	for mode in [0,1]:
		sky.seek_weather(0,12,mode,false)
		check(sky.cloud_at(cell + Vector3.UP*3500) == 0 and not sky.bolt.visible,
			"Fair and rain skies keep the gap between decks")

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
