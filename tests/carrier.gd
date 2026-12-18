extends "res://tests/chart.gd"
## Play both departures using the actual map, controls, scene and replay.

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_M)
	if game.chart.starts.size() != game.CUSTOM:
		push_error("Missing launch and recovery starts on the map")
		quit(1)
		return
	click(game.chart.pin(12))
	await shot("carrier_map")
	click(game.chart.LAUNCH.get_center())
	check(game.deck.restrained and game.plane.speed == 0, "parked on shuttle")
	var ship = game.carrier
	check(game.bay.height_at(ship.position.x,ship.position.z) == 0, "carrier offshore")
	check(ship.enterprise == ResourceLoader.exists("res://models/local/enterprise.glb"), "preferred ship")
	check(ship.jets.size() >= 6 and ship.crew.size() >= 6, "working flight deck")
	var arm = ship.crew[0].get_node("RightArm")
	var initial: Basis = arm.basis
	var lift = ship.lifts[0]
	var jet = lift.get_child(0)
	var relative: Transform3D = jet.transform
	await shot("catapult")
	key(KEY_I)
	await shot("deck_cockpit")
	check(game.panel.panel.deck_status == "CATAPULT", "carrier cockpit cue")
	key(KEY_I)
	for i in 420:
		game._physics_process(1.0/60)
	check(arm.basis != initial and lift.position.y < 18 and jet.transform == relative,
		"crew signal and elevator carries parked aircraft")
	var height: float = lift.position.y
	key(KEY_ESCAPE)
	game._physics_process(.25)
	check(lift.position.y == height, "pause freezes deck")
	key(KEY_ESCAPE)
	key(KEY_L)
	game.cinema.play_time = 0
	game.cinema.advance(0)
	game._process(0)
	check(lift.position.y > height, "replay restores deck clock")
	key(KEY_L)
	check(is_equal_approx(lift.position.y,height), "return from replay")
	hold(KEY_W,150)
	await shot("launch")
	check(game.audio.mix.rumble_db > -60, "catapult roll reaches the sound mix")
	check(game.deck.launching and ship.steam.visible and game.effects.trim.on_deck,
		"launch runs on the loaded gear with steam")
	hold(KEY_W,90)
	check(not game.deck.launching and game.plane.speed > 95 and game.plane.position.y > 22,
		"throttle releases catapult into free flight")
	key(KEY_R)
	check(game.deck.restrained and not ship.steam.visible, "retry clears catapult steam")
	key(KEY_M)
	click(game.chart.row(13).get_center())
	key(KEY_ENTER)
	check(game.route == 13 and not game.deck.restrained, "select angled approach")
	await shot("approach")
	hold(KEY_S,2100)
	check(game.state == game.FLYING and game.deck.landed and game.plane.speed == 0,
		"assisted arrest through gameplay")
	await shot("trapped")
	check(game.audio.mix.rumble_db <= -60, "no rumble after the stop")
	key(KEY_R)
	game.plane.position = ship.position + Vector3(22,35,36)
	game._physics_process(1.0/60)
	check(game.state == game.CRASH and not game.impact.water, "superstructure collision above water")
	key(KEY_6)
	check(game.runway.rolling and not game.deck.hard_contact, "SFO remains independent")
	quit(1 if failed else 0)

func hold(code: Key, ticks: int) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	for pressed in [true,false]:
		event.pressed = pressed
		Input.parse_input_event(event.duplicate())
		Input.flush_buffered_events()
		if pressed:
			for i in ticks:
				game._physics_process(1.0/60)
