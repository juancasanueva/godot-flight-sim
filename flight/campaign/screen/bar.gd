extends Control
## The top of the campaign screen: the hour, how fast it goes by, and the way out.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const SPEEDS := [0, 1, 5, 30, 120]

signal paced(speed: int)
signal ran
signal watched ## The state of the radar plane was clicked.
signal saved
signal left

var war: War
var speeds := {}
var runner := Look.button("Run to take-off")
var watch := Look.button("AWACS")
var saver := Look.button("Save")
var menu := Look.button("Main menu")
var running := false
var _row := HBoxContainer.new()
var _end := HBoxContainer.new()


func _init() -> void:
	_row.add_theme_constant_override("separation", 3)
	add_child(_row)
	var group := ButtonGroup.new()
	for speed: int in SPEEDS:
		var button := Look.button("%dx" % speed if speed else "Pause", "Speed", true)
		button.button_group = group
		button.pressed.connect(func(): paced.emit(speed))
		speeds[speed] = button
		_row.add_child(button)
	var gap := Control.new()
	gap.custom_minimum_size.x = 14
	_row.add_child(gap)
	_row.add_child(runner)
	runner.pressed.connect(func(): ran.emit())
	_end.add_theme_constant_override("separation", 14)
	add_child(_end)
	for button: Button in [watch, saver, menu]:
		_end.add_child(button)
	watch.pressed.connect(func(): watched.emit())
	saver.pressed.connect(func(): saved.emit())
	menu.pressed.connect(func(): left.emit())
	resized.connect(_layout)


func _layout() -> void:
	_row.position = Vector2(232, 10)
	_row.size = Vector2(0, size.y - 20)
	_end.size = Vector2(_end.get_combined_minimum_size().x, size.y - 20)
	_end.position = Vector2(size.x - _end.size.x - 16, 10)
	queue_redraw()


func show_speed(speed: int) -> void:
	for one in speeds:
		speeds[one].set_pressed_no_signal(one == speed and not running)
	runner.text = "Stop here" if running else "Run to take-off"


func refresh() -> void:
	watch.text = Facts.awacs(war)
	var flight := war.mine()
	runner.tooltip_text = "Runs the clock until %s takes off" % flight.title if flight else "Take a seat in a flight first"
	_layout()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	draw_line(Vector2(0, size.y - .5), Vector2(size.x, size.y - .5), Look.LINE)
	if war == null:
		return
	Look.write(self, Vector2(18, 37), War.stamp(war.clock), 27, Look.WHITE, Look.MONO)
	var left := _row.position.x + _row.get_combined_minimum_size().x + 26
	var room := _end.position.x - left - 26
	var flight := war.mine()
	if flight and room > 230:
		var words := "%s, seat %d, takes off %s" % [flight.title, flight.seat + 1, War.hour(flight.leave)]
		draw_rect(Rect2(left, 18, 3, 20), Look.AMBER)
		Look.write(self, Vector2(left + 12, 35), words, 19, Look.AMBER, Look.TEXT, room - 220)
	if room < 210:
		return
	# Who holds how much.
	var ours := war.held(Theatre.BLUE)
	var all := Theatre.PLACES.size()
	var wide := 120.0
	var x := left + room - wide - 34
	Look.write(self, Vector2(x - 40, 35), str(ours), 17, Look.BLUE, Look.MONO, 30, Look.RIGHT)
	draw_rect(Rect2(x, 24, wide * ours / all - 1, 8), Look.BLUE)
	draw_rect(Rect2(x + wide * ours / all + 1, 24, wide * (all - ours) / all - 1, 8), Look.RED)
	Look.write(self, Vector2(x + wide + 10, 35), str(all - ours), 17, Look.RED, Look.MONO)
