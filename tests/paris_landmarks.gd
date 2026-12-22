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
			"Royal", "NeufSouth", "NeufNorth", "Flyover", "Pantheon", "Madeleine", "Garnier",
			"GrandPalais", "PetitPalais", "Orsay", "InvalidesDome", "JulyColumn", "VendomeColumn",
			"SainteChapelle", "SaintJacques", "MoulinRouge", "GrandeArche", "Pompidou", "Geode",
			"LouisVuitton", "StadeDeFrance", "ParcDesPrinces", "Philharmonie"]:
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
	_kits(city, banks)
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
	_life(city)
	print("Paris landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _kits(city: Node3D, banks: Node3D) -> void:
	for row: Array in [
			["Grande Arche opening", 2.235874, 48.892565, 50, false], ["Grande Arche roof", 2.235874, 48.892565, 104, true],
			["Panthéon dome", 2.346102, 48.846199, 60, true], ["above the Panthéon", 2.346102, 48.846199, 100, false],
			["Dôme des Invalides", 2.312546, 48.855028, 60, true], ["Garnier", 2.331717, 48.872017, 20, true],
			["Centre Pompidou", 2.352440, 48.860530, 25, true], ["Géode", 2.388656, 48.894568, 18, true],
			["Stade de France bowl", 2.360090, 48.924460, 30, false], ["Stade de France turf", 2.360090, 48.924460, 0.2, true],
			["Parc des Princes bowl", 2.253030, 48.841440, 25, false], ["July Column", 2.369139, 48.853166, 30, true],
			["Notre-Dame", 2.34990, 48.85297, 20, true], ["Sacré-Cœur dome", 2.34306, 48.88670, 55, true]]:
		var p := Geo.world(row[1], row[2], 6.0 + row[3])
		check(city.contact(p) == row[4], row[0])
	# The bowls sit off their anchors; contact must follow the stands.
	for stadium: String in ["StadeDeFrance", "ParcDesPrinces"]:
		var art := city.find_child(stadium, true, false) as MeshInstance3D
		var middle := art.get_aabb().get_center()
		var ring: Array = art.get_meta("extras").drums
		check(Vector2(ring[0], ring[1]).distance_to(Vector2(middle.x, middle.z)) < 0.6, stadium + " contact is centred")
	var pipes := city.find_child("Pompidou", true, false) as MeshInstance3D
	check(city.contact(pipes.to_global(Vector3(-34.5, 20, 0)))
			and not city.contact(pipes.to_global(Vector3(27.5, 20, 0))), "Pompidou contact follows its pipes")
	check(city.find_child("Change", true, false).get_meta("extras").piers.size() == 4, "three arches at Pont au Change")
	# Every crossing carries its deck at mid span and leaves the water free.
	const Reserves := preload("res://scenery/paris/landmarks/reserves.gd")
	var spans := {}
	for art: Node in city.find_children("*", "MeshInstance3D", true, false):
		var data: Dictionary = art.get_meta("extras", {})
		if data.has("bridge"):
			spans[int(data.bridge)] = art
	check(spans.size() == Reserves.BRIDGES.size(), "one model for each of %d crossings" % Reserves.BRIDGES.size())
	for i: int in spans:
		var geo: Array = Reserves.BRIDGES[i]
		var a := Geo.project(geo[0], geo[1])
		var b := Geo.project(geo[2], geo[3])
		check(absf(a.distance_to(b) - spans[i].get_meta("extras").length) < 1.0, "%s length" % spans[i].name)
	# Berths keep clear of the crossings; the sails turn on their mill.
	const Moorings := preload("res://scenery/paris/life/moorings.gd")
	var arts: Array = Reserves.BRIDGES[11]
	var middle := (Geo.project(arts[0], arts[1]) + Geo.project(arts[2], arts[3])) * 0.5
	check(Moorings._bridged(middle) and not Moorings._bridged(middle + Vector2(-140, 0)), "berths avoid bridges")
	var barge := Moorings.new()
	banks.add_child(barge)
	barge.setup(PackedVector4Array([Vector4(middle.x, middle.y, 1, 0), Vector4(middle.x - 140, middle.y, 1, 0)]), StandardMaterial3D.new())
	check(barge.get_child_count() == 1 and barge.get_child(0).multimesh.instance_count == 1, "one free berth")
	barge.free()


func _life(city: Node3D) -> void:
	var air = city.find_child("Patrouille", true, false)
	var dress = city.find_child("NightDress", true, false)
	var balloon = city.find_child("TetheredBalloon", true, false)
	var sails := city.find_child("MoulinSails", true, false) as Node3D
	check(air != null and air.jets.size() == 8 and dress != null and balloon != null and sails != null, "city life")
	if failed:
		return
	city.seek(58.0)
	var first: Array = [air.jets[0].transform, air.jets[6].transform, balloon.craft.transform, sails.transform]
	# The leader follows the axis over the Arc de Triomphe.
	var arc := Geo.project(2.29503, 48.87379)
	var near := INF
	for i in 160:
		city.seek(i * 0.5)
		var at: Vector3 = air.jets[0].global_position
		near = minf(near, arc.distance_to(Vector2(at.x, at.z)))
		for jet: Node3D in air.jets:
			if jet.global_position.y < 260.0 or not jet.global_position.is_finite():
				check(false, "flypast stays above the roofs")
				return
	check(near < 160.0, "flypast over the Arc de Triomphe, %.0f m" % near)
	city.seek(58.0)
	check(first == [air.jets[0].transform, air.jets[6].transform, balloon.craft.transform, sails.transform], "city life replay")
	# A full circuit joins without a jump.
	var lap: float = air.circuit()
	for s in [0.0, air._leg, air._leg + PI * 1300.0, 2.0 * air._leg + PI * 1300.0]:
		check(air.track(s - 0.5).origin.distance_to(air.track(s + 0.5).origin) < 1.1, "circuit joint at %.0f of %.0f" % [s, lap])
	city.set_night(true)
	city.seek(30.0)
	check(dress.visible and dress._bulbs.visible, "tower glitters on the hour")
	city.seek(100.0)
	check(dress.visible and not dress._bulbs.visible, "tower rests between shows")
	city.set_night(false)
	check(not dress.visible, "no beacon by day")
