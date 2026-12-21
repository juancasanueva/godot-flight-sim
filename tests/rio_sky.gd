extends SceneTree
## The sun crosses the north of Rio, at the angles chosen for the Bay presets.
const Weather := preload("res://sky/weather.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	change_scene_to_file("res://flight/destinations/rio.tscn")
	await scene_changed
	await process_frame
	var game = current_scene
	var sky = game.weather
	sky.set_hour(12)
	check(sky.direction.z < -0.2, "Noon sun north of Rio")
	sky.set_hour(8)
	check(sky.direction.x > 0.5, "Morning sun over the ocean")
	check(sky.fair_air_density < Weather.BASE_DENSITY, "Clear Rio air")
	game.start(9, game.FLYING)
	check(sky.night_amount < 0.2 and sky.direction.y < 0.2, "Dusk start still has light")
	quit(int(failed))
