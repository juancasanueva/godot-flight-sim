extends RefCounted
## Bake-time only. The game loads the compressed bitmap, not the source image.

var mask := BitMap.new()
var chart: Rect2
var step: float


func build(airport: Dictionary, path: String, boxes: Array, pixels: Vector2i,
		painted: BitMap = null) -> bool:
	chart = airport.chart
	step = chart.size.x * 2.0 / pixels.x
	var image := Image.new()
	var bytes := FileAccess.get_file_as_bytes(path)
	if image.load_png_from_buffer(bytes) != OK or image.get_size() != pixels:
		push_error("Missing or incompatible pavement chart: " + path)
		return false
	# Each cell covers 2 × 2 source pixels. Even partly paved cells count.
	image.shrink_x2()
	mask.create_from_image_alpha(image, .01)
	for box in boxes:
		_reserve(Vector2(box[0], box[1]), Vector2(box[2], box[3]), box[5])
	# Playable runways are separate meshes, absent from the apron texture.
	var origin: Vector2 = airport.chart_origin
	for strip in airport.strips:
		var a: Vector2 = strip[0] - origin
		var b: Vector2 = strip[1] - origin
		_reserve(a.lerp(b, .5), Vector2(a.distance_to(b), strip[2]), (b - a).angle())
	# Include the maximum street half-width and space between samples.
	var core := mask.duplicate() as BitMap if painted else null
	mask.grow_mask(ceili(9.0 / step), Rect2i(Vector2i.ZERO, mask.get_size()))
	if painted:
		# Keep mapped service lanes alongside aprons, but never let them
		# punch through a runway, building or taxiway at a crossing.
		for y in mask.get_size().y:
			for x in mask.get_size().x:
				if painted.get_bit(x, y) and not core.get_bit(x, y):
					mask.set_bit(x, y, false)
	return true


func _reserve(center: Vector2, size: Vector2, angle: float) -> void:
	var frame := Transform2D(angle, (center - chart.position) / step)
	var half := size / (2.0 * step)
	var bounds := frame * Rect2(-half, 2.0 * half)
	var local := frame.inverse()
	for y in range(floori(bounds.position.y), ceili(bounds.end.y)):
		for x in range(floori(bounds.position.x), ceili(bounds.end.x)):
			var point := (local * (Vector2(x, y) + Vector2.ONE * .5)).abs()
			if point.x <= half.x + .71 and point.y <= half.y + .71:
				mask.set_bit(x, y, true)
