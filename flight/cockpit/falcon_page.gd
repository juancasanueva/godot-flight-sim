extends "res://flight/cockpit/viper_page.gd"
## One of the F-16's two displays: the pages of viper_page.gd with a radar scope and a
## situation display drawn as on the colour displays of a Block 50.
const Scope := preload("res://flight/cockpit/falcon_pages/scope.gd")
const Situation := preload("res://flight/cockpit/falcon_pages/situation.gd")


func _lay(chart: Control) -> void:
	Situation.place(chart, see, Situation.OWN_, Situation.FAR)


func _body(pen: Look.Stroke) -> void:
	match page:
		FCR: Scope.draw(_ink, pen, see)
		HSD: Situation.draw(_ink, pen, see)
		_: super(pen)


func _tabs(pen: Look.Stroke) -> void:
	if page not in [FCR, HSD]:
		_ink.draw_rect(Rect2(0, 466, Look.SIZE, 46), Look.BACK)
	for i in range(-2, 3):
		var title: String = titles[posmod(page + i, titles.size())]
		Scope.key(_ink, pen, Vector2(256 + i * Look.KEYS, 488), title, i == 0)
