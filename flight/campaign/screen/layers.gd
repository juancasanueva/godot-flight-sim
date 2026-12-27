extends PanelContainer
## What the map shows, to be switched on and off.
const Look := preload("res://flight/campaign/screen/look.gd")
const Map := preload("res://flight/campaign/screen/map.gd")

signal toggled(layer: String, on: bool)


func _init() -> void:
	add_theme_stylebox_override("panel", Look.box(Color(Look.INK, .95), Look.EDGE, 8, 1))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 0)
	add_child(column)
	for id: String in Map.LAYERS:
		var button := Look.button(Map.LAYERS[id], "", true)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size = Vector2(190, 33)
		button.button_pressed = true
		var plain := Look.box(Color.TRANSPARENT, Color.TRANSPARENT, 34)
		for state in ["normal", "pressed"]:
			button.add_theme_stylebox_override(state, plain)
		for state in ["hover", "hover_pressed"]:
			button.add_theme_stylebox_override(state, Look.box(Look.HOVER, Look.HOVER, 34))
		button.add_theme_color_override("font_color", Look.FAINT)
		button.draw.connect(func():
			var box := Rect2(10, 10, 13, 13)
			button.draw_rect(box, Look.AMBER if button.button_pressed else Look.FAINT, button.button_pressed, -1.0 if button.button_pressed else 1.5))
		button.toggled.connect(func(on): toggled.emit(id, on))
		column.add_child(button)
	hide()
