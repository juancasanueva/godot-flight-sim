extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	_test.call_deferred()


func _test() -> void:
	var stage := preload("res://flight/director/stage.gd").new()
	root.add_child(stage)
	var station := preload("res://flight/director/maintenance.gd").new()
	stage.add_child(station)
	check(station.arm.get_aabb().position.y > -.72,
		"The mechanic's hand holds a wrench instead of a signalling baton")
	var choices := Aircraft.available()
	choices.append("Bundled")
	for model in choices:
		var jet := preload("res://models/jet.glb").instantiate() if model == "Bundled" else Aircraft.create(model)
		root.add_child(jet)
		var effects := preload("res://flight/effects.gd").new()
		jet.add_child(effects)
		var trim := effects.trim
		trim.update(1, true, 0, false)
		if trim.airframe == "Eagle":
			jet.position.y += .32
			trim.gear.position.y -= .32
		var wheel: MeshInstance3D = trim.gear.get_node("StarboardGear/Wheel")
		var hub := wheel.to_global(Vector3.RIGHT * wheel.get_aabb().end.x)
		station.fit(trim)
		var start: Vector3 = station.worker.global_position
		var grip: Vector3 = station.grip.global_position
		var arm: Transform3D = station.arm.global_transform
		check(station.arm.is_visible_in_tree() and station.lamp.is_visible_in_tree()
			and is_equal_approx(start.y, -2.0) and start.x > hub.x,
			model + ": mechanic working on the outboard side")
		station.advance(.33, 1)
		check(station.arm.global_transform != arm and grip.distance_to(station.grip.global_position) > .08,
			model + ": visible wrench stroke")
		check(station.socket.global_position.distance_to(hub) < .02,
			model + ": socket stays on the axle")
		station.advance(3.2, 1)
		check(station.socket.global_position.x > hub.x + .08,
			model + ": pulls the socket away to inspect the wheel")
		station.advance(.8, .5)
		check(station.worker.global_position.x > start.x + .5, model + ": rolling clear")
		station.advance(.85, 0)
		check(station.worker.global_position.x > start.x + 2 and
			station.socket.global_position.x > hub.x + 2 and not station.lamp.visible,
			model + ": equipment clear and lamp off before ignition")
		jet.free()
	print("Hangar maintenance: ", choices, " FAILED" if failed else " OK")
	quit(1 if failed else 0)
