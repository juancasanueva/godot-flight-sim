extends ScrollContainer
## A long list that draws itself. Only the rows in view are drawn, and only when one of
## them has changed; whoever extends it says how tall a row is and how it looks.
const Look := preload("res://flight/campaign/screen/look.gd")

signal pressed(row: int, at: Vector2) ## Where within the row.
signal opened(row: int) ## Twice in a row.

var rows: Array = []
var sheet := Control.new()
var over := -1
var spot := Vector2.INF # The pointer, within the row under it.
var _tops := PackedFloat32Array()


func _init() -> void:
	horizontal_scroll_mode = SCROLL_MODE_DISABLED
	size_flags_vertical = SIZE_EXPAND_FILL
	size_flags_horizontal = SIZE_EXPAND_FILL
	sheet.size_flags_horizontal = SIZE_EXPAND_FILL
	sheet.mouse_filter = MOUSE_FILTER_PASS
	add_child(sheet)
	sheet.draw.connect(_draw_rows)
	sheet.gui_input.connect(_on_input)
	sheet.mouse_exited.connect(func(): _hover(-1, Vector2.INF))
	get_v_scroll_bar().value_changed.connect(func(_v): sheet.queue_redraw())
	resized.connect(sheet.queue_redraw)


## How tall a row is.
func _tall(_row: Variant) -> float:
	return 30.0


## Draws a row on the sheet; at is its upper left corner.
func _paint(_i: int, _box: Rect2) -> void:
	pass


## Whether the pointer shows a hand there.
func _live(_i: int, _at: Vector2) -> bool:
	return true


func fill(new: Array) -> void:
	rows = new
	_tops.resize(rows.size() + 1)
	var y := 0.0
	for i in rows.size():
		_tops[i] = y
		y += _tall(rows[i])
	if rows.size() + 1 > 0:
		_tops[rows.size()] = y
	sheet.custom_minimum_size.y = y
	over = mini(over, rows.size() - 1)
	sheet.queue_redraw()


## Of a row, on the sheet.
func box(i: int) -> Rect2:
	return Rect2(0, _tops[i], sheet.size.x, _tops[i + 1] - _tops[i])


func reveal(i: int) -> void:
	if i < 0 or i >= rows.size():
		return
	# The sheet takes its new height at the end of the frame.
	for wait in 3:
		if is_inside_tree() and get_v_scroll_bar().max_value < sheet.custom_minimum_size.y:
			await get_tree().process_frame
	if i >= rows.size():
		return
	var here := box(i)
	var lead := minf(74, size.y * .3)
	if here.position.y < scroll_vertical - size.y * .5 or here.end.y > scroll_vertical + size.y * 1.5:
		scroll_vertical = int(here.position.y - lead) # From far away: near the top.
	elif here.position.y < scroll_vertical + lead * .5:
		scroll_vertical = int(here.position.y - lead)
	elif here.end.y > scroll_vertical + size.y - lead:
		scroll_vertical = int(here.end.y - size.y + lead)


func _at(y: float) -> int:
	return clampi(_tops.bsearch(y, false) - 1, -1, rows.size() - 1)


func _draw_rows() -> void:
	if rows.is_empty():
		return
	var i := maxi(0, _at(scroll_vertical))
	while i < rows.size() and _tops[i] < scroll_vertical + size.y:
		_paint(i, box(i))
		i += 1


func _hover(i: int, at: Vector2) -> void:
	var changed := i != over
	over = i
	spot = at
	if changed or i >= 0 and _fussy():
		sheet.queue_redraw()


## Rows with parts of their own are drawn anew while the pointer wanders over them.
func _fussy() -> bool:
	return false


func _on_input(event: InputEvent) -> void:
	if event is InputEventMouse:
		var i: int = _at(event.position.y) if event.position.y < _tops[-1] else -1
		var at: Vector2 = event.position - box(i).position if i >= 0 else Vector2.INF
		_hover(i, at)
		sheet.mouse_default_cursor_shape = CURSOR_POINTING_HAND if i >= 0 and _live(i, at) else CURSOR_ARROW
		if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed and i >= 0:
			sheet.accept_event()
			if event.double_click:
				opened.emit(i)
			else:
				pressed.emit(i, at)
