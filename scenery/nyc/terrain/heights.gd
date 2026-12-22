extends RefCounted
## A private, immutable-after-grading copy shared by the CPU and vertex shader.
## RG encodes metres in the same format as Bay, B is grading, A is road glow.

const Geo := preload("res://scenery/nyc/geo.gd")
const Airfields := preload("res://scenery/airport/airfield_ground.gd")
var image: Image
var step: float
var size: Vector2i
var first: Vector2


func _init(data: PackedByteArray, fields: Array, geo: GDScript = Geo) -> void:
	step = geo.WIDTH / 256.0
	size = geo.TILES.size * 256
	first = geo.BOUNDS.position + Vector2.ONE * (step * 0.5)
	image = Image.create_from_data(size.x, size.y, false, Image.FORMAT_RGBA8, data)
	grade(Airfields.new(fields).zones)


func grade(zones: Array[Airfields.Zone]) -> void:
	for zone in zones:
		var box := zone.bounds.grow(Airfields.BLEND + 2.0 * step)
		var start := Vector2i(((box.position - first) / step).floor()).max(Vector2i.ZERO)
		var end := Vector2i(((box.end - first) / step).ceil()).min(size)
		for y in range(start.y, end.y):
			for x in range(start.x, end.x):
				var weight := Airfields.influence(zone, first + Vector2(x, y) * step, step)
				if weight > 0.0:
					var c := image.get_pixel(x, y)
					var code := roundi(lerpf(c.r8 * 256 + c.g8, (Airfields.GRADE + 16) * 16, weight))
					image.set_pixel(x, y, Color8(code >> 8, code & 255, maxi(c.b8, roundi(255 * weight)), c.a8))


## Share of an airfield's level ground at a point, zero to one.
func graded(p: Vector2) -> float:
	var at := Vector2i(((p - first) / step).round()).clamp(Vector2i.ZERO, size - Vector2i.ONE)
	return image.get_pixelv(at).b


func sample(x: float, z: float) -> float:
	var p := ((Vector2(x, z) - first) / step).clamp(Vector2.ZERO, Vector2(size - Vector2i.ONE))
	var i := int(p.x)
	var j := int(p.y)
	var east := mini(i + 1, size.x - 1)
	var south := mini(j + 1, size.y - 1)
	var a := image.get_pixel(i, j).lerp(image.get_pixel(east, j), p.x - i)
	var b := image.get_pixel(i, south).lerp(image.get_pixel(east, south), p.x - i)
	var h := a.lerp(b, p.y - j)
	return maxf(0.0, (h.r * 256.0 + h.g) * (255.0 / 16.0) - 16.0)
