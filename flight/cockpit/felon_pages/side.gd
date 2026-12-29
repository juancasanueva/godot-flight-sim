extends "res://flight/cockpit/flanker_pages/side.gd"
## The small display on the right console: how the chosen store will leave (PRG), navigation data, the
## list of targets, who is looking at the jet, and the radios.
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
enum { PROGRAM, ROUTE, LIST, WARNING_, RADIO_ }
const STATIONS := [["R-1", "127.500", "TOWER"], ["R-2", "243.000", "GUARD"], ["KSS", "CH 04", "FLIGHT"], ["RSBN", "CH 21", "HOME"], ["ILS", "109.30", "LANDING"]]


func _init() -> void:
	super()
	titles = ["PRG", "NAV", "TCT", "ECM", "COM"]
	engine_page = PROGRAM
	area = Vector2(412, 552)
	alarm_tab = Vector2(206, 528)
	first = Vector2(45.4, 45.4)
	step = Vector2(80.35, 92.2)
	back = Color("141a36")


func _ready() -> void:
	super()
	Signs.border(self)


func _body(pen: Look.Stroke) -> void:
	say(pen, Vector2(206, 58), ["STORES", "NAVIGATION", "TARGETS", "WARNING", "RADIO"][page], 17, Look.WHITE, .5)
	match page:
		PROGRAM: _program(pen)
		ROUTE: _navigation(pen)
		LIST: super._targets(pen)
		WARNING_: _warning(pen)
		RADIO_: _radio(pen)


func _program(pen: Look.Stroke) -> void:
	# The wings from ahead with their loads.
	pen.line(Vector2(40, 84), Vector2(372, 84))
	pen.arc(Vector2(206, 84), 11, 0, TAU, 20)
	for i in 8:
		var x := 206 + (i - 3.5) * 40
		pen.line(Vector2(x, 84), Vector2(x, 94))
	pen.flush(_ink, Signs.LIME, 1, 2.8)
	var item := {}
	for other in see.weapons:
		if other.selected or (item.is_empty() and other.code == "GUN"): # Without a choice the trigger has the gun.
			item = other
	var code: String = item.get("code", "GUN")
	say(pen, Vector2(206, 132), program(see), 20, Look.WHITE, .5, 3)
	var cells := [["MODE", "SNGL" if code != "GUN" else "BURST"], ["QTY", Signs.left(item) if item else "0"], ["WPN", Signs.STORES.get(code, code)], ["INTERV", "0.5 S"],
		["FUZE", {"GUN": "HE", "AIM9X": "IR", "AIM120": "RADAR", "AGM65": "DELAY"}.get(code, "DELAY")], ["R MAX", "%s KM" % Look.range_text(see.reach) if see.reach > 0 else "0.8 KM"]]
	for i in 6:
		var box := Rect2(24 + i % 2 * 182, 152 + i / 2 * 82, 182, 82)
		pen.box(box)
		pen.flush(_ink, Signs.LIME, 1, 2.4)
		say(pen, box.position + Vector2(12, 28), cells[i][0], 17, Signs.LIME)
		say(pen, box.position + Vector2(170, 66), cells[i][1], 23, Look.WHITE, 1, 3.3)
	var words := "LAUNCH" if see.shoot else ("ARMED" if see.nav.armed else "SAFE")
	Look.tab(_ink, Vector2(206, 434), words, 28, Look.RED if see.shoot else (Look.AMBER if see.nav.armed else Look.GREEN))
	var seconds := see.impact()
	field(pen, Vector2(24, 496), "TOF", "%02d S" % ceili(seconds) if seconds >= 0 else "-- S", 170, 19, Look.WHITE)
	field(pen, Vector2(218, 496), "TGT", Look.range_text(see.target.distance) if see.target else "NONE", 170, 19, Look.WHITE)


static func program(from: Picture) -> String:
	return "A/S PROG1" if from.strikes else "A/A PROG1"


func _radio(pen: Look.Stroke) -> void:
	for i in STATIONS.size():
		var y := 78.0 + i * 88
		Signs.framed(_ink, pen, Rect2(16, y, 380, 76), "", 10, Signs.LIME)
		say(pen, Vector2(28, y + 30), STATIONS[i][0], 19, Signs.LIME)
		say(pen, Vector2(384, y + 30), STATIONS[i][2], 15, Signs.LIME, 1)
		say(pen, Vector2(384, y + 64), STATIONS[i][1], 25, Signs.YELLOW if i == 0 else Look.WHITE, 1, 3.6)
