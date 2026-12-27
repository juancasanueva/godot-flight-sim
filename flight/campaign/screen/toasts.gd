extends Control
## Fresh news over the map, for a few seconds each. A click shows where.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const War := preload("res://flight/campaign/war.gd")
const GAP := 4.0
const MOST := 3
const STAYS := 9.0

signal pointed(at: Vector2)

var war: War
var _shown: Array[Dictionary] = [] # time, text, good, at, left (seconds)
var _heard := -1.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func show_war(new: War) -> void:
	war = new
	_shown.clear()
	var news := Facts.news(war)
	_heard = news[-1].time if news else -1.0
	for row in news.slice(-1):
		_push(row)
	queue_redraw()


func refresh() -> void:
	if war.diary.is_empty() or war.diary[-1].time <= _heard:
		return
	var news := Facts.news(war, _heard)
	_heard = war.diary[-1].time
	for row in news.slice(-MOST):
		_push(row)


## A word of the screen itself.
func say(words: String) -> void:
	_push({"time": war.clock if war else 0.0, "text": words, "good": 0, "at": Vector2.INF})


func _push(row: Dictionary) -> void:
	row.left = STAYS
	_shown.append(row)
	while _shown.size() > MOST:
		_shown.pop_front()
	_settle()


func widen(to: float) -> void:
	size.x = to
	_settle()


func _settle() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE if _shown.is_empty() else MOUSE_FILTER_STOP
	var y := 0.0
	for row in _shown:
		row.box = Rect2(0, y, size.x, 11 + Look.tall(row.text, size.x - 76, 19))
		y = row.box.end.y + GAP
	size.y = y
	queue_redraw()


func _process(delta: float) -> void:
	if _shown.is_empty():
		return
	var fading := false
	for row in _shown:
		row.left -= delta
		fading = fading or row.left < 1
	if _shown[0].left <= 0:
		_shown = _shown.filter(func(row): return row.left > 0)
		_settle()
	elif fading:
		queue_redraw()


func _draw() -> void:
	for i in _shown.size():
		var row := _shown[i]
		var a := clampf(row.left, 0, 1)
		var color: Color = [Look.RED, Look.SOFT, Look.BLUE][row.good + 1]
		var box: Rect2 = row.box
		draw_rect(box, Color(Look.INK, .88 * a))
		draw_rect(box.grow(-.5), Color(Look.EDGE, a), false, 1)
		draw_rect(Rect2(box.position, Vector2(3, box.size.y)), Color(color, a))
		Look.write(self, box.position + Vector2(14, 23), War.hour(row.time), 17, Color(color, a), Look.MONO)
		Look.lines(self, box.position + Vector2(64, 23), row.text, size.x - 76, 19, Color(color.lerp(Look.WHITE, .45), a))


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var i := _shown.find_custom(func(row): return row.box.has_point(event.position))
		if i >= 0:
			if _shown[i].at != Vector2.INF:
				pointed.emit(_shown[i].at)
			_shown.remove_at(i)
			_settle()
		accept_event()
