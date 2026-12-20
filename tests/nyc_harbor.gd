extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

class Shore extends Node3D:
	var elevation := GradientTexture2D.new()
	var map_texture := GradientTexture2D.new()

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	var script = load("res://scenery/nyc/harbor.gd")
	if script == null:
		quit(1)
		return
	var harbor = script.new()
	var bay := Shore.new()
	var weather := preload("res://sky/weather.gd").new()
	root.add_child(weather)
	root.add_child(harbor)
	harbor.setup(bay, weather)
	check(weather.ocean.get_shader_parameter("relief") == bay.elevation, "NY shoreline")
	check(not harbor.has_node("Traffic"), "No Golden Gate road")
	check(harbor.fleet.get_child_count() == 10, "Full harbor and reflection fleet")
	harbor.set_night(true)
	var initial: Vector3 = harbor.fleet.get_node("Cargo_1").position
	harbor.seek(10,10)
	check(harbor.fleet.get_node("Cargo_1").position.distance_to(initial) > 60, "Moving cargo")
	for boat in harbor.fleet.get_children():
		check(boat.has_node("Wake") and boat.has_node("Trail"), "Vessel wakes")
		check(boat.material_override.get_shader_parameter("night") == 1.0, "Night lighting")
	harbor.seek(0,0)
	check(harbor.fleet.get_node("Cargo_1").position.distance_to(initial) < 0.1, "Replay position")
	bay.free()
	quit(int(failed))
