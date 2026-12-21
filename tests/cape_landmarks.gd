extends SceneTree

const Geo := preload("res://scenery/cape/geo.gd")


class Hills extends Node3D:
	func height_at(x: float, z: float) -> float:
		var ll := Geo.lon_lat(Vector2(x, z))
		if ll.x > 18.45: # Newlands lies east of the mountain.
			return 5.0
		if ll.y < -33.954:
			return 1067.0
		if ll.y < -33.940:
			return 363.0
		return 5.0


var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _init() -> void:
	call_deferred("_test")


func _test() -> void:
	var script = load("res://scenery/cape/landmarks/landmarks.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var hills := Hills.new()
	root.add_child(hills)
	var city = script.new()
	hills.add_child(city)
	city.setup(hills)
	for name in ["DHLStadium", "CastleOfGoodHope", "UpperStation", "LowerStation",
			"Cabin", "Cable", "ForeshoreEast", "ForeshoreWest",
			"NewlandsStadium", "UCTUpperCampus",
			"ContainerTerminal", "CapeWheel", "CapeWheelRim", "ClockTower", "SiloMuseum"]:
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	var field := Geo.world(18.41115, -33.90345, 5)
	var fort := Geo.world(18.42760, -33.92600, 5)
	check(city.contact(field + Vector3(100, 38, 0)) and not city.contact(field + Vector3.UP * 38),
			"stadium with open roof")
	check(city.contact(fort + Vector3.UP * 4) and not city.contact(fort + Vector3.UP * 27),
			"castle")
	var newlands := city.find_child("NewlandsStadium", true, false) as MeshInstance3D
	if newlands:
		_rugby(city, newlands)
	_campus(city)
	_harbour(city)
	var flyover := Geo.world(18.435219, -33.920884, 23)
	check(city.contact(flyover) and not city.contact(flyover - Vector3.UP * 9), "ramp clearance")
	var lights := city.find_child("BridgeLights", true, false) as Node3D
	city.set_night(true)
	check(lights.visible and lights.get_child_count() >= 2, "bridge and ramp lights")
	city.set_night(false)
	check(not lights.visible, "daylight")
	var car := city.find_child("Cabin", true, false) as MeshInstance3D
	var start := car.position
	check(start.distance_to(Geo.world(18.402969, -33.957390, 1092)) < 18,
			"upper platform on Table Mountain")
	var traffic := city.find_child("Traffic", true, false) as MultiMeshInstance3D
	var fleet := traffic.multimesh
	check(fleet.instance_count > 100, "freeway traffic")
	var first := fleet.get_instance_transform(0)
	var last := fleet.get_instance_transform(fleet.instance_count - 1)
	city.advance(75)
	check(start.distance_to(car.position) > 500 and city.contact(car.position), "moving cable car")
	if DisplayServer.get_name() != "headless":
		check(first != fleet.get_instance_transform(0)
				and last != fleet.get_instance_transform(fleet.instance_count - 1), "road traffic moves")
	city.advance(75)
	check(car.position.distance_to(Geo.world(18.403071, -33.948406, 370)) < 18,
			"arrival at the lower platform")
	city.seek(0)
	check(start == car.position and first == fleet.get_instance_transform(0), "replay")
	print("Cape landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Mapped coordinates, so a wrong axis or anchor can't pass unnoticed.
func _campus(city: Node3D) -> void:
	for hall in [["Sarah Baartman Hall", 18.46069, -33.95765, 9], ["Jagger Library", 18.46064, -33.95806, 8],
			["Mathematics", 18.46159, -33.95733, -2], ["Menzies", 18.46038, -33.95836, 12]]:
		check(city.contact(Geo.world(hall[1], hall[2], 5 + hall[3])), "UCT: " + hall[0])
		check(not city.contact(Geo.world(hall[1], hall[2], 5 + hall[3] + 30)), "UCT: clear above " + hall[0])
	# The southern residence quad and the plaza below the hall are open.
	check(not city.contact(Geo.world(18.46171, -33.95904, 0)), "UCT: Fuller Hall quad")
	check(not city.contact(Geo.world(18.46120, -33.95774, 12)), "UCT: open air above the plaza")
	check(city.get_node_or_null("BridgeLights") != null, "UCT must not displace the bridge kit")


func _harbour(city: Node3D) -> void:
	for place in [["Clock Tower", 18.42216, -33.90648, 14], ["Cape Wheel", 18.41929, -33.90268, 24],
			["silo museum", 18.42295, -33.90843, 28]]:
		check(city.contact(Geo.world(place[1], place[2], 5 + place[3])), "Harbour: " + place[0])
		check(not city.contact(Geo.world(place[1], place[2], 5 + 75)), "Harbour: clear above " + place[0])
	var quay := city.find_child("ContainerTerminal", true, false) as MeshInstance3D
	# The quay runs south-east; the yard lies on the bay side of the berth.
	var along := quay.to_global(Vector3(400, 0, 0)) - quay.position
	check(along.x > 270 and along.z > 270, "Harbour: quay heading")
	var yard := quay.to_global(Vector3(0, 0, -100)) - quay.position
	check(yard.x > 60 and yard.z < -60, "Harbour: yard side")
	check(city.contact(quay.to_global(Vector3(0, 5, -100))), "Harbour: container stacks")
	check(city.contact(quay.to_global(Vector3(18, 43.5, 40))), "Harbour: crane boom")
	check(not city.contact(quay.to_global(Vector3(18, 32, 20))), "Harbour: clear between ship and boom")
	var boxes := quay.get_node_or_null("Containers") as MultiMeshInstance3D
	check(boxes and boxes.multimesh.instance_count > 2500, "Harbour: containers")
	var rim := city.find_child("CapeWheelRim", true, false) as MeshInstance3D
	city.seek(60)
	check(is_equal_approx(rim.rotation.z, TAU / 4), "Harbour: wheel turns with the flight clock")
	city.seek(0)


# The mapped pitch corners fix the heading; each stand has its own section.
func _rugby(city: Node3D, art: MeshInstance3D) -> void:
	var at := func(x: float, h: float, z: float) -> Vector3: return art.to_global(Vector3(x, h, z))
	for corner in [[18.468464, -33.969806, -39.8, -65.6], [18.469234, -33.970114, 39.8, -65.6]]:
		var mapped := Geo.world(corner[0], corner[1], 5)
		var gap := mapped.distance_to(at.call(corner[2], 0, corner[3]))
		check(gap < 3, "Newlands pitch alignment: %.1f m" % gap)
	check(city.contact(at.call(0, .2, 0)) and not city.contact(at.call(0, 10, 0)), "Newlands pitch and open air")
	for stand in [[-75, 0, 20], [80, 0, 25], [0, 112, 20], [0, -100, 15], [-66, 90, 15]]:
		check(city.contact(at.call(stand[0], stand[2], stand[1])), "Newlands stand %s" % [stand])
	check(city.contact(at.call(50.5, 36.3, 0)), "Railway Stand roof edge")
	check(not city.contact(at.call(50.5, 25, 0)), "clear air below the cantilever")
	check(not city.contact(at.call(0, 42, 100)) and not city.contact(at.call(0, 28, -90)), "clear above both ends")
	check(not city.contact(at.call(-95, 10, 0)), "clear beside the Grand Stand")
