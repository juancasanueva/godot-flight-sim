extends PanelContainer
## A small box over the map with a few lines and what can be done about them: a place or a
## unit that was clicked, or the question whether to take off.
const Look := preload("res://flight/campaign/screen/look.gd")

var go := Look.button("", "Primary")
var other := Look.button("Close")
var _lines := VBoxContainer.new()


func _init() -> void:
	add_theme_stylebox_override("panel", Look.box(Color(Look.INK, .96), Look.EDGE, 16, 1))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	add_child(column)
	_lines.add_theme_constant_override("separation", 0)
	column.add_child(_lines)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	column.add_child(row)
	var foot := Control.new()
	foot.custom_minimum_size.y = 1
	column.add_child(foot)
	for button: Button in [go, other]:
		button.custom_minimum_size.y = 36
		row.add_child(button)
	hide()


## Lines as text and colour; the first is the title. Without words no button to go.
func ask(lines: Array, yes: String, no := "Close") -> void:
	for old in _lines.get_children():
		_lines.remove_child(old)
		old.queue_free()
	for i in lines.size():
		var label := Label.new()
		label.text = lines[i][0]
		label.add_theme_color_override("font_color", lines[i][1])
		label.add_theme_font_size_override("font_size", 23 if i == 0 else 18)
		if i == 0:
			label.add_theme_font_override("font", Look.BOLD)
		_lines.add_child(label)
	go.text = yes
	go.visible = yes != ""
	other.text = no
	show()
	reset_size()


func put(at: Vector2, room: Rect2) -> void:
	reset_size()
	position = (at + Vector2(20, -size.y * .5)).clamp(room.position, (room.end - size).max(room.position))
	if at.x + 20 + size.x > room.end.x:
		position.x = maxf(room.position.x, at.x - 20 - size.x)
