extends "res://tests/lighting.gd"

const DT := 1.0/60

func test() -> void:
	game = load("res://flight.tscn").instantiate()
	root.add_child(screen)
	screen.add_child(game)
	game.set_physics_process(false)
	game.start(3, game.FLYING)
	var sky = game.weather
	sky.seek_weather(0,7,0,true)
	for altitude in [1890,4600]:
		var cloud := Vector3.ZERO
		var gap := Vector3.ZERO
		for x in range(-8000,16000,125):
			var eye := Vector3(x,altitude,0)
			sky.visibility_at(eye)
			if sky.cloud_amount > 0.8:
				cloud = eye
			elif sky.cloud_amount == 0:
				gap = eye
		check(cloud.y == altitude and gap.y == altitude, "Find fair cloud and gap")
		for p in [cloud,gap]:
			# The camera is deliberately outside this deck.
			game.plane.spawn(p,0)
			game.place_jet()
			game.presentation.update(0)
			var gust: Vector3 = game.presentation.wind
			game._physics_process(DT)
			if p == cloud:
				check(gust.length() > 0 and gust.length() < 15, "Bounded gust at %d m" % altitude)
				check(game.plane.roll != 0 and game.plane.position.y != altitude, "Buffeting at %d m" % altitude)
			else:
				check(gust == Vector3.ZERO and game.plane.roll == 0 and game.plane.position.y == altitude,
					"Calm in the gap at %d m" % altitude)
	for mode in [1,2]:
		approach(mode)
	print("Wind: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func approach(mode: int) -> void:
	game.start(6, game.FLYING)
	# Exercise the approach without writing a result to the player's logbook.
	game.book.begin(game.plane,-1)
	var sky = game.weather
	var plane = game.plane
	var origin: Vector3 = plane.position
	var heading: float = plane.yaw
	var right: Vector3 = plane.attitude().x
	sky.seek_weather(0,7,mode,true)
	game.presentation.update(0)
	var wind: Vector3 = game.presentation.wind
	var crosswind := wind.dot(right)
	check(absf(crosswind) > 1, "Crosswind on final")
	game.jet.position.y = 3500
	game.presentation.update(0)
	check(absf(game.presentation.wind.dot(right) - crosswind) > 0.5, "Wind shear above the lower deck")
	game.place_jet()
	sky.seek_weather(11,7,mode,true)
	game.presentation.update(0)
	check(absf(game.presentation.wind.dot(right) - crosswind) > 0.05, "Wind shifts over time")
	sky.seek_weather(40,7,mode,true)
	game.presentation.update(0)
	check(game.presentation.wind.dot(right)*crosswind < 0, "Crosswind can change sides")
	# Seek without drawing another frame: physics must not integrate stale presentation wind.
	sky.seek_weather(0,7,mode,true)
	game._physics_process(DT)
	check(absf(right.dot(plane.position-origin) - crosswind*DT) < 0.002, "Manual drift exactly once")
	game.pad.axes[JOY_AXIS_TRIGGER_LEFT] = 1.0
	game._physics_process(DT)
	check(game.runway.assist and (plane.yaw-heading)*crosswind > 0, "Assist crabs into wind")
	for i in 2200:
		sky._process(DT)
		game._physics_process(DT)
		if game.runway.landed or game.state != game.FLYING:
			break
	check(game.runway.landed and game.book.assisted and absf(right.dot(plane.position-origin)) < 2,
		"Stay centered in shifting wind")
	check(is_equal_approx(plane.yaw,heading), "Straighten on touchdown")
	var contact: Vector3 = plane.position
	for i in 300:
		game._physics_process(DT)
	check(plane.speed == 0 and absf(right.dot(plane.position-contact)) < 0.2, "No wind drift on rollout")
	game.pad.axes.clear()
