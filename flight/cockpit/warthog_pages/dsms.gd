extends "res://flight/cockpit/viper_pages/look.gd"
## DSMS: the eleven stations as they hang on the jet, the chosen weapon and the gun.
const Stores := preload("res://flight/airframe/warthog_stores.gd")
const BOX := Vector2(104, 48)
const NAMES := {Stores.EMPTY: "", Stores.SIDEWINDER: "AIM-9M", Stores.MAVERICK: "AGM-65D",
	Stores.PAVEWAY: "GBU-12", Stores.JDAM_L: "GBU-31", Stores.JDAM_S: "GBU-38"}
## Which store answers to which weapon of the game.
const CODES := {"AIM9X": Stores.SIDEWINDER, "AGM65": Stores.MAVERICK, "GBU24": Stores.PAVEWAY}


## Corner of a station's box: the left wing down the left side, the belly on top.
static func place(station: int) -> Vector2:
	if station == 5:
		return Vector2(256 - BOX.x * .5, 34)
	var row := 4 - station if station < 5 else station - 6
	return Vector2(46 if station < 5 else SIZE - 46 - BOX.x, 62 + row * 74)


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var chosen: Dictionary = {}
	for item in see.weapons:
		if item.selected:
			chosen = item
	for i in see.stations.size():
		_station(on, pen, i, see.stations[i], chosen.get("code", ""))
	var armed: bool = see.nav.armed
	if chosen:
		pen.text(Vector2(256, 150), "CCIP" if chosen.code == "GUN" else "AIR" if chosen.code.begins_with("AIM") else "CCRP", 20, .5)
		pen.flush(on, GREEN, 1, 3)
		pen.text(Vector2(256, 200), chosen.name, 25, .5)
		if chosen.code != "GUN":
			pen.text(Vector2(256, 240), "---" if not chosen.carried else ("X %d" % chosen.count if chosen.count >= 0 else "RDY"), 26, .5)
		pen.flush(on, AMBER, 1, 3.6)
	else:
		pen.text(Vector2(256, 200), "NAV", 30, .5)
		pen.flush(on, GREEN, 1, 3.6)
	if see.flares >= 0:
		pen.text(Vector2(256, 282), "FLARE %d" % see.flares, 18, .5)
		pen.text(Vector2(256, 308), "CHAFF %d" % see.chaff, 18, .5)
		pen.flush(on, AMBER if mini(see.flares, see.chaff) < 4 else CYAN, 1, 2.8)
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(256, 340), "IMPACT %02d" % ceili(seconds), 22, RED)
	else:
		tab(on, Vector2(256, 340), "ARM" if armed else "SAFE", 22, AMBER if armed else GREEN)
	var gun: Dictionary = see.weapons[0]
	var words := "%d CM" % gun.count if gun.count >= 0 else "1150 CM"
	if gun.selected:
		tab(on, Vector2(256, 404), words, 23, GREEN)
	else:
		pen.box(Rect2(256 - 90, 384, 180, 40))
		pen.text(Vector2(256, 415), words, 23, .5)
		pen.flush(on, GREEN, 1, 3.2)


static func _station(on: Control, pen: Stroke, index: int, store: int, code: String) -> void:
	var frame := Rect2(place(index), BOX)
	var chosen: bool = store != Stores.EMPTY and CODES.get(code, -1) == store
	if chosen:
		on.draw_rect(frame, GREEN)
	pen.box(frame)
	var outside := Vector2(frame.position.x - 9, frame.position.y + 33)
	if index > 5:
		outside.x = frame.end.x + 9
	if index == 5:
		pen.text(Vector2(256, 26), "6", 18, .5)
	else:
		pen.text(outside, str(index + 1), 19, 1.0 if index < 5 else 0.0)
	pen.flush(on, GREEN, 1, 2.8)
	if store == Stores.EMPTY:
		return
	pen.text(frame.position + Vector2(7, 22), NAMES[store], 15)
	pen.text(frame.position + Vector2(7, 42), "%d RDY" % (2 if index in [0, 10] else 1), 14)
	pen.flush(on, BACK if chosen else GREEN, 1, 2.4)
