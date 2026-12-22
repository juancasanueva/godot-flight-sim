extends "res://flight/cockpit/viper_page.gd"
## One A-10C multifunction colour display. Five pages, one for each button under the glass.
const Dsms := preload("res://flight/cockpit/warthog_pages/dsms.gd")
const Status := preload("res://flight/cockpit/warthog_pages/status.gd")
const NAMES := ["TAD", "DSMS", "TGP", "STAT", "PFD"]
const GAP := 85.3 # Pixels between the buttons.
enum { TAD, DSMS, POD, STAT, HORIZON }


func _init() -> void:
	titles = NAMES
	map_page = TAD
	pod_page = POD
	engine_page = STAT


func _body(pen: Look.Stroke) -> void:
	match page:
		TAD:
			Map.draw(_ink, pen, see, see.nav.radar)
			if not see.nav.radar:
				pen.text(Vector2(28, 78), "SADL OFF", 22)
				pen.flush(_ink, Look.AMBER, 1, 3)
		DSMS: Dsms.draw(_ink, pen, see)
		POD: Camera.draw(_ink, pen, see, pod)
		STAT: Status.draw(_ink, pen, see)
		HORIZON: Flight.draw(_ink, pen, see)


# Every page has its own button; the lit one is the page in view.
func _tabs(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(0, 466, Look.SIZE, 46), Look.BACK)
	for i in titles.size():
		var at := Vector2(256 + (i - 2) * GAP, 490)
		if i == page:
			Look.tab(_ink, at, titles[i], 20, Look.GREEN)
		else:
			pen.text(at + Vector2(0, 10), titles[i], 19, .5)
	pen.flush(_ink, Look.GREEN, 1, 2.8)


func _equipment() -> Array:
	return ["A-10C  WARTHOG", "CICU", "IFFCC", "EGI", "DSMS", "DATA LINK", "ENGINES"]
