extends SceneTree
## Exercise both destinations in one process: coordinates overlap, catalogs must not.

const Field := preload("res://scenery/airport/field.gd")
const Runway := preload("res://flight/runway.gd")
const Motion := preload("res://flight/motion.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Geo := preload("res://scenery/nyc/geo.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var sites := Sites.fields()
	var runway := Runway.new()
	var field := Field.new()
	runway.use_airports(sites)
	field.use_airports(sites)
	root.add_child(field)
	field.setup(null)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	check(not field.has_node("KSFO") and field.satellites.size() == 3, "NYC not Bay Area")
	check(not runway.near_field(Vector3(8200, 6, 22000)), "No phantom SFO proximity")
	var ground := Ground.new(sites)
	var count := 0
	for i in 3:
		var site: Dictionary = sites[i]
		check(site.code == ["KJFK", "KLGA", "KEWR"][i], "Chart order")
		check(site.strips.size() == [4, 2, 3][i], site.code + " runway count")
		var surface = field.get_node(site.code)
		for strip in site.strips:
			var length_ft: int = [14511, 10000, 12079, 8400, 7002, 7002, 11000, 9999, 6725][count]
			check(absf(strip[0].distance_to(strip[1]) - length_ft * 0.3048) < 10, "Survey length")
			for end in [0, 1]:
				check(Geo.BOUNDS.has_point(strip[end]), "Outside bundled area")
				check(ground.zones.any(func(zone): return zone.distance_to(strip[end]) < 0), "Graded")
				check(strip[3 + end] in surface.ends, "Runway numbers")
			var p := Field.world(strip[0].lerp(strip[1], 0.5), 6)
			check(field.active_strip_index(p) == count and runway.strip_index(p) == count, "Contact")
			count += 1
		camera.position = Field.world(site.ramp, 140)
		field.set_hour(8)
		field.set_night(true)
		check(surface.visible and surface.lights.visible and surface.lights.multimesh.instance_count > 200,
			site.code + " runway lights")
		var life = surface.get_node("Details")
		var gates = life.get_node("Apron/Parked").get_child(0)
		check(gates.multimesh.instance_count == [14, 10, 12][i], site.code + " airliner stands")
		var jet = life.get_node("Traffic")
		check(jet.mesh == gates.multimesh.mesh and jet.visible, "Uses passenger model")
		var pos: Vector3 = jet.position
		field._process(2)
		check(jet.position.distance_to(pos) > 10, "Air traffic moves")
		field.set_night(false)
		check(not surface.lights.visible, "Lamps off")
		_circuit(life, site)
		_fly(runway, i, site)
	var sf := Runway.new()
	var plane := Motion.new()
	sf.start(plane, false)
	check(sf.code == "SFO" and sf.near_field(plane.position) and Field.strip_index(plane.position) == 0,
		"Default SFO still works")
	print("NYC airports: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _circuit(life: Node3D, site: Dictionary) -> void:
	var traffic := life.find_children("Traffic*", "MeshInstance3D", false, false)
	var strip: Array = site.strips[1]
	var forward: Vector2 = strip[0].direction_to(strip[1])
	var closest := INF
	var taxi := false
	var climb := false
	var landing := false
	for second in 600:
		life.advance(second, true)
		var jet: Node3D = traffic[0]
		var p := jet.position
		var side: float = (Vector2(p.x, p.z) - strip[0]).dot(forward.orthogonal())
		taxi = taxi or (absf(side - strip[5]) < 0.1 and p.y < 4.2)
		climb = climb or (p.y > 50 and jet.rotation.x > 0.1)
		landing = landing or (p.y > 50 and jet.rotation.x < -0.02)
		for i in range(1, traffic.size()):
			closest = minf(closest, p.distance_to(traffic[i].position))
	check(closest > 50, site.code + " traffic separation: " + str(closest))
	check(taxi and climb and landing, site.code + " taxi, takeoff and descent")


func _fly(runway: Runway, i: int, site: Dictionary) -> void:
	var plane := Motion.new()
	runway.start(plane, false, i)
	check(runway.code == site.code and runway.rolling, "Departure")
	for step in 480:
		runway.step(plane, 1.0 / 60, Vector3.UP, 1)
	check(not runway.rolling and not runway.hard_contact and plane.position.y > 10, "Takeoff")
	runway.start(plane, true, i)
	check(runway.near_field(plane.position), "Approach in range")
	for step in 2400:
		runway.step(plane, 1.0 / 60, Vector3.ZERO, -1)
	check(runway.code == site.code and runway.landed and plane.speed == 0, "Assisted landing")
