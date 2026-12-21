extends SceneTree
## Fly each Rio field using the same game and scenery interfaces as other cities.

const Sites := preload("res://scenery/rio/airports/sites.gd")
const Geo := preload("res://scenery/rio/geo.gd")
const Field := preload("res://scenery/airport/field.gd")
const Runway := preload("res://flight/runway.gd")
const Motion := preload("res://flight/motion.gd")

# Independent points on each physical strip, in runway menu order. Using
# these for contact catches swapped parallel strips or a misplaced airport.
const CENTRES := [
	Vector2(-43.25110, -22.82075), Vector2(-43.23645, -22.79700),
	Vector2(-43.16292, -22.91056), Vector2(-43.16361, -22.91028),
	Vector2(-43.37222, -22.98681),
]
const DESIGNATORS := [["15", "33"], ["10", "28"], ["20L", "02R"], ["20R", "02L"], ["03", "21"]]

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var sites := Sites.fields()
	_grade(sites)
	var runway := Runway.new()
	runway.use_airports(sites)
	var field := Field.new()
	field.use_airports(sites)
	root.add_child(field)
	field.setup(null)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	check(field.satellites.size() == 3 and not field.has_node("KSFO"), "Rio only")
	var count := 0
	for i in 3:
		var site: Dictionary = sites[i]
		check(site.code == ["SBGL", "SBRJ", "SBJR"][i], "Airport selection order")
		check(site.strips.size() == [2, 2, 1][i], site.code + " runway count")
		var surface = field.get_node(site.code)
		for strip in site.strips:
			var feet: int = [10433, 13123, 4341, 4134, 2952][count]
			# OurAirports' rounded SBRJ endpoints span ~22 m less than the
			# published lengths. The physical coordinates anchor the pavement.
			check(absf(strip[0].distance_to(strip[1]) - feet * 0.3048) < 25, site.code + " length")
			if site.code == "SBGL":
				check(surface.has_node("Airside") and not surface.has_node("Taxi" + strip[3]),
					"Galeão uses the mapped chart instead of generic taxiways")
			else:
				check(surface.has_node("Taxi" + strip[3]), site.code + " parallel taxiway")
			for end in 2:
				check(Geo.BOUNDS.has_point(strip[end]), "Runway within offline terrain")
				var label: String = DESIGNATORS[count][end]
				check(strip[3 + end] == label and label in surface.ends, site.code + " " + label)
			var centre: Vector2 = CENTRES[count]
			var p := Geo.world(centre.x, centre.y, 6)
			check(field.active_strip_index(p) == count and runway.strip_index(p) == count,
				site.code + " contact at surveyed coordinates")
			count += 1
		camera.position = Field.world(site.ramp, 140)
		field.set_hour(8)
		field.set_night(true)
		check(surface.visible and surface.lights.visible and surface.lights.multimesh.instance_count > 100,
			site.code + " approach lights")
		var life = surface.get_node("Details")
		var parked = life.get_node("Apron/Parked").get_child(0)
		check(parked.multimesh.instance_count == [65, 8, 18][i], site.code + " parked aircraft")
		if site.code == "SBGL":
			_galeao(surface, life, parked)
		check(life.get_node("Apron/Buildings").is_visible_in_tree(), site.code + " terminal")
		check(life.get_node("Apron/Service").multimesh.instance_count > 0, site.code + " service vehicles")
		var jet = life.get_node("Traffic")
		check(jet.visible and jet.mesh == parked.multimesh.mesh, site.code + " shared fleet")
		var start: Vector3 = jet.position
		field._process(2)
		check(jet.position.distance_to(start) > 10, site.code + " moving traffic")
		_circuit(life, site)
		field.set_night(false)
		field.set_hour(1)
		check(not surface.lights.visible and not jet.visible, site.code + " visibility changes")
		_fly(runway, i, site)
	print("Rio airports: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _galeao(surface: Node3D, life: Node3D, parked: Node3D) -> void:
	var buildings := life.get_node("Apron/Buildings")
	for part in ["Terminal1", "Terminal2", "Terminal2PierSul", "GaleaoControlTower", "MaintenanceHangars"]:
		check(buildings.has_node(part), "Missing Galeão " + part)
	var bridges := parked.get_node_or_null("Bridges")
	check(bridges != null and bridges.multimesh.instance_count == 30, "Galeão passenger bridges")
	check(surface.lights.multimesh.instance_count >= 1278, "Galeão taxiway lighting")
	if surface.has_node("Airside"):
		var material: ShaderMaterial = surface.get_node("Airside").mesh.material
		check(material.get_shader_parameter("night") == 1, "Galeão night pavement")


func _circuit(life: Node3D, site: Dictionary) -> void:
	var traffic := life.find_children("Traffic*", "MeshInstance3D", false, false)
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
		var lateral := left.dot(Vector2(p.x, p.z) - strip[0])
		taxi = taxi or (absf(lateral - strip[5]) < 0.1 and p.y < 4.2)
		climb = climb or (p.y > 50 and jet.rotation.x > 0.1)
		landing = landing or (p.y > 50 and jet.rotation.x < -0.02)
		for i in range(1, traffic.size()):
			separation = minf(separation, p.distance_to(traffic[i].position))
	var count := 2 if site.code == "SBJR" else 5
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


func _grade(sites: Array) -> void:
	var size := Geo.TILES.size * 256
	var image := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	image.fill(Color8(9, 0, 11, 213))
	Sites.grade_approaches(image)
	var zones := Sites.approach_zones()
	for site in sites:
		for strip in site.strips:
			for end in 2:
				var p: Vector2 = strip[end]
				var outward: Vector2 = strip[1 - end].direction_to(p)
				for distance in range(0, 1751, 100):
					var point := p + outward * distance
					var pixel := Vector2i((point - Geo.BOUNDS.position) / (Geo.WIDTH / 256))
					var c := image.get_pixelv(pixel)
					var h := (c.r8 * 256 + c.g8) / 16.0 - 16.0
					check(h <= 4.0 + 0.06 * distance, site.code + " unobstructed glide slope")
					check(c.b8 == 11 and c.a8 == 213, "Preserve survey masks")
					check(zones.any(func(zone): return zone.distance_to(point) < 0), "Approach exclusion")
	check(image.get_pixelv(size / 2) == Color8(9, 0, 11, 213), "Do not regrade map centre")
