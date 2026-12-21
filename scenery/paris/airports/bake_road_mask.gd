extends SceneTree
## Reserve actual aircraft surfaces and buildings for CDG's road filter.
## Run after bake_cdg.py; the game only reads the compressed bit mask.

const Geo := preload("res://scenery/paris/geo.gd")
const Sites := preload("res://scenery/paris/airports/sites.gd")
const MASK := "res://scenery/paris/airports/road_mask.res"
const CHART := preload("res://scenery/paris/airports/airside.gd").CHART
const STEP := CHART.size.x / 4096.0

var mask := BitMap.new()


func _initialize() -> void:
	var image := Image.new()
	var bytes := FileAccess.get_file_as_bytes("res://scenery/paris/airports/cdg.png")
	if image.load_png_from_buffer(bytes) != OK or image.get_size() != Vector2i(8192, 4096):
		push_error("Missing or incompatible CDG pavement chart")
		quit(1)
		return
	# Each cell covers 2 × 2 source pixels. Even partly paved cells count.
	image.shrink_x2()
	mask.create_from_image_alpha(image, .01)
	for box in preload("res://models/paris/cdg_bounds.json").data:
		_reserve(Vector2(box[0], box[1]), Vector2(box[2], box[3]), box[5])
	# Playable runways are separate meshes, absent from the apron texture.
	var origin := Geo.project(2.56762, 49.0041)
	for strip in Sites.fields()[0].strips:
		var a: Vector2 = strip[0] - origin
		var b: Vector2 = strip[1] - origin
		_reserve(a.lerp(b, .5), Vector2(a.distance_to(b), strip[2]), (b - a).angle())
	# Include the maximum street half-width and space between samples.
	mask.grow_mask(4, Rect2i(Vector2i.ZERO, mask.get_size()))
	var error := ResourceSaver.save(mask, MASK, ResourceSaver.FLAG_COMPRESS)
	if error != OK:
		push_error(error_string(error))
	quit(int(error != OK))


func _reserve(center: Vector2, size: Vector2, angle: float) -> void:
	var frame := Transform2D(angle, (center - CHART.position) / STEP)
	var half := size / (2.0 * STEP)
	var bounds := frame * Rect2(-half, 2.0 * half)
	var local := frame.inverse()
	for y in range(floori(bounds.position.y), ceili(bounds.end.y)):
		for x in range(floori(bounds.position.x), ceili(bounds.end.x)):
			var point := (local * (Vector2(x, y) + Vector2.ONE * .5)).abs()
			if point.x <= half.x + .71 and point.y <= half.y + .71:
				mask.set_bit(x, y, true)
