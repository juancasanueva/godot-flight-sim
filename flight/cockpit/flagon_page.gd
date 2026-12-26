extends "res://flight/cockpit/fulcrum_page.gd"
## The Su-15TM's radar scope: one green tube with the targets ahead by bearing and range, or the
## picture that the seeker of a guided weapon sends. A click turns the page.
const Search := preload("res://flight/cockpit/flagon_pages/search.gd")
enum { SCAN, SEEKER }


func _init() -> void:
	titles = ["ОБЗОР", "ТП"]
	map_page = NONE
	pod_page = SEEKER
	engine_page = SCAN # The engines have dials of their own.
	area = Vector2(512, 512)
	super()


func _body(pen: Look.Stroke) -> void:
	match page:
		SCAN: Search.show(_ink, pen, see)
		SEEKER: Optic.show(_ink, pen, see, pod, area * .5, area.y * .92)


func _tabs(_pen: Look.Stroke) -> void:
	pass


# The scope only knows the echoes of its own radar; the receiver beside it warns.
func _alert(_pen: Look.Stroke) -> void:
	pass


# The tube warms up: noise, and then the scale.
func _self_test(pen: Look.Stroke) -> void:
	if awake < .7:
		return
	var light := clampf((awake - .7) * 1.4, 0, 1)
	Search.snow(_ink, see.now, light, Rect2(40, 40, 432, 432), 420)
	Search.scale(pen)
	pen.flush(_ink, Color(Look.GREEN, light), 1, 3)
