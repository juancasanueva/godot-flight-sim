extends RefCounted
## The mapped banks as a signed distance field, positive over the water.
## Shared by the ground shader, the flight model and the river traffic, in
## the Paris frame or another city's.

const Paris := preload("res://scenery/paris/geo.gd")
const FINE := 256
const REACH := 40.0

var _geo: GDScript
var _pitch: float
var _fields: Dictionary


func _init(fields: Dictionary, geo: GDScript = Paris) -> void:
	_geo = geo
	_pitch = geo.WIDTH / 4.0 / FINE
	_fields = fields


func _texel(x: int, y: int) -> float:
	var field: PackedByteArray = _fields.get(Vector2i(x >> 8, y >> 8), PackedByteArray())
	if field.is_empty():
		return -REACH
	return (field[(y & 255) * FINE + (x & 255)] - 128) * (REACH / 127.0)


## Metres from the bank: positive afloat, negative ashore, limited to 40 m.
func depth(p: Vector2) -> float:
	var first: Vector2 = _geo.BOUNDS.position
	var grid := (p - first) / _pitch - Vector2.ONE * 0.5
	var cell := grid.floor()
	var x := int(cell.x)
	var y := int(cell.y)
	if x < 0 or y < 0:
		return -REACH
	var f := grid - cell
	return lerpf(lerpf(_texel(x, y), _texel(x + 1, y), f.x),
			lerpf(_texel(x, y + 1), _texel(x + 1, y + 1), f.x), f.y)


func afloat(p: Vector2) -> bool:
	return depth(p) > 0.0


func texture() -> Texture2D:
	var size: Vector2i = _geo.TILES.size * 4 * FINE
	var image := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	image.fill(Color8(1, 1, 1))
	for key: Vector2i in _fields:
		var tile := Image.create_from_data(FINE, FINE, false, Image.FORMAT_L8, _fields[key])
		image.blit_rect(tile, Rect2i(0, 0, FINE, FINE), key * FINE)
	return ImageTexture.create_from_image(image)
