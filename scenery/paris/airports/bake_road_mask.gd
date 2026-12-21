extends SceneTree
## Run after bake_cdg.py; the game only reads the compressed bit mask.

const Sites := preload("res://scenery/paris/airports/sites.gd")
const Mask := preload("res://scenery/airport/apron_mask.gd")


func _initialize() -> void:
	var airport: Dictionary = Sites.fields()[0]
	var baker := Mask.new()
	var boxes: Array = preload("res://models/paris/cdg_bounds.json").data
	if not baker.build(airport, airport.pavement_texture, boxes, Vector2i(8192, 4096)):
		push_error("Missing or incompatible CDG pavement chart")
		quit(1)
		return
	var error := ResourceSaver.save(baker.mask, "res://scenery/paris/airports/road_mask.res", ResourceSaver.FLAG_COMPRESS)
	if error != OK:
		push_error(error_string(error))
	quit(int(error != OK))
