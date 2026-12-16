extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func test() -> void:
	var script = load("res://scenery/harbor/harbor.gd")
	if script == null:
		quit(1)
		return
	var harbor = script.new()
	var bay = preload("res://scenery/bay.gd").new()
	var weather = preload("res://sky/weather.gd").new()
	root.add_child(weather)
	root.add_child(harbor)
	harbor.setup(bay, weather)
	check(weather.ocean.get_shader_parameter("relief") == bay.RELIEF, "Missing shoreline data")
	check(weather.ocean.get_shader_parameter("gate_uv") == bay.GATE_UV, "Ocean origin mismatch")
	var cars = harbor.get_node("Traffic").multimesh
	var before: Vector3 = harbor.cars[0].origin
	var fleet = harbor.get_node("Fleet")
	var kinds := {}
	var starts := PackedVector3Array()
	for boat in fleet.get_children():
		kinds[boat.name.get_slice("_", 0)] = true
		starts.append(boat.position)
		check(boat.has_node("Wake"), "Missing wake")
	check(kinds.has("Ferry") and kinds.has("Cargo"), "Incomplete fleet")
	harbor._process(1.0)
	check(absf(harbor.cars[0].origin.z - before.z) > 10, "Stationary traffic")
	if DisplayServer.get_name() != "headless":
		check(cars.get_instance_transform(0).origin == harbor.cars[0].origin, "Traffic out of sync")
	for boat in fleet.get_children():
		check(boat.position.distance_to(starts[boat.get_index()]) > 4, "Stationary vessel")
	# Sample the longest circuit at short intervals, including both turns.
	for step in 480:
		harbor._process(5.0)
		for boat in fleet.get_children():
			var p: Vector3 = boat.position
			if bay.height_at(p.x, p.z) > 0:
				check(false, "%s ran aground at %s" % [boat.name, p])
				break
		if failed:
			break
	print("Harbor: ", "FAILED" if failed else "OK")
	bay.free()
	quit(1 if failed else 0)
