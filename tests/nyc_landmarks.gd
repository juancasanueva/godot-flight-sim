extends SceneTree

const Geo := preload("res://scenery/nyc/geo.gd")

class FlatBay extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 2.5


var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _init() -> void:
	call_deferred("_test")


func _test() -> void:
	var kit = load("res://scenery/nyc/landmarks/landmarks.gd")
	if not kit or not kit.can_instantiate():
		quit(1)
		return
	var bay := FlatBay.new()
	root.add_child(bay)
	var city = kit.new()
	bay.add_child(city)
	city.setup(bay)
	for name in ["Liberty", "OneWorld", "EmpireState", "Chrysler", "Brooklyn", "Manhattan",
			"Williamsburg", "Queensboro", "Washington", "Verrazzano", "Flyovers"]:
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	check(city.contact(Geo.world(-74.04450, 40.68925, 70)), "Liberty robe")
	check(not city.contact(Geo.world(-74.04450, 40.68925, 104)), "clear above Liberty")
	check(city.contact(Geo.world(-74.01338, 40.71274, 500)), "One World Trade Center spire")
	check(city.contact(Geo.world(-73.99690, 40.70615, 44)), "Brooklyn deck")
	check(not city.contact(Geo.world(-73.99690, 40.70615, 16)), "under Brooklyn")
	var flyover := Geo.world(-74.03180, 40.61076, 24) + Vector3(-46, 0, -6)
	check(city.contact(flyover) and not city.contact(flyover + Vector3.UP * 5), "Narrows ramps")
	var lamps = city.find_child("BridgeLights", true, false)
	city.set_night(true)
	check(lamps != null and lamps.visible and lamps.get_child_count() == 10, "night lighting")
	city.set_night(false)
	check(lamps != null and not lamps.visible, "day lighting")
	var traffic = city.find_child("Traffic", true, false)
	if traffic is MultiMeshInstance3D:
		var before: Transform3D = traffic.multimesh.get_instance_transform(0)
		city.advance(0.5)
		check(traffic.multimesh.instance_count > 1200, "Busy traffic on all six bridges")
		if DisplayServer.get_name() != "headless":
			check(before != traffic.multimesh.get_instance_transform(0), "bridge traffic moves")
	else:
		check(false, "bridge traffic")
	print("NYC landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
