extends RefCounted
## One streamed DEM's z12 photo and optional 4x4 grid of z14 insets.

const PIXELS := 256
const SIDE := 4

var material := ShaderMaterial.new()
# A detail layer can outlive its vector tile. Keep a small CPU copy for
# vegetation so returning to that cell never needs a GPU readback.
var previews: Dictionary[Vector2i, Image] = {}
var _detail: Texture2DArray
var _mask := 0
var _has_base := false


func _init(width: float) -> void:
	material.shader = preload("res://scenery/world/land.gdshader")
	material.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	material.set_shader_parameter("tile_width", width)


static func decode(data: PackedByteArray) -> Image:
	if not _tile_header(data):
		return null
	var image := Image.new()
	if image.load_jpg_from_buffer(data) != OK or image.get_size() != Vector2i(PIXELS, PIXELS):
		return null
	image.convert(Image.FORMAT_RGB8)
	image.generate_mipmaps()
	# All-black and all-white service placeholders have no usable imagery.
	# Check the 1x1 mip rather than scanning every pixel in GDScript.
	var rgb := image.get_data()
	if rgb[-3] == rgb[-2] and rgb[-2] == rgb[-1] and rgb[-1] in [0, 255]:
		return null
	return image


static func _tile_header(data: PackedByteArray) -> bool:
	# Walk length-prefixed JPEG segments, skipping metadata (which may
	# itself contain a thumbnail). Bound the surface before decompression.
	if data.size() < 4 or data[0] != 0xff or data[1] != 0xd8 or data[-2] != 0xff or data[-1] != 0xd9:
		return false
	var frame := false
	var i := 2
	while i + 4 <= data.size() and data[i] == 0xff:
		var marker := data[i + 1]
		i += 2
		var length := data[i] * 256 + data[i + 1]
		if length < 2 or i + length > data.size():
			return false
		if marker == 0xda: # First scan.
			return frame and i + length < data.size() - 2
		elif marker in [0xc0, 0xc2]: # Baseline or progressive frame.
			if frame or length < 8 or data[i + 2] != 8:
				return false
			var height := data[i + 3] * 256 + data[i + 4]
			var width := data[i + 5] * 256 + data[i + 6]
			if height != PIXELS or width != PIXELS:
				return false
			frame = true
		elif marker not in [0xc4, 0xdb, 0xdd, 0xfe] and not (marker >= 0xe0 and marker <= 0xef):
			return false
		i += length
	return false


func has_photo(cell: Vector2i) -> bool:
	if cell == Vector2i(-1, -1):
		return _has_base
	return (_mask & (1 << (cell.y * SIDE + cell.x))) != 0


func apply(image: Image, cell: Vector2i) -> void:
	if not image:
		return
	if cell == Vector2i(-1, -1):
		material.set_shader_parameter("base_photo", ImageTexture.create_from_image(image))
		_has_base = true
		material.set_shader_parameter("has_base", true)
		return
	if not Rect2i(0, 0, SIDE, SIDE).has_point(cell):
		return

	var layer := cell.y * SIDE + cell.x
	if not _detail:
		# Godot requires every layer at creation. Reuse the first image as
		# padding; the shader only samples cells marked in the resident mask.
		var layers: Array[Image] = []
		layers.resize(SIDE * SIDE)
		layers.fill(image)
		var detail := Texture2DArray.new()
		if detail.create_from_images(layers) != OK:
			return
		_detail = detail
		material.set_shader_parameter("detail", _detail)
	else:
		_detail.update_layer(image, layer)
	_mask |= 1 << layer
	material.set_shader_parameter("detail_mask", _mask)


func clear_detail() -> void:
	if not _detail:
		return
	_mask = 0
	previews.clear()
	_detail = null
	material.set_shader_parameter("detail_mask", 0)
	material.set_shader_parameter("detail", null)
