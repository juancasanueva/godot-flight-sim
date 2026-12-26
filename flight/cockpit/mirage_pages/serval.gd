extends "res://flight/cockpit/kurnass_pages/receiver.gd"
## The round scope of the Serval warning receiver: a green filter with a circle and a cross that never
## go out, and whoever looks at the jet with a radar, by the side he is on.
const FILTER := Color("0b3b32")
const LINES := Color("19b08a")
const MARKS := Color("4dff8c")
const DISC := 252.0


func _init() -> void:
	super()
	back = Color("070d0c")


func _draw_page() -> void:
	var middle := size * .5
	var pen := Look.Stroke.new()
	_ink.draw_circle(middle, DISC, FILTER, true, -1, true)
	pen.arc(middle, 116, 0, TAU, 64)
	pen.line(middle - Vector2(17, 0), middle + Vector2(17, 0))
	pen.line(middle - Vector2(0, 17), middle + Vector2(0, 17))
	pen.flush(_ink, LINES, 1, 4)
	if awake < 0:
		return
	if not shown():
		if awake > .8:
			pen.text(middle + Vector2(0, 90), "TEST", 40, .5)
			pen.flush(_ink, MARKS, 1, 4)
		return
	var threats := heard()
	for i in threats.size():
		_threat(pen, threats[i], i == 0, middle)
