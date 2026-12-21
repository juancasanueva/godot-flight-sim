extends SceneTree

const Geo := preload("res://scenery/cape/geo.gd")


class Hills extends Node3D:
	func height_at(x: float, z: float) -> float:
		var ll := Geo.lon_lat(Vector2(x, z))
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
			"Cabin", "Cable", "ForeshoreEast", "ForeshoreWest"]:
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	var field := Geo.world(18.41115, -33.90345, 5)
	var fort := Geo.world(18.42760, -33.92600, 5)
	check(city.contact(field + Vector3(100, 38, 0)) and not city.contact(field + Vector3.UP * 38),
			"stadium with open roof")
	check(city.contact(fort + Vector3.UP * 4) and not city.contact(fort + Vector3.UP * 27),
			"castle")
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
