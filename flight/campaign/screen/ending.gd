extends Control
## The end of the war: who has won, how it went, and what the player did in it.
const Look := preload("res://flight/campaign/screen/look.gd")
const Strength := preload("res://flight/campaign/screen/strength.gd")
const Debrief := preload("res://flight/campaign/screen/debrief.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")

signal again_asked
signal left

var war: War
var again := Look.button("New campaign", "Primary")
var menu := Look.button("Main menu")
var _charts := Strength.new(true)


func _init() -> void:
	add_child(_charts)
	add_child(again)
	add_child(menu)
	again.pressed.connect(func(): again_asked.emit())
	menu.pressed.connect(func(): left.emit())
	resized.connect(_layout)


func open(new: War) -> void:
	war = new
	# The books are written every hour: one more line for how it ended.
	war._survey()
	var last: Dictionary = war.history.pop_back()
	_charts.show_war(war)
	for chart in _charts.charts:
		chart.take(war.history + [last])
	_layout()


func _layout() -> void:
	var x := maxf(28, (size.x - 1440) * .5)
	var wide := size.x - 2 * x
	_charts.position = Vector2(x + 400, 60)
	_charts.size = Vector2(wide - 400, size.y - 120)
	again.position = Vector2(x, size.y - 108)
	again.size = Vector2(190, 48)
	menu.position = Vector2(x + 200, size.y - 108)
	menu.size = Vector2(130, 48)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.INK)
	if war == null:
		return
	var x := maxf(28, (size.x - 1440) * .5)
	var won := war.over == War.VICTORY
	draw_rect(Rect2(x, 60, 44, 3), Look.BLUE if won else Look.RED)
	Look.write(self, Vector2(x, 128), "Victory" if won else "Defeat", 66, Look.BLUE if won else Look.RED, Look.BOLD)
	Look.write(self, Vector2(x, 160), War.stamp(war.clock), 20, Look.MUTED, Look.MONO)
	var days := war.clock / 86400
	var time := "%d hours" % roundi(war.clock / 3600) if days < 2 else "%d days" % roundi(days)
	var words := ("The invasion has lost its last airfield after %s. Its army has nowhere left to go, and the Bay is free." if won
		else "NAS Alameda has fallen after %s. Nothing holds the invasion any longer, and the Bay is lost.") % time
	var y := 200 + Look.lines(self, Vector2(x, 200), words, 350, 21, Look.SOFT)
	Look.write(self, Vector2(x, y + 20), "%d of %d places are ours" % [war.held(Theatre.BLUE), Theatre.PLACES.size()], 20, Look.WHITE, Look.BOLD)
	Debrief.logbook(self, Vector2(x, y + 68), 350, war)
