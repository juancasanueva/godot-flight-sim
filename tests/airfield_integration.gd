extends SceneTree

# Exercise chart, controls and actual game physics, not just the runway helper.
class Pilot extends "res://flight/main.gd":
	var inbound := false

	func held(key: Key) -> float:
		return float(key == KEY_S if inbound else key in [KEY_W, KEY_DOWN])

	func press(key: Key) -> void:
		var event := InputEventKey.new()
		event.pressed = true
		event.keycode = key
		_unhandled_input(event)


func _initialize() -> void:
	call_deferred("check")


func check() -> void:
	var g := Pilot.new()
	root.add_child(g)
	var codes := ["KOAK", "KNGZ", "KHAF", "KSQL"]
	var alameda: Vector2 = g.airport.Sites.FIELDS[1].ramp
	var paths := [g.airport.Fleet.STRIKE, g.airport.Fleet.EAGLE]
	var center := g.airport.world(alameda, 4)
	# End a flight in the prefetch band without ever creating the apron.
	g.camera.global_position = center + Vector3.RIGHT * 9999
	var early := preload("res://scenery/airport/field.gd").new()
	root.add_child(early)
	early.setup(null)
	early.set_hour(8)
	assert(not early.has_node("KNGZ/Details"))
	for path in paths:
		assert(ResourceLoader.load_threaded_get_status(path) in [
			ResourceLoader.THREAD_LOAD_IN_PROGRESS, ResourceLoader.THREAD_LOAD_LOADED])
	early.free()
	for path in paths:
		assert(ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE)
	for distance in [9000, 5999, 9000, 5999]:
		g.camera.global_position = center + Vector3.RIGHT * distance
		g.airport.set_hour(8)
		if distance < 6000:
			assert(g.airport.get_node("KNGZ/Details").is_visible_in_tree())
			for path in paths:
				assert(ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE)
	assert(g.airport.get_node("KSFO").ends.size() == 8)
	for i in 8:
		g.start(0)
		g.press(KEY_M)
		g.press(KEY_TAB)
		for j in i:
			g.press(KEY_DOWN)
		assert(g.chart.hit(g.chart.row(i).get_center()) == g.REGIONAL + i)
		g.press(KEY_ENTER)
		var origin := g.plane.position
		var code: String = codes[i >> 1]
		assert(g.route == g.REGIONAL + i and g.runway.code == code)
		g.inbound = i % 2 == 1
		for frame in (2400 if g.inbound else 480):
			g._physics_process(1.0 / 60.0)
			if g.state != g.FLYING:
				break
		assert(g.state == g.FLYING)
		if g.inbound:
			assert(g.runway.landed and g.plane.speed == 0)
		else:
			assert(not g.runway.rolling and g.plane.position.y > 50)
		g.press(KEY_R) # Asks,
		g.press(KEY_R) # and does it.
		assert(g.route == g.REGIONAL + i and g.plane.position == origin)
	for i in 4:
		var site: Dictionary = g.airport.Sites.FIELDS[i]
		var field = g.airport.get_node(codes[i])
		for strip in site.strips:
			assert(field.ends.has(strip[3]) and field.ends.has(strip[4]))
			var side: Vector2 = strip[0].direction_to(strip[1]).orthogonal()
			for k in 51:
				for lateral in [-0.499, 0.0, 0.499]:
					var point: Vector2 = strip[0].lerp(strip[1], k * 0.02) + side * strip[2] * lateral
					assert(absf(g.bay.height_at(point.x, point.y) - 4.0) < 0.01)
					assert(g.airport.strip_index(Vector3(point.x, 6, point.y)) >= 4)
		g.camera.global_position = Vector3(site.ramp.x, 20, site.ramp.y)
		g.airport.set_hour(8)
		g.airport.set_night(true)
		assert(field.lights.is_visible_in_tree() and field.lights.multimesh.instance_count > 0)
		assert(field.get_node("Details/Apron/Buildings").is_visible_in_tree())
		assert(field.get_node("Details/Apron/Service").multimesh.instance_count > 0)
		assert(field.get_node("Details/Apron/Parked").get_child_count() > 0)
		if site.code == "KNGZ":
			assert(field.get_node("Details/Apron/Parked/Fighters").multimesh.instance_count > 0)
		var plane = field.get_node("Details/Traffic")
		var airborne := false
		var grounded := false
		for time in range(600):
			g.airport.set_hour(8 + time / 3600.0)
			airborne = airborne or plane.position.y > 20
			grounded = grounded or plane.position.y < 4.2
		assert(airborne and grounded)
		g.camera.global_position.x += 6001
		g.airport.set_hour(8)
		assert(field.visible and not plane.is_visible_in_tree())
		g.camera.global_position.x += 12000
		g.airport.set_hour(8)
		assert(not field.visible)
	print("Integrated regional flight and scenery checks passed")
	g.free()
	quit()
