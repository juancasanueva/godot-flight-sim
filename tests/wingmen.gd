extends "res://tests/lighting.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Wingmen := preload("res://flight/wingmen.gd")
const DT := 1.0 / 60


func fly(pair: Wingmen, frames: int, stick := Vector3.ZERO) -> void:
	for i in frames:
		game.plane.step(DT, stick, 0)
		game.place_jet()
		pair.advance(game, DT)


func station(jet: Node3D) -> Vector3:
	return game.plane.attitude(0).inverse() * (jet.position - game.plane.position)


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.start(3, game.FLYING)
	var pair := Wingmen.new()
	game.add_child(pair)
	var original: Transform3D = game.jet.transform
	pair.join(game)
	check(pair.jets.size() == 2 and pair.pattern == 0, "One pair joins in Delta")
	var port := pair.jets[0]
	var starboard := pair.jets[1]
	check(station(port).x < -19 and station(starboard).x > 19 and
		station(port).z > 14 and station(starboard).z > 14, "Start wide and aft")
	check(game.jet.transform == original and game.plane.position == original.origin,
		"Joining does not move the leader")
	game.effects.set_livery(2)
	fly(pair, 180)
	for jet in pair.jets:
		var trim := jet.get_node("Exterior/Trim")
		check(trim.finish.get_shader_parameter("scheme") == 2 and trim.pilot.is_visible_in_tree() and
			not trim.gear.visible and trim.starboard.is_visible_in_tree(), "Painted, piloted and gear up")
		check(jet.find_children("*", "AudioStreamPlayer", true, false).is_empty(),
			"No additional flight audio")
		check(absf(absf(station(jet).x) - 19) < 1 and absf(station(jet).z - 14) < 1,
			"Close onto the moving Delta stations")
	pair.pattern = 1
	fly(pair, 10)
	check(station(port).z > 9 and station(port).z < 14, "Reform progressively, not by snapping")
	fly(pair, 170)
	check(station(port).distance_to(Vector3(-22,0,0)) < 2 and
		station(starboard).distance_to(Vector3(22,0,0)) < 2, "Line abreast")
	pair.pattern = 2
	fly(pair, 240)
	check(station(port).distance_to(Vector3(-33,0,25)) < 2 and
		station(starboard).distance_to(Vector3(33,0,25)) < 2, "Open wedge")
	pair.pattern = 0
	for tick in 240:
		var previous := port.position
		fly(pair, 1, Vector3(1 if tick < 120 else -1, 0, 0))
		if tick == 12:
			check(port.basis.y.y > game.jet.basis.y.y and port.basis.y.y < 1.0,
				"Wingman banks into a turn after the leader")
		check(station(port).x < -14 and station(starboard).x > 14 and
			port.position.distance_to(previous) < 5, "Maintain spacing through roll reversal")
	fly(pair, 240)
	check(station(port).distance_to(Vector3(-19,0,14)) < 2 and
		station(starboard).distance_to(Vector3(19,0,14)) < 2, "Rejoin after the turn")
	pair.pattern = 2
	pair.dismiss()
	check(pair.jets.is_empty() and not is_instance_valid(port) and not is_instance_valid(starboard)
		and pair.pattern == 0, "Dismiss both jets and reset formation")
	if "Tomcat" in Aircraft.available():
		game._switch_aircraft("Tomcat")
	game.plane.spawn(Vector3(7980, 1, 2240), 0)
	game.place_jet()
	pair.join(game)
	for i in 2:
		for jet in pair.jets:
			var p := jet.position
			check(p.y >= game.bay.height_at(p.x, p.z) + 10, "Clear terrain under each wingman")
			check(jet.get_node("Exterior/Trim").airframe == game.effects.trim.airframe,
				"Rejoin in the leader's current aircraft")
		fly(pair, 10)
	pair.dismiss()
	quit(1 if failed else 0)
