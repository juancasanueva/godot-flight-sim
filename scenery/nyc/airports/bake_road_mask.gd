extends SceneTree
## Pass the aircraft-only chart from bake_jfk.py after "--". Grade all
## painted surfaces, but keep road traffic on the terminal approaches.

const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Mask := preload("res://scenery/airport/apron_mask.gd")
const BLOCK := 32


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Expected -- /path/to/airside.png")
		quit(1)
		return
	var airport: Dictionary = Sites.fields()[0]
	var baker := Mask.new()
	var boxes: Array = preload("res://models/nyc/jfk_bounds.json").data
	var chart := Image.new()
	var bytes := FileAccess.get_file_as_bytes(airport.pavement_texture)
	if chart.load_png_from_buffer(bytes) != OK or chart.get_size() != Vector2i(Sites.CHART.size):
		push_error("Missing or incompatible JFK pavement chart")
		quit(1)
		return
	chart.shrink_x2()
	var painted := BitMap.new()
	painted.create_from_image_alpha(chart, .01)
	if not baker.build(airport, args[0], boxes, Vector2i(Sites.CHART.size), painted):
		push_error("Missing or incompatible pavement chart: " + args[0])
		quit(1)
		return
	baker.mask.set_meta("grading", _spans(baker.mask, painted))
	var error := ResourceSaver.save(baker.mask, "res://scenery/nyc/airports/road_mask.res", ResourceSaver.FLAG_COMPRESS)
	if error != OK:
		push_error(error_string(error))
	quit(int(error != OK))


# Compress contiguous 32 m cells to strips, keeping the shoreline and gaps
# between runways instead of flattening a single rectangle over Jamaica Bay.
func _spans(reserved: BitMap, painted: BitMap) -> Array[Rect2]:
	var spans: Array[Rect2] = []
	var size := reserved.get_size()
	var stride := BLOCK / 2
	for y in range(0, size.y, stride):
		var start := -1
		for x in range(0, size.x + 1, stride):
			if x < size.x and _occupied(reserved, painted, x, y, stride):
				if start < 0:
					start = x
			elif start >= 0:
				spans.append(Rect2(start * 2, y * 2, (x - start) * 2, BLOCK))
				start = -1
	return spans


func _occupied(a: BitMap, b: BitMap, x: int, y: int, stride: int) -> bool:
	for j in range(y, y + stride):
		for i in range(x, x + stride):
			if a.get_bit(i, j) or b.get_bit(i, j):
				return true
	return false
