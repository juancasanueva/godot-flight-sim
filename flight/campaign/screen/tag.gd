extends Control
## A few words beside the pointer about what lies under it.
const Look := preload("res://flight/campaign/screen/look.gd")
var _lines := []
var _wide := 0.0


## Lines as text and colour, the first one larger.
func show_lines(lines: Array, at: Vector2) -> void:
	if lines != _lines:
		_lines = lines
		_wide = 0.0
		for i in lines.size():
			_wide = maxf(_wide, Look.wide(lines[i][0], 20 if i == 0 else 18, Look.BOLD if i == 0 else Look.TEXT))
		size = Vector2(_wide + 24, 14 + 23 * lines.size())
		queue_redraw()
	visible = not lines.is_empty()
	var room: Vector2 = get_parent().size
	position = at + Vector2(18, 16)
	if position.x + size.x > room.x - 6:
		position.x = maxf(6, at.x - size.x - 12)
	if position.y + size.y > room.y - 6:
		position.y = maxf(6, at.y - size.y - 10)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Look.INK, .94))
	draw_rect(Rect2(Vector2(.5, .5), size - Vector2.ONE), Look.EDGE, false, 1)
	for i in _lines.size():
		Look.write(self, Vector2(12, 25 + 23 * i), _lines[i][0], 20 if i == 0 else 18, _lines[i][1], Look.BOLD if i == 0 else Look.TEXT)
