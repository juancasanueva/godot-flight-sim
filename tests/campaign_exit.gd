extends "res://tests/controls.gd"
## Out of a sortie of the campaign by the keys of the game: nothing of it stays behind.
const Archive := preload("res://flight/campaign/archive.gd")


func sortie() -> void:
	var campaign = game.missions.campaign
	campaign.screen.begin.emit(1, "Hornet")
	var war = campaign.war
	var ready := []
	for i in 60:
		if ready:
			break
		war.run(900)
		ready = war.flights.filter(func(f): return f.side == 0 and f.jets > 1 and f.status == 0 and f.type == "Hornet")
	check(not ready.is_empty(), "A flight of two or more within fifteen hours")
	campaign.screen.fly.emit(ready[0].id, 0)
	for i in 60:
		game._physics_process(1.0 / 60)
	check(game.missions.id == game.missions.Board.WAR and campaign.sortie.traffic.mates.size() > 0, "With wingmen")


func leave() -> void:
	game.missions.campaign.open()
	game.missions.campaign.screen.leave.emit()


## Nothing can hit a jet that has landed and is gone.
func landed() -> void:
	sortie()
	var traffic = game.missions.campaign.sortie.traffic
	var jet = traffic.mates[0]
	var range_field = game.cannon.training
	var id: int = range_field.targets.find(jet)
	check(id in range_field._aloft, "In the air to begin with")
	var now: float = game.cannon.rounds.elapsed
	jet.approach(PackedVector2Array([Vector2.ZERO, Vector2(3000, 0)]), 2)
	jet.duty = jet.Duty.LAND
	jet.frame.origin = Vector3(2000, 4, 0)
	jet.speed = 1
	while jet.gone == INF and now < game.cannon.rounds.elapsed + 5:
		traffic.steer(jet, now, .1)
		now += .1
	check(jet.gone < INF and id not in range_field._aloft, "A landed jet is off the range")
	key(KEY_0)
	key(KEY_0) # It asks first.


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	Archive.path = "user://test-exit-%d.war" % Time.get_ticks_usec()
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	sortie()
	key(KEY_0)
	key(KEY_0) # It asks first.
	check(is_equal_approx(game.weather.hour, 17.65), "Route 0 keeps its evening light: %.2f" % game.weather.hour)
	game.change_aircraft("Raptor")
	leave()
	check(game.effects.trim.airframe == "Raptor", "The jet chosen since then stays: %s" % game.effects.trim.airframe)
	for mission in [0, 1]:
		sortie()
		key(KEY_F3)
		game.missions.board._id = mission
		key(KEY_ENTER) # The range frees the wingmen: nobody may ask them anything after that.
		check(game.missions.id == mission and game.cannon.training.total() == [3, 4][mission], "On to mission %d" % mission)
	leave()
	check(game.effects.trim.airframe == "Raptor", "After sorties the player's own jet is back: %s" % game.effects.trim.airframe)
	sortie()
	key(KEY_0)
	key(KEY_0) # It asks first.
	game.change_aircraft("Falcon")
	sortie()
	key(KEY_0)
	key(KEY_0) # It asks first.
	leave()
	check(game.effects.trim.airframe == "Falcon", "Also one chosen between two sorties: %s" % game.effects.trim.airframe)
	landed()
	Archive.discard()
	print("CAMPAIGN EXIT: ", "FAILED" if failed else "OK")
	quit(int(failed))
