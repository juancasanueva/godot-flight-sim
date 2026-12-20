extends SceneTree
## Stitch imagery tiles without resampling. Use a smaller map for the cockpit and HUD.

const OUTPUT := "res://scenery/nyc/terrain/"


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	var area := stitch(Rect2i(4812, 6148, 28, 24), "jpg")
	var core := stitch(Rect2i(19288, 24616, 24, 32), "core")
	if not area or not core:
		quit(1)
		return
	var result := area.save_jpg(OUTPUT + "region.jpg", 0.9)
	result |= core.save_jpg(OUTPUT + "manhattan.jpg", 0.91)
	area.resize(1792, 1536, Image.INTERPOLATE_LANCZOS)
	result |= area.save_jpg(OUTPUT + "map.jpg", 0.9)
	quit(result)


func stitch(bounds: Rect2i, suffix: String, provider := "USGS") -> Image:
	var dir := OS.get_cmdline_user_args()[0]
	var result := Image.create_empty(bounds.size.x * 256, bounds.size.y * 256, false, Image.FORMAT_RGB8)
	for y in range(bounds.position.y, bounds.end.y):
		for x in range(bounds.position.x, bounds.end.x):
			var path := dir.path_join("%d-%d.%s" % [x, y, suffix])
			var tile := Image.new()
			var data := FileAccess.get_file_as_bytes(path)
			if data.is_empty():
				printerr("Missing %s tile: " % provider, path)
				return null
			var err := tile.load_png_from_buffer(data) if data[0] == 137 else tile.load_jpg_from_buffer(data)
			if err != OK or tile.get_size() != Vector2i(256, 256):
				printerr("Invalid %s tile: " % provider, path)
				return null
			# The National Map returns transparent PNGs offshore. Avoid black rectangles on charts.
			if tile.detect_alpha() != Image.ALPHA_NONE:
				var sea := Image.create_empty(256, 256, false, Image.FORMAT_RGBA8)
				sea.fill(Color("263940"))
				sea.blend_rect(tile, Rect2i(0, 0, 256, 256), Vector2i.ZERO)
				tile = sea
			tile.convert(Image.FORMAT_RGB8)
			result.blit_rect(tile, Rect2i(0, 0, 256, 256), (Vector2i(x, y) - bounds.position) * 256)
	return result
