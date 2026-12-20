extends "res://tests/chart.gd"

const Sites := preload("res://scenery/airport/sites.gd")
const STEP := 1.0 / 60


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	await process_frame
	var records: int = game.book.flights
	check(game.CUSTOM == 15, "Keep existing departure numbers")
	key(KEY_M)
	key(KEY_TAB)
	await shot("regional_airports")
	if game.chart.selected <= game.CUSTOM:
		check(false, "Tab opens regional airport departures")
		quit(1)
		return
	for site in Sites.FIELDS:
		await fly(site, false)
		key(KEY_M)
		key(KEY_DOWN)
		await fly(site, true)
		key(KEY_M)
		key(KEY_DOWN)
	check(game.chart.selected == 5, "San Francisco follows San Carlos on the Airports page")
	key(KEY_DOWN)
	check(game.chart.selected == 6, "SFO approach follows its departure")
	key(KEY_DOWN)
	check(game.chart.selected == game.REGIONAL, "Airport list wraps back to Oakland")
	key(KEY_UP)
	key(KEY_ENTER)
	check(game.route == 6 and game.runway.arrival and game.runway.code == "SFO", "Original SFO approach")
	key(KEY_M)
	check(game.chart.regional, "Reopen the airport page after flying to SFO")
	click(game.chart.airport_pin({"strips": game.airport.STRIPS}).get_center())
	check(game.chart.selected == 5, "KSFO pin selects original departure")
	click(game.chart.row(9).get_center())
	check(game.chart.selected == 6, "SFO approach row is clickable")
	click(game.chart.row(8).get_center())
	click(game.chart.LAUNCH.get_center())
	check(game.route == 5 and game.runway.rolling, "Fly from KSFO using the Airports tab")
	key(KEY_M)
	key(KEY_6)
	key(KEY_ENTER)
	check(game.route == 5 and game.runway.rolling, "Original SFO departure shortcut")
	key(KEY_M)
	click(game.chart.SWITCH.get_center())
	click(game.chart.airport_pin(Sites.FIELDS[-1]).get_center())
	click(game.chart.LAUNCH.get_center())
	check(game.runway.code == "KSQL" and game.runway.rolling, "Click an airport to stage its departure")
	key(KEY_7)
	for site in Sites.FIELDS:
		for strip in site.strips:
			manual_touchdown(strip)
			check(game.runway.code == site.code, "Identify actual touchdown airport")
	check(game.book.flights == records, "Other fields never score an SFO approach")
	print("Regional flights: ", "FAILED" if failed else "OK")
	quit(int(failed))


func fly(site: Dictionary, arrival: bool) -> void:
	var strip: Array = site.strips[0]
	var reverse: bool = not arrival and site.code in ["KHAF", "KSQL"]
	var origin: Vector2 = strip[int(reverse)]
	var axis := origin.direction_to(strip[int(not reverse)])
	var label: String = site.code + (" approach" if arrival else " departure")
	key(KEY_ENTER)
	await process_frame
	var spawn: Vector3 = game.plane.position
	var point := Vector2(spawn.x, spawn.z)
	check(game.state == game.FLYING and not game.chart.visible, label + " launches")
	check(game.start_name(game.route) == label, label + " HUD title")
	check(point.distance_to(origin + axis * (-1750 if arrival else 58)) < .1, label + " heading and start")
	check(game.effects.gear_down and game.effects.trim.extension == 1, label + " gear")
	game._physics_process(STEP)
	key(KEY_R)
	check(game.plane.position == spawn and game.runway.rolling != arrival, label + " retry")
	if arrival:
		game.pad.axes[JOY_AXIS_TRIGGER_LEFT] = 1.0
	else:
		game.pad.axes[JOY_AXIS_TRIGGER_RIGHT] = 1.0
		game.pad.axes[JOY_AXIS_LEFT_Y] = 1.0
	for i in (2600 if arrival else 300):
		game._physics_process(STEP)
		if game.state != game.FLYING or (arrival and game.plane.speed == 0):
			break
	game.pad.axes.clear()
	check(game.state == game.FLYING, "%s remained in bounds, clear of terrain at %s" % [label, game.plane.position])
	if arrival:
		check(game.runway.landed and game.plane.speed == 0 and not game.runway.hard_contact, label + " stopped")
	else:
		check(not game.runway.rolling and game.plane.position.y > 10, label + " rotation")


func manual_touchdown(strip: Array) -> void:
	var a: Vector2 = strip[0]
	var axis := a.direction_to(strip[1])
	var plane = game.plane
	game.runway.reset()
	plane.spawn(game.runway.Field.world(a + axis * 180, game.runway.FLOOR + .01), rad_to_deg(atan2(axis.x,-axis.y)))
	plane.pitch = -.05
	plane.speed = 90
	game._physics_process(STEP)
	check(game.runway.landed and game.state == game.FLYING, "Manual touchdown on runway " + strip[3])
