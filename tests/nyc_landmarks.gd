extends SceneTree

const Geo := preload("res://scenery/nyc/geo.gd")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const Elevated := preload("res://scenery/nyc/life/elevated.gd")

class FlatBay extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 2.5


var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


## A point in the frame of a kit model, on the flat test ground.
func _on(model: String, x: float, z: float, height: float) -> Vector3:
	var site: Array = Reserves.SITES[model]
	var frame := Transform3D(Basis(Vector3.UP, deg_to_rad(-site[2])), Geo.world(site[0], site[1], 2.5))
	return frame * Vector3(x, height, z)


func _test_arch(city: Node3D) -> void:
	var span := city.find_child("Bayonne", true, false) as MeshInstance3D
	var data: Dictionary = span.get_meta("extras")
	var middle: float = (data.arch[0] + data.arch[1]) * 0.5
	var rib := span.to_global(Vector3(middle, data.arch[3] - 2.0, data.width * 0.5))
	check(city.contact(rib), "Bayonne arch")
	check(not city.contact(rib + Vector3.UP * 12.0), "clear above the Bayonne arch")


func _test_bustle(city: Node3D) -> void:
	var life = city.find_child("Bustle", true, false)
	check(life != null, "city life")
	if not life:
		return
	life.seek(0.0)
	check(life.air.craft.size() == 3, "sightseeing helicopters")
	for craft in life.air.craft + [life.air.airship]:
		var start: Vector3 = craft.position
		life.seek(4.0)
		check(craft.position.distance_to(start) > 20.0, craft.name + " moves")
		check(craft.position.y > 200.0, craft.name + " stays above the river traffic")
		life.seek(0.0)
		check(craft.position.distance_to(start) < 0.1, craft.name + " replays")
	# The tram crosses at a safe height and both cabins meet half way.
	for second in range(0, 420, 5):
		life.seek(second)
		for cabin in life.tram.cabins:
			var over: float = -cabin.position.z / life.tram._length
			check(over >= -0.001 and over <= 1.001, "tram keeps to its cables")
			if over > 0.46 and over < 0.82:
				check(cabin.position.y > 45.0, "tram clears the East River")
	check(life.elevated.lines.size() > 100, "elevated railways")
	check(life.elevated.trains.size() > 60, "trains on the elevated railways")
	for line: PackedVector3Array in life.elevated.lines:
		for i in range(1, line.size()):
			var run := Vector2(line[i].x - line[i - 1].x, line[i].z - line[i - 1].z).length()
			if absf(line[i].y - line[i - 1].y) > maxf(run, 4.0) * 0.16:
				check(false, "gentle grade at %s" % Geo.lon_lat(Vector2(line[i].x, line[i].z)))
				break
	life.seek(100.0)
	var train: Array = life.elevated.trains[0]
	var cars: MultiMesh = train[2].multimesh
	check(cars.instance_count == Elevated.CARS, "eight-car trains")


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
	for name in ["Liberty", "WonderWheel", "Brooklyn", "Manhattan", "Williamsburg", "Queensboro",
			"Washington", "Verrazzano", "Triborough", "Whitestone", "ThrogsNeck", "Bayonne", "Goethals",
			"HenryHudson", "Flyovers"] + Reserves.SITES.keys():
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	check(city.contact(Geo.world(-74.04450, 40.68925, 70)), "Liberty robe")
	check(not city.contact(Geo.world(-74.04450, 40.68925, 104)), "clear above Liberty")
	check(city.contact(_on("OneWorld", 0, 0, 500)), "One World Trade Center spire")
	check(city.contact(_on("EmpireState", 0, 0, 360)), "Empire State mast")
	check(not city.contact(_on("EmpireState", 40, 0, 200)), "beside the Empire State Building")
	check(city.contact(_on("Chrysler", 0, 0, 240)), "Chrysler crown")
	check(city.contact(_on("Park432", 0, 0, 400)), "432 Park Avenue")
	check(not city.contact(_on("YankeeStadium", 0, 0, 20)), "open sky over the infield")
	check(city.contact(_on("HellGate", 8, 10, 42)) and not city.contact(_on("HellGate", 8, 10, 20)),
			"Hell Gate carries trains over the river")
	check(city.contact(_on("HellGate", -110.7, -94.8, 55)), "Hell Gate portal tower")
	check(city.contact(_on("HellGate", 1.5, 16.5, 72)), "Hell Gate arch")
	check(not city.contact(_on("HellGate", 8, 10, 55)), "clear between the Hell Gate trusses")
	_test_arch(city)
	_test_bustle(city)
	check(city.contact(Geo.world(-73.99690, 40.70615, 44)), "Brooklyn deck")
	check(not city.contact(Geo.world(-73.99690, 40.70615, 16)), "under Brooklyn")
	var flyover := Geo.world(-74.03180, 40.61076, 24) + Vector3(-46, 0, -6)
	check(city.contact(flyover) and not city.contact(flyover + Vector3.UP * 5), "Narrows ramps")
	var lamps = city.find_child("BridgeLights", true, false)
	city.set_night(true)
	check(lamps != null and lamps.visible and lamps.get_child_count() == 13, "night lighting")
	city.set_night(false)
	check(lamps != null and not lamps.visible, "day lighting")
	var traffic = city.find_child("Traffic", true, false)
	if traffic is MultiMeshInstance3D:
		var before: Transform3D = traffic.multimesh.get_instance_transform(0)
		city.advance(0.5)
		check(traffic.multimesh.instance_count > 1200, "Busy traffic on every bridge")
		if DisplayServer.get_name() != "headless":
			check(before != traffic.multimesh.get_instance_transform(0), "bridge traffic moves")
	else:
		check(false, "bridge traffic")
	print("NYC landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
