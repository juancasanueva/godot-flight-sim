extends "res://tests/campaign_sortie.gd"
## The same sortie in the realistic flight model: take-off, wingmen through a hard climb
## and turns, a fight in which everybody has the limits of the own type, and home.


# A stick and a lever for the modes in which the jet levels itself: they set bank and slope.
class Pad:
	extends "res://flight/pilot/controller.gd"
	var held := Vector3.ZERO
	var lever := 0.0

	func stick() -> Vector3:
		return held

	func power() -> float:
		return lever

	func follow(throttle: float, _dt: float) -> float:
		return throttle


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	Archive.path = "user://test-campaign-forces-%d.war" % Time.get_ticks_usec()
	game = load("res://flight.tscn").instantiate()
	game.settings.path = "user://test-campaign-forces-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	game.settings.values[game.settings.FLIGHT_MODEL] = 1
	game.settings.values[game.settings.FLIGHT_CONTROLS] = 1
	game.sync_flight_model()
	ops = game.missions
	ops.folder = "user://test-campaign-forces-%d" % Time.get_ticks_usec()
	campaign = ops.campaign
	sortie = campaign.sortie
	var stick = game.pad
	game.pad = Pad.new()
	await opening()
	await departure()
	formation()
	armies()
	batteries()
	fighters()
	landing()
	game.pad = stick
	Archive.discard()
	DirAccess.remove_absolute(game.settings.path)
	print("CAMPAIGN FORCES: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func steer(bank: float, slope: float, pace: float) -> void:
	var plane = game.plane
	game.pad.held = Vector3(bank / plane.BANK_LIMIT, slope / plane.PITCH_LIMIT, 0)
	game.pad.lever = clampf((pace - plane.speed) * .1, -1, 1)


func climb_out() -> void:
	hold(KEY_W, false)
	steer(0, .2 if game.plane.position.y < 500 else 0.0, 230)


# The wingmen keep up with a leader who climbs higher than any jet of the arcade model.
func formation() -> void:
	check(sortie.traffic.mates.all(func(j): return j.envelope == Airman.Envelope.of("Falcon")), "Wingmen with the limits of their type")
	var plane = game.plane
	var low: float = plane.position.y
	for i in 60 * 50:
		steer(-1.1, .25, 230)
		game._physics_process(DT)
	check(game.state == game.FLYING and plane.position.y > low + 2000, "A long climb in a turn: %.0f m" % plane.position.y)
	for jet in sortie.traffic.mates:
		var far: float = jet.frame.origin.distance_to(plane.position)
		check(far < 500, "They climb along: %.0f m" % far)
	steer(0, 0, 200)
	plane.position = Vector3(plane.position.x, 900, plane.position.z)


func fighters() -> void:
	var crew := patrol()
	check(crew.all(func(j): return j.envelope == Airman.Envelope.of(j.type)), "The enemy with the limits of theirs")
	var fought := [false, false]
	circle(Vector2(13000, 12000), 1500, 800, 40, func() -> bool:
		fought[0] = fought[0] or crew.any(func(j): return j.foe != null)
		fought[1] = fought[1] or sortie.traffic.mates.any(func(j): return j.foe != null and j.prey in crew)
		for jet in crew + sortie.traffic.mates:
			if jet.here():
				check(jet.speed > 1.2 * jet.envelope.stall(jet.frame.origin.y), "Nobody falls out of the sky")
				check(jet.frame.origin.y < 1350 or jet in sortie.traffic.mates, "Below the clouds")
		# One is left for the player.
		return failed or fought == [true, true] and crew.filter(func(j): return j.here()).size() < 2)
	check(fought == [true, true], "They attack and the wingmen take them on: %s" % [fought])
	var target = crew.filter(func(j): return j.here())
	if target:
		var kills: int = sortie.kills.size()
		destroy(target[0])
		fly(.1)
		check(sortie.kills.size() == kills + 1, "A kill for the player")
