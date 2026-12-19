extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var script = load("res://flight/cockpit/interior.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var interior = script.new()
	root.add_child(interior)
	var panel = interior.panel
	var camera := Camera3D.new()
	root.add_child(camera)
	check(panel.get_viewport() is SubViewport, "instruments rendered offscreen")
	var plane = load("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 310, 0), 123)
	camera.position = plane.position
	interior.update_flight(plane, 65.0, false, camera, 0.1, Vector3.UP)
	check(panel.speed_kt == 311 and panel.altitude_ft == 1017, "HUD units")
	check(panel.heading == 123 and panel.power == 36, "departure instruments")
	check(not panel.low and not panel.night, "clear terrain in daylight")
	check(panel.mouse_filter == Control.MOUSE_FILTER_IGNORE, "input reaches the game")
	await process_frame

	plane.spawn(Vector3(0, 5500, 0), -0.3)
	plane.speed = 325
	plane.throttle = 1
	plane.roll = -0.9
	plane.pitch = 0.4
	camera.transform = Transform3D(plane.attitude() * Basis(Vector3.UP, 0.4), plane.position)
	var look := camera.basis
	interior.update_flight(plane, 64.9, true, camera, 0.1, Vector3.UP)
	check(camera.basis.is_equal_approx(look), "free look preserved")
	check(interior.basis.is_equal_approx(plane.attitude()), "dashboard attached to aircraft")
	var movement := camera.position.distance_to(plane.position)
	check(movement > 0 and movement < 0.05, "head movement restrained")
	interior.visible = false
	check(not interior.canopy.is_visible_in_tree(), "clean view hides glass")
	check(panel.speed_kt == 632 and panel.altitude_ft == 18045, "live readings")
	check(panel.heading == 0 and panel.power == 100, "rounded north and full power")
	check(panel.bank == plane.roll and panel.pitch == plane.pitch, "attitude")
	check(panel.low and panel.night and panel.clearance_ft == 213, "low terrain clearance at night")
	plane.spawn(Vector3.ZERO, 0)
	for tick in 24:
		plane.select_controls(Vector3.UP, Vector3.ZERO, true)
		var before: Vector3 = plane.position
		plane.step(1.0/60, Vector3.UP, 1)
		interior.update_flight(plane, 250, false, camera, 1.0/60, Vector3.UP)
		if tick == 23:
			check(absf(panel.climb - (plane.position.y - before.y) * 60) < .01,
				"Climb follows actual travel, horizon follows attitude")
	var eye: Vector3 = interior.to_local(camera.position)
	check(eye.z > .003 and eye.y < -.004 and eye.length() < .05,
		"Acceleration presses the pilot back and a pull presses down")
	plane.spawn(Vector3.ZERO, 0)
	for tick in 36:
		plane.select_controls(Vector3.ZERO, Vector3.ZERO, true)
		plane.step(1.0/60, Vector3.ZERO, -1)
		interior.update_flight(plane, 250, false, camera, 1.0/60, Vector3.ZERO)
	check(interior.to_local(camera.position).z < -.005, "Braking moves the pilot forward without steering")
	await process_frame
	print("Cockpit checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
