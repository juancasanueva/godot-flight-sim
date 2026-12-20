extends "res://scenery/nyc/terrain/photos.gd"
## Preserve the original IGN tile grid in both levels of imagery.

const PACK := "res://scenery/paris/terrain/"


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	var area := stitch(Rect2i(8284, 5620, 32, 32), "jpg", "IGN")
	var core := stitch(Rect2i(33180, 22532, 32, 24), "core", "IGN")
	if not area or not core:
		quit(1)
		return
	var result := area.save_jpg(PACK + "region.jpg", 0.9)
	result |= core.save_jpg(PACK + "central.jpg", 0.91)
	area.resize(2048, 2048, Image.INTERPOLATE_LANCZOS)
	result |= area.save_jpg(PACK + "map.jpg", 0.9)
	quit(result)
