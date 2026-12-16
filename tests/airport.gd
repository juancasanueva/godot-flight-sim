extends SceneTree

var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var type = load("res://scenery/airport/field.gd")
	if not type:
		quit(1)
		return
	var bay = load("res://scenery/bay.gd").new()
	root.add_child(bay)
	var airport = type.new()
	root.add_child(airport)
	airport.setup(bay)
	for strip in airport.STRIPS:
		for i in 41:
			var p: Vector2 = strip[0].lerp(strip[1], i/40.0)
			check(absf(bay.height_at(p.x, p.y) - 4.0) < 0.1, "level runway")
			check(airport.runway(Vector3(p.x,6,p.y)) >= 0, "strip detected")
	check(bay.height_at(3200,21000) > 40, "peninsula relief")
	check(airport.runway(Vector3(8200,6,22600)) == -1, "terminal not runway")
	var start: Vector3 = airport.liner.position
	var van: Vector3 = airport.van.position
	airport._process(0.5)
	check(start.distance_to(airport.liner.position) > 1, "civilian traffic moves")
	check(van.distance_to(airport.van.position) > 1, "service vehicle moves")
	airport.set_night(true)
	check(airport.lights.visible, "field lights on")
	print("Airport: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
