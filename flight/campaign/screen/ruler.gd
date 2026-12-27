extends Control
## The scale of the map, and where its heights and streets come from.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const CREDIT := "Relief: Terrain Tiles, USGS.  Streets: © OpenStreetMap contributors"

var map: Control
var _metres := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func _process(_delta: float) -> void:
	if map.metres != _metres:
		_metres = map.metres
		queue_redraw()


func _draw() -> void:
	var step := 1.0
	for miles: float in [.2, .5, 1, 2, 5, 10]:
		step = miles
		if miles * Facts.NAUTICAL / map.metres > 70:
			break
	var wide: float = step * Facts.NAUTICAL / map.metres
	var words := "%s nm" % String.num(step).trim_suffix(".0")
	var at := Vector2(16, size.y - 18)
	var ink := Color(Look.INK, .72)
	draw_rect(Rect2(6, size.y - 32, wide + 28 + Look.wide(words, 16, Look.MONO), 26), ink)
	draw_polyline(PackedVector2Array([at - Vector2(0, 6), at, at + Vector2(wide, 0), at + Vector2(wide, -6)]), Look.SOFT, 1.5)
	Look.write(self, at + Vector2(wide + 10, 4), words, 16, Look.SOFT, Look.MONO)
	var long := Look.wide(CREDIT, 14)
	draw_rect(Rect2(size.x - long - 18, size.y - 28, long + 12, 22), ink)
	Look.write(self, Vector2(0, at.y + 5), CREDIT, 14, Look.MUTED, Look.TEXT, size.x - 12, Look.RIGHT)
