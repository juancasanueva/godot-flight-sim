extends SceneTree

var failed := false

class Shore extends Node3D:
	var elevation := GradientTexture2D.new()
	var map_texture := GradientTexture2D.new()

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func test() -> void:
	var script = load("res://scenery/paris/harbor.gd")
	if script == null:
		quit(1)
		return
	var river = script.new()
	var bay := Shore.new()
	var weather := preload("res://sky/weather.gd").new()
	root.add_child(weather)
	root.add_child(river)
	river.setup(bay,weather)
	check(weather.ocean.get_shader_parameter("relief") == bay.elevation, "Seine shore")
	check(river.routes.size() == 10 and not river.has_node("Traffic"), "Paris river traffic")
	var boat = river.fleet.get_child(0)
	var start: Vector3 = boat.position
	river.seek(10,10)
	check(boat.position.distance_to(start) > 30, "Vessel advances")
	river.seek(0,0)
	check(boat.position.distance_to(start) < .1, "Rewind restores river position")
	river.set_night(true)
	for vessel in river.fleet.get_children():
		check(vessel.mesh.get_aabb().size.y * vessel.scale.y < 6, "Low river vessel")
		check(vessel.has_node("Wake") and vessel.has_node("Trail"), "Vessel wakes")
		check(vessel.material_override.get_shader_parameter("night") == 1.0, "Night lighting")
	for lane in river.routes:
		var period: float = 2 * (lane.straight + PI * lane.radius) / lane.speed
		for i in 200:
			var age: float = period*i/200.0
			var pose: Transform3D = lane.sample(age)
			check(pose.origin.distance_to(lane.sample(age+period).origin) < 0.1, "Continuous circuit")
			check(pose.basis.z.dot(pose.origin.direction_to(lane.sample(age+0.2).origin)) > 0.9,
				"Bow follows the river")
	bay.free()
	print("Seine checks: ", "FAILED" if failed else "OK")
	quit(int(failed))
