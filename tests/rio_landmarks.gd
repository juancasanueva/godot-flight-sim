extends SceneTree

const Geo := preload("res://scenery/rio/geo.gd")


class Hills extends Node3D:
	func height_at(x: float, z: float) -> float:
		var ll := Geo.lon_lat(Vector2(x, z))
		if ll.y > -22.9 or ll.y < -22.954:
			return 5.0
		if ll.x < -43.2:
			return 710.0
		return 396.0 if ll.x > -43.16 else 220.0


var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _init() -> void:
	call_deferred("_test")


func _test() -> void:
	var script = load("res://scenery/rio/landmarks/landmarks.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var hills := Hills.new()
	root.add_child(hills)
	var city = script.new()
	hills.add_child(city)
	city.setup(hills)
	for name in ["CristoRedentor", "Sugarloaf", "UrcaEast", "UrcaWest", "PraiaVermelha",
			"Bondinho", "Cable", "RioNiteroi", "Approaches"]:
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	var christ := city.find_child("CristoRedentor", true, false) as MeshInstance3D
	check(christ.position.is_equal_approx(Geo.world(-43.21049, -22.95191, 710)), "Corcovado anchor")
	check(is_equal_approx(christ.get_aabb().end.y, 38.0) and christ.get_aabb().size.x >= 28,
			"statue, pedestal and outstretched arms")
	check(city.contact(christ.position + Vector3.UP * 4)
			and city.contact(christ.to_global(Vector3(11, 31, 0))), "pedestal and sleeve")
	check(not city.contact(christ.position + Vector3.UP * 39)
			and not city.contact(christ.to_global(Vector3(11, 19, 0))), "clear of statue")
	var channel := Geo.world(-43.15817, -22.870884, 70)
	check(city.contact(channel) and not city.contact(channel + Vector3.UP * 4), "high span")
	check(not city.contact(channel - Vector3.UP * 12), "ship clearance")
	check(city.contact(channel + Vector3(149.3, -50, 14.6)), "channel pier")
	var ramp := Geo.world(-43.21805, -22.88744, 13)
	check(city.contact(ramp) and not city.contact(ramp + Vector3.UP * 6), "west ramp")
	var lights := city.find_child("BridgeLights", true, false) as Node3D
	city.set_night(true)
	check(lights.visible and lights.get_child_count() >= 2, "bridge and ramp lights")
	city.set_night(false)
	check(not lights.visible, "daylight")
	var car := city.find_child("Bondinho", true, false) as MeshInstance3D
	var start := car.position
	var traffic := city.find_child("Traffic", true, false) as MultiMeshInstance3D
	var fleet := traffic.multimesh
	check(fleet.instance_count > 500, "bridge traffic")
	var first := fleet.get_instance_transform(0)
	var last := fleet.get_instance_transform(fleet.instance_count - 1)
	city.advance(12)
	check(start.distance_to(car.position) > 5 and city.contact(car.position), "moving cable car")
	if DisplayServer.get_name() != "headless":
		check(first != fleet.get_instance_transform(0)
				and last != fleet.get_instance_transform(fleet.instance_count - 1), "road traffic moves")
	city.seek(0)
	check(start == car.position and first == fleet.get_instance_transform(0), "replay")
	_wonders(city)
	_shore(city, hills)
	print("Rio landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Each model touches where it is solid, and stays open where it is open.
# Points are metres east, up and south in the frame of the model.
func _wonders(city: Node3D) -> void:
	for site in [["Maracana", Vector3(-3.7, 34, 128), Vector3(-3.7, 20, 7.8)],
			["Sambadrome", Vector3(345, 28, -8), Vector3(345, 12, -20)],
			["MuseumOfTomorrow", Vector3(0, 12, 0), Vector3(0, 40, 0)],
			["MetropolitanCathedral", Vector3(0, 40, 0), Vector3(40, 60, 0)],
			["ArcosDaLapa", Vector3(0, 12, 0), Vector3(3.55, 4, 0)],
			["NiteroiMuseum", Vector3(15, 13, 0), Vector3(15, 5, 0)],
			["RioStar", Vector3(0, 85, 0), Vector3(38, 85, 0)],
			["NiltonSantos", Vector3(6.1, 38, 100), Vector3(6.1, 20, -3.5)]]:
		var art := city.find_child(site[0], true, false) as MeshInstance3D
		check(art != null and art.mesh.get_surface_count() > 2, site[0] + " artwork")
		if not art:
			continue
		check(city.contact(art.to_global(site[1])), site[0] + " is solid")
		check(not city.contact(art.to_global(site[2])), site[0] + " is open")
		city.set_night(true)
		check((art.get_surface_override_material(0) as StandardMaterial3D).emission_enabled, site[0] + " floodlights")
		city.set_night(false)
		check(not (art.get_surface_override_material(0) as StandardMaterial3D).emission_enabled, site[0] + " by day")
	var rim := city.find_child("RioStarRim", true, false) as Node3D
	check(rim.global_position.distance_to(city.find_child("RioStar", true, false).global_position) < 47.0, "wheel on its axle")
	city.seek(75)
	check(is_equal_approx(rim.rotation.z, TAU / 4.0), "a quarter turn in 75 seconds")
	city.seek(0)
	check(is_zero_approx(rim.rotation.z), "wheel replay")


func _shore(city: Node3D, hills: Hills) -> void:
	for name in ["copacabana", "ipanema"]:
		check(city.find_child("Promenade_" + name + "*", true, false) != null, name + " promenade")
	for i in 9:
		var wing := city.find_child("Glider_%d" % i, true, false) as Node3D
		check(wing != null, "glider %d" % i)
		if not wing:
			continue
		city.seek(30)
		var from := wing.position
		city.seek(31)
		var speed := from.distance_to(wing.position)
		check(speed > 4 and speed < 40, "glider %d flies at %.1f m/s" % [i, speed])
		for s in range(0, 420, 7):
			city.seek(s)
			check(wing.position.y > hills.height_at(wing.position.x, wing.position.z), "glider %d above ground" % i)
		city.set_night(true)
		check(not wing.visible, "gliders land before dark")
		city.set_night(false)
	city.seek(0)
