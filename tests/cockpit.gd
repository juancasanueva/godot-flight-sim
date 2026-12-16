extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var script = load("res://flight/cockpit/panel.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var panel = script.new()
	root.add_child(panel)
	var plane = load("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 310, 0), 123)
	panel.update_flight(plane, 65.0, false)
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
	panel.update_flight(plane, 64.9, true)
	check(panel.speed_kt == 632 and panel.altitude_ft == 18045, "live readings")
	check(panel.heading == 0 and panel.power == 100, "rounded north and full power")
	check(panel.bank == plane.roll and panel.pitch == plane.pitch, "attitude")
	check(panel.low and panel.night and panel.clearance_ft == 213, "low terrain clearance at night")
	await process_frame
	print("Cockpit checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
