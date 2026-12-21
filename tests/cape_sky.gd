extends SceneTree
## The sun crosses the north of a southern city; other cities keep their sky.
const Weather := preload("res://sky/weather.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var bay := Weather.new()
	root.add_child(bay)
	check(bay.solar_clock(17.65) == 17.65, "Bay presets keep their clock")
	bay.set_hour(12)
	check(bay.direction.z > 0.3, "Noon sun south of San Francisco")
	var before := {}
	for hour in [7.0, 12.0, 17.65]:
		bay.set_hour(hour)
		before[hour] = bay.direction.y
	bay.free()
	var sky := Weather.new()
	sky.locate(-33.93, 18.42, 30.0)
	root.add_child(sky)
	for hour in before:
		sky.set_hour(sky.solar_clock(hour))
		check(absf(sky.direction.y - before[hour]) < 0.09, "Similar light at the %.1f preset" % hour)
	sky.set_hour(sky.solar_clock(12))
	check(sky.direction.z < -0.3, "Noon sun north of Cape Town")
	sky.set_hour(sky.solar_clock(8))
	check(sky.direction.x > 0.5, "Morning sun in the east")
	sky.free()
	change_scene_to_file("res://flight/destinations/cape.tscn")
	await scene_changed
	await process_frame
	var game = current_scene
	game.weather.set_hour(13)
	check(game.weather.direction.z < 0, "Cape scene uses its own latitude")
	check(game.weather.fair_air_density < Weather.BASE_DENSITY, "Clear Cape air")
	game.start(9, game.FLYING)
	check(game.weather.night_amount < 0.2 and game.weather.direction.y < 0.2, "Dusk start still has light")
	quit(int(failed))
