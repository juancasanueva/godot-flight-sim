extends SceneTree
## Check Cape airfields through the flight, surface and traffic interfaces.

const City := preload("res://scenery/cape/terrain/city.gd")
const Sites := preload("res://scenery/cape/airports/sites.gd")
const Geo := preload("res://scenery/cape/geo.gd")
const Field := preload("res://scenery/airport/field.gd")
const Runway := preload("res://flight/runway.gd")
const Motion := preload("res://flight/motion.gd")

# Independent coordinates on each physical runway, in menu order.
const SURVEY := [
	["01", "19", 18.60445, -33.97375, 3201],
	["16", "34", 18.60395, -33.96685, 1701],
	["02", "20", 18.49816, -33.90135, 1585],
	["02", "20", 18.53058, -33.90580, 1298],
	["23", "05", 18.53120, -33.90877, 960],
	["02", "20", 18.48950, -34.00762, 1001],
]
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var sites := Sites.fields()
	var city := City.new()
	city.fields = sites
	root.add_child(city)
	var runway := Runway.new()
	runway.use_airports(sites)
	var field := Field.new()
	field.use_airports(sites)
	root.add_child(field)
	field.setup(null)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	check(field.satellites.size() == 4, "All four Cape airports")
	var index := 0
	for i in 4:
		var site: Dictionary = sites[i]
		check(site.code == ["FACT", "FAYP", "FAWF", "FAYF"][i], "Field order")
		var surface := field.get_node(site.code)
		for strip in site.strips:
			var row: Array = SURVEY[index]
			check(absf(strip[0].distance_to(strip[1]) - row[4]) < 22, site.code + " runway length")
			check(row[0] in surface.ends and row[1] in surface.ends, site.code + " markings")
			var p := Geo.world(row[2], row[3], 6)
			check(field.active_strip_index(p) == index and runway.strip_index(p) == index,
				site.code + " ground contact")
			index += 1
		camera.position = Field.world(site.ramp, 140)
		field.set_hour(8)
		field.set_night(true)
		check(surface.lights.visible and surface.lights.multimesh.instance_count > 80, site.code + " lights")
		var life := surface.get_node("Details")
		var parked := life.get_node("Apron/Parked").get_child(0)
		check(parked.multimesh.instance_count == [16, 18, 28, 18][i], site.code + " parked aircraft")
		check(life.get_node("Apron/Buildings").is_visible_in_tree(), site.code + " buildings")
		check(life.get_node("Apron/Service").multimesh.instance_count > 0, site.code + " service vehicles")
		if i == 0:
			check(surface.has_node("Airside") and not surface.has_node("Taxi01"), "FACT mapped chart")
			check(parked.get_node("Bridges").multimesh.instance_count == 9, "FACT jet bridges")
			check(life.has_node("Apron/Buildings/CapeControlTower"), "FACT control tower")
			_clearance(city, site)
		var jet := life.get_node("Traffic")
		var start: Vector3 = jet.position
		field._process(2)
		check(jet.visible and jet.position.distance_to(start) > 10, site.code + " moving traffic")
		_circuit(life, site, city)
		field.set_night(false)
		field.set_hour(1)
		check(not surface.lights.visible and not jet.visible, site.code + " curfew")
		_fly(runway, i, site)
	check(index == 6, "All six strips")
	field.set_hour(8)
	var clearance := INF
	for second in 360:
		field._process(1)
		if field.coastal.visible:
			var p: Vector3 = field.coastal.position
			clearance = minf(clearance, p.y - city.height_at(p.x, p.z))
	check(clearance > 50 and clearance < INF, "Commuter clears Table Mountain: %s m" % clearance)
	city.free()
	print("Cape airports: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _circuit(life: Node3D, site: Dictionary, city: City) -> void:
	var traffic := life.find_children("Traffic*", "Node3D", false, false)
	var strip: Array = site.strips[-1]
	var left: Vector2 = strip[0].direction_to(strip[1]).orthogonal()
	var taxi := false
	var climb := false
	var landing := false
	var separation := INF
	for second in 600:
		life.advance(second, true)
		var jet: Node3D = traffic[0]
		var p := jet.position
		check(p.y >= city.height_at(p.x, p.z), site.code + " clear of terrain")
		var lateral := left.dot(Vector2(p.x, p.z) - strip[0])
		taxi = taxi or (absf(lateral - strip[5]) < 0.1 and p.y < 4.2)
		climb = climb or (p.y > 50 and jet.rotation.x > 0.1)
		landing = landing or (p.y > 50 and jet.rotation.x < -0.02)
		for i in range(1, traffic.size()):
			separation = minf(separation, p.distance_to(traffic[i].position))
	var count: int = {"FACT": 5, "FAYP": 2, "FAWF": 4, "FAYF": 2}[site.code]
	check(traffic.size() == count and separation > 50, site.code + " separated flights")
	check(taxi and climb and landing, site.code + " taxi, takeoff and descent")


func _fly(runway: Runway, i: int, site: Dictionary) -> void:
	var plane := Motion.new()
	runway.start(plane, false, i)
	check(runway.code == site.code and runway.rolling, "Departure")
	for step in 480:
		runway.step(plane, 1.0 / 60, Vector3.UP, 1)
	check(not runway.rolling and not runway.hard_contact and plane.position.y > 10, "Takeoff")
	runway.start(plane, true, i)
	check(runway.near_field(plane.position), site.code + " approach in range")
	for step in 2400:
		runway.step(plane, 1.0 / 60, Vector3.ZERO, -1)
	check(runway.code == site.code and runway.landed and not runway.hard_contact and plane.speed == 0,
		site.code + " assisted landing")


func _clearance(city: City, site: Dictionary) -> void:
	for path in site.plan.lines:
		for point in path:
			var p: Vector2 = site.chart_origin + Vector2(point[0], point[1])
			check(is_equal_approx(city.height_at(p.x, p.y), 4.0), "FACT taxiway grade")
	for stand in site.plan.stands:
		var p: Vector2 = site.chart_origin + Vector2(stand[0], stand[1])
		check(not city.contact(Field.world(p, 7)), "Clear stand")
		if stand[3] > 0:
			var anchor := p + Vector2(-5.2, -13.55 - stand[3]).rotated(-stand[2])
			check(city.contact(Field.world(anchor, 8)), "Jet bridge reaches terminal")
