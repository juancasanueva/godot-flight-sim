extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var field := preload("res://scenery/airport/field.gd").new()
	root.add_child(field)
	var bay := preload("res://scenery/bay.gd").new()
	field.setup(bay)
	bay.free()
	var apron := field.get_node_or_null("Apron")
	if not apron:
		push_error("Missing apron service")
		quit(1)
		return

	var jet := apron.get_node("Passenger0") as Node3D
	var other := apron.get_node("Passenger1") as Node3D
	var bridge := apron.get_node("Bridge0/Cab") as Node3D
	var truck := field.van
	var cart := apron.get_node("Cart0_2") as Node3D
	field.set_hour(8.0)
	var docked := jet.position
	var connected := bridge.global_position
	var van_start := truck.position
	var cart_start := cart.position
	field._process(20)
	check(cart.position.distance_to(cart_start) > 10, "Baggage train must move")
	check(truck.position.distance_to(van_start) > 10, "Service truck must move")
	check(connected.distance_to(bridge.global_position) > 10, "Bridge must retract")
	check(jet.position.is_equal_approx(docked), "Departed before bridge cleared")
	for i in 220:
		field._process(1)
		for plane in [jet, other]:
			check(field.runway(plane.position) == -1, "Taxi entered a runway")
			check(absf(plane.position.y - 7.6) < 0.1, "Wheels off apron")
		check(jet.position.distance_to(other.position) > 38, "Overlapping aircraft")
		if i == 99:
			check(jet.position.distance_to(docked) > 300, "Missing transfer between terminals")
	check(jet.position.is_equal_approx(docked), "No return to gate")
	field.set_hour(2.0)
	check(not jet.visible and not other.visible, "Overnight break")
	field.set_hour(8.0)
	check(jet.visible and jet.position.is_equal_approx(docked), "Timetable must replay")
	check(apron.has_node("Lounges") and apron.has_node("Workshops"), "Missing interiors")
	print("Apron: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
