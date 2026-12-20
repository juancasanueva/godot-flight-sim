extends Control

signal picked(index: int)

const GOLD := Color("ffbf56")
const INK := Color("091627")
const MAP := preload("res://flight/destinations/coast.svg")

var cities: Array
var selected := 0
var focus := Vector2.ZERO
var zoom := 1.0
var rotation_tween: Tween
var dragging := false
var travel := 0.0
var earth := ColorRect.new()
var paint := ShaderMaterial.new()

func _ready() -> void:
	paint.shader = preload("res://flight/destinations/earth.gdshader")
	paint.set_shader_parameter("coast", MAP)
	earth.material = paint
	earth.mouse_filter = MOUSE_FILTER_IGNORE
	earth.show_behind_parent = true
	add_child(earth)
	earth.set_anchors_and_offsets_preset(PRESET_FULL_RECT)

func radius() -> float:
	return minf(size.x, size.y) * .395 * zoom

func select(index: int, animate := true) -> void:
	selected = index
	var target: Vector2 = cities[index].coordinates * (PI / 180.0)
	# Leave room for the label over the ocean.
	target.x += .24
	target.y = clampf(target.y - .12, -PI/2, PI/2)
	if rotation_tween:
		rotation_tween.kill()
	if not animate:
		focus = target
		queue_redraw()
		return
	target.x = focus.x + wrapf(target.x - focus.x, -PI, PI)
	rotation_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	rotation_tween.tween_method(_turn, focus, target, .45)

func _turn(to: Vector2) -> void:
	focus = to
	queue_redraw()

# Orthographic projection, inverse of the shader's lookup. Hidden pins cannot be clicked.
func project(index: int) -> Vector2:
	var point: Vector2 = cities[index].coordinates * (PI / 180.0)
	var front := cos(point.y) * cos(point.x - focus.x)
	if front * cos(focus.y) + sin(point.y) * sin(focus.y) <= 0:
		return Vector2.INF
	var east := cos(point.y) * sin(point.x - focus.x)
	var north := sin(point.y) * cos(focus.y) - front * sin(focus.y)
	return size * .5 + radius() * Vector2(east, -north)

func _has_point(point: Vector2) -> bool:
	return point.distance_to(size * .5) <= radius() + 8

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				if rotation_tween:
					rotation_tween.kill()
				dragging = true
				travel = 0
			elif dragging and travel < 6:
				for i in cities.size():
					if project(i).distance_to(event.position) <= 22:
						picked.emit(i)
						break
			dragging = event.pressed
			mouse_default_cursor_shape = CURSOR_DRAG if dragging else CURSOR_POINTING_HAND
		elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var step := .07 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -.07
			zoom = clampf(zoom + step, .75, 1.10)
			queue_redraw()
	elif event is InputEventMouseMotion and dragging:
		travel += event.relative.length()
		var delta: Vector2 = event.relative / radius()
		_turn(Vector2(wrapf(focus.x - delta.x, -PI, PI), clampf(focus.y + delta.y, -PI/2, PI/2)))

func _draw() -> void:
	paint.set_shader_parameter("dimensions", size)
	paint.set_shader_parameter("radius", radius())
	paint.set_shader_parameter("focus", focus)
	for i in cities.size():
		var p := project(i)
		if not p.is_finite():
			continue
		draw_circle(p, 9, INK, true, -1, true)
		draw_circle(p, 6, GOLD if i == selected else Color.WHITE, true, -1, true)
		if i != selected:
			continue
		draw_circle(p, 16, GOLD, false, 2, true)
		draw_circle(p, 24, Color(GOLD, .38), false, 1, true)
		var font := ThemeDB.fallback_font
		var title: String = cities[i].name
		var label_size := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 20) + Vector2(32, 12)
		var end := p + Vector2(-60, -58)
		if end.x < label_size.x + 12 or (i == 1 and p.x + 60 + label_size.x < size.x):
			end.x = p.x + 60
		if end.y < 30:
			end.y = p.y + 58
		var label := Rect2(end - Vector2(label_size.x if end.x < p.x else 0., label_size.y*.5), label_size)
		draw_line(p.move_toward(end, 16), end, GOLD, 2, true)
		draw_rect(label, GOLD)
		draw_string(font, label.position + Vector2(16, 26), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, INK)
