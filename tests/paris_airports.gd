extends SceneTree
## Fly each Paris field using the same game and scenery interfaces as other cities.

const Sites := preload("res://scenery/paris/airports/sites.gd")
const Geo := preload("res://scenery/paris/geo.gd")
const Field := preload("res://scenery/airport/field.gd")
const Runway := preload("res://flight/runway.gd")
const Motion := preload("res://flight/motion.gd")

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
	check(field.satellites.size() == 3 and not field.has_node("KSFO"), "Paris only")
	var count := 0
	for i in 3:
		var site: Dictionary = sites[i]
		check(site.code == ["LFPG", "LFPO", "LFPB"][i], "Airport selection order")
		check(site.strips.size() == [4, 3, 3][i], site.code + " runway count")
		var surface = field.get_node(site.code)
		for strip in site.strips:
			var feet: int = [13829, 8858, 8858, 13780, 11975, 10892, 7874, 7858, 6060, 9843][count]
			check(absf(strip[0].distance_to(strip[1]) - feet * 0.3048) < 20, site.code + " length")
			for end in 2:
				check(Geo.BOUNDS.has_point(strip[end]), "Runway within offline terrain")
				check(strip[3 + end] in surface.ends, "Runway designators")
			var p := Field.world(strip[0].lerp(strip[1], 0.5), 6)
			check(field.active_strip_index(p) == count and runway.strip_index(p) == count, "Contact")
			count += 1
		camera.position = Field.world(site.ramp, 140)
		field.set_hour(8)
		field.set_night(true)
		check(surface.visible and surface.lights.visible and surface.lights.multimesh.instance_count > 200,
			site.code + " approach lights")
		var life = surface.get_node("Details")
		var parked = life.get_node("Apron/Parked").get_child(0)
		if site.code == "LFPG":
			check(parked.multimesh.instance_count >= 80, "CDG distributed stands")
			check(life.get_node("Apron/Buildings").get_child_count() >= 20, "CDG terminal kit")
			check(parked.has_node("Bridges") and parked.get_node("Bridges").multimesh.instance_count >= 20,
				"CDG boarding bridges")
			check(surface.has_node("Airside") and surface.lights.multimesh.instance_count > 1800,
				"CDG taxiway network and lamps")
			check(life.find_children("Traffic*", "MeshInstance3D", false, false).size() == 10,
				"CDG north and south circuits")
		else:
			check(parked.multimesh.instance_count == [0, 12, 18][i], site.code + " parked aircraft")
		check(life.get_node("Apron/Buildings").is_visible_in_tree(), site.code + " terminal")
		check(life.get_node("Apron/Service").multimesh.instance_count > 0, site.code + " service vehicles")
		var jet = life.get_node("Traffic")
		check(jet.visible and jet.mesh == parked.multimesh.mesh, site.code + " shared fleet")
		var start: Vector3 = jet.position
		field._process(2)
		check(jet.position.distance_to(start) > 10, site.code + " moving traffic")
		_circuit(life, site)
		if site.code == "LFPG" and surface.has_node("Airside"):
			_check_ground_routes(field, surface.get_node("Airside"), parked, life)
		field.set_night(false)
		field.set_hour(1)
		check(not surface.lights.visible and not jet.visible, site.code + " visibility changes")
		_fly(runway, i, site)
	print("Paris airports: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _circuit(life: Node3D, site: Dictionary) -> void:
	var traffic := life.find_children("Traffic*", "MeshInstance3D", false, false)
	var strip: Array = site.strips[1]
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
	check(traffic.size() > 1 and separation > 50, site.code + " separated flights")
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
	check(runway.code == site.code and runway.landed and plane.speed == 0, "Assisted landing")


func _grade(sites: Array) -> void:
	var image := Image.create_empty(2048, 2048, false, Image.FORMAT_RGBA8)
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
	check(image.get_pixel(1024, 1024) == Color8(9, 0, 11, 213), "Do not regrade city centre")


func _covered(patch: MeshInstance3D, chart: Image, p: Vector3) -> bool:
	var local := patch.to_local(p)
	var uv: Vector2 = Vector2(local.x, local.z) / patch.mesh.size + Vector2.ONE * 0.5
	var pixel := Vector2i(uv * Vector2(chart.get_size()))
	return Rect2i(Vector2i.ZERO, chart.get_size()).has_point(pixel) and chart.get_pixelv(pixel).a >= .45


func _check_ground_routes(field: Field, patch: MeshInstance3D, fleet: MultiMeshInstance3D, life: Node3D) -> void:
	var chart := Image.new()
	var bytes := FileAccess.get_file_as_bytes("res://scenery/paris/airports/cdg.png")
	if chart.load_png_from_buffer(bytes) != OK:
		check(false, "CDG ground plan")
		return
	var stands: Array = preload("res://scenery/paris/airports/cdg.json").data.stands
	check(fleet.multimesh.instance_count == stands.size(), "CDG mapped fleet")
	for i in stands.size():
		# The headless dummy renderer returns identity for every MultiMesh transform.
		var local := Vector3(stands[i][0], 0, stands[i][1])
		if DisplayServer.get_name() != "headless":
			local = fleet.multimesh.get_instance_transform(i).origin
		check(_covered(patch, chart, fleet.to_global(local)), "CDG parked jet on apron")
	var used := {}
	var jets := life.find_children("Traffic*", "MeshInstance3D", false, false)
	for second in 600:
		field.set_hour(8 + second / 3600.0)
		for i in jets.size():
			var p: Vector3 = jets[i].global_position
			for j in i:
				check(p.distance_to(jets[j].global_position) > 50, "CDG flight separation")
			if p.y > 4.19:
				continue
			var strip := field.active_strip_index(p)
			if strip >= 0:
				used[strip] = true
			else:
				check(_covered(patch, chart, p), "CDG taxiing jet on pavement")
	check(used.has(1) and used.has(2) and used.size() == 2, "CDG traffic uses only outer runways")
