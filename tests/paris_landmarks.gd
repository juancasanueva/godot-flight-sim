extends SceneTree

const Geo := preload("res://scenery/paris/geo.gd")


class Banks extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 6.0


var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _init() -> void:
	call_deferred("_test")


func _test() -> void:
	var kit = load("res://scenery/paris/landmarks/landmarks.gd")
	if not kit or not kit.can_instantiate():
		quit(1)
		return
	var banks := Banks.new()
	root.add_child(banks)
	var city = kit.new()
	banks.add_child(city)
	city.setup(banks)
	for name in ["Eiffel", "Triomphe", "NotreDame", "Louvre", "SacreCoeur", "Montparnasse",
			"Iena", "BirHakeim", "Debilly", "Alma", "Invalides", "AlexandreIII", "Concorde",
			"Royal", "NeufSouth", "NeufNorth", "Flyover"]:
		var art = city.find_child(name, true, false)
		check(art is MeshInstance3D and art.mesh.get_surface_count() > 0, name + " artwork")
	var eiffel := Geo.world(2.29450, 48.85826, 6)
	check(city.contact(eiffel + Vector3.UP * 315), "Eiffel antenna")
	check(not city.contact(eiffel + Vector3.UP * 334), "above Eiffel")
	check(not city.contact(eiffel + Vector3.UP * 22), "below Eiffel")
	var arc := Geo.world(2.29503, 48.87379, 6)
	check(not city.contact(arc + Vector3.UP * 14), "under Arc de Triomphe")
	check(city.contact(arc + Vector3.UP * 42), "Arc de Triomphe attic")
	var concorde := Geo.world(2.321130, 48.865477, 6)
	var obelisk := city.find_child("Obelisk", true, false) as MeshInstance3D
	check(obelisk and obelisk.position.is_equal_approx(concorde)
			and is_equal_approx(obelisk.get_aabb().end.y, 29.0), "Luxor obelisk on its pedestal")
	check(city.contact(concorde + Vector3(1.5, 2, 0)), "Obelisk pedestal")
	check(city.contact(concorde + Vector3.UP * 27), "Obelisk shaft")
	check(not city.contact(concorde + Vector3(1.5, 22, 0))
			and not city.contact(concorde + Vector3.UP * 30), "Clear beside and above the taper")
	var deck := Geo.world(2.313544, 48.863643, 10)
	check(city.contact(deck), "Alexandre III deck")
	check(not city.contact(deck - Vector3.UP * 7), "under Alexandre III")
	var ramp := Geo.world(2.3587, 48.9004, 6) + Vector3(-2, 14, -3)
	check(city.contact(ramp) and not city.contact(ramp + Vector3.UP * 5), "A1 flyover")
	# Check both ferry lanes against the actual pier and vault layout.
	const Harbor := preload("res://scenery/paris/harbor.gd")
	var route := Harbor.RiverRoute.new(Harbor.CENTRAL, 0, 1)
	var period := 2.0 * (route.straight + PI * route.radius)
	for i in ceili(period / 2.0):
		var roof := route.sample(i * 2.0).origin + Vector3.UP * 5.0
		if city.contact(roof):
			check(false, "Seine launch clearance at %s" % roof)
			break
	var lamps = city.find_child("BridgeLights", true, false)
	city.set_night(true)
	check(lamps != null and lamps.visible and lamps.get_child_count() >= 10, "night lighting")
	city.set_night(false)
	check(not lamps.visible, "day lighting")
	var traffic = city.find_child("Traffic", true, false)
	var before: Transform3D = traffic.multimesh.get_instance_transform(0)
	var last: int = traffic.multimesh.instance_count - 1
	var car: Transform3D = traffic.multimesh.get_instance_transform(last)
	city.advance(0.5)
	check(traffic.multimesh.instance_count >= 100, "bridge traffic")
	if DisplayServer.get_name() != "headless":
		check(before != traffic.multimesh.get_instance_transform(0), "bridge traffic moves")
		check(car.origin.distance_to(ramp) < 400 and car != traffic.multimesh.get_instance_transform(last),
				"traffic moves on the flyover")
		city.seek(0)
		check(before == traffic.multimesh.get_instance_transform(0), "traffic replay")
	print("Paris landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
