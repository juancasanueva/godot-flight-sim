extends SceneTree
## Pass the aircraft-only chart from bake_fact.py after "--". Grade all
## painted surfaces, but keep road traffic on the terminal approaches.

const Sites := preload("res://scenery/cape/airports/sites.gd")
const Mask := preload("res://scenery/airport/apron_mask.gd")
const Bake := preload("res://scenery/airport/bake_airside.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Expected -- /path/to/airside.png")
		quit(1)
		return
	var airport: Dictionary = Sites.fields()[0]
	var baker := Mask.new()
	var boxes: Array = preload("res://scenery/cape/airports/fact_bounds.json").data
	var chart := Image.new()
	var bytes := FileAccess.get_file_as_bytes(airport.pavement_texture)
	if chart.load_png_from_buffer(bytes) != OK or chart.get_size() != Vector2i(Sites.CHART.size):
		push_error("Missing or incompatible FACT pavement chart")
		quit(1)
		return
	chart.shrink_x2()
	var painted := BitMap.new()
	painted.create_from_image_alpha(chart, .01)
	if not baker.build(airport, args[0], boxes, Vector2i(Sites.CHART.size), painted):
		push_error("Missing or incompatible pavement chart: " + args[0])
		quit(1)
		return
	baker.mask.set_meta("grading", Bake.grading(baker.mask, painted))
	var error := ResourceSaver.save(baker.mask, "res://scenery/cape/airports/road_mask.res", ResourceSaver.FLAG_COMPRESS)
	if error != OK:
		push_error(error_string(error))
	quit(int(error != OK))
