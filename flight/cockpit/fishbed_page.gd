extends "res://flight/cockpit/flagon_page.gd"
## The scope of the RP-22 radar: a yellow-green trace over an orange scale, or the picture that the
## seeker of a guided weapon sends. A click turns the page.
const Trace := preload("res://flight/cockpit/fishbed_pages/search.gd")


func _body(pen: Look.Stroke) -> void:
	if page == SCAN:
		Trace.show(_ink, pen, see)
	else:
		super(pen)


# The tube warms up: noise over the scale, which has lamps of its own.
func _self_test(pen: Look.Stroke) -> void:
	Trace.scale(pen)
	pen.flush(_ink, Trace.ETCHED, 1, 2.6)
	if awake > .7:
		Trace.Older.snow(_ink, see.now, clampf((awake - .7) * 1.4, 0, 1), Trace.FIELD, 420, Trace.TRACE)
