extends "res://flight/cockpit/widow_pages/signs.gd"
## ARMT: the two weapon bays from below, one behind the other, and what is left to shoot.
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const DRUM := 480 # Rounds of the gun.
const NAMES := {"GUN": "GUN", "AIM9X": "AIM-9X", "AIM120": "AIM-120C", "AGM65": "AGM-65"}
const FRONT := Rect2(116, 124, 116, 92) # Bay of the short missiles,
const MAIN := Rect2(92, 232, 164, 178) # and that of all others.
## Middle of the places in the right half of the bays.
const PLACES := {"AIM9X": [Vector2(14, 170), Vector2(42, 170)], "AIM120": [Vector2(14, 276), Vector2(42, 276)], "AGM65": [Vector2(22, 366), Vector2(60, 366)]}
const LONG := {"AIM9X": 34.0, "AIM120": 38.0, "AGM65": 30.0, "GBU24": 40.0, "AGM88": 40.0} # Half the length of each.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var chosen := {}
	for item in see.weapons:
		if item.selected:
			chosen = item
	var words := "WEAPONS SAFE"
	var color := WHITE
	if see.impact() >= 0:
		words = "IMPACT %02d" % ceili(see.impact())
		color = RED
	elif see.nav.armed and chosen:
		words = "%s  %s" % [NAMES.get(chosen.code, chosen.name), "EMPTY" if chosen.count == 0 or not chosen.carried else ("SHOOT" if see.shoot else "READY")]
		color = AMBER if words.ends_with("EMPTY") else GREEN
	plaque(on, Vector2(256, 90), words, 22, color, true)
	var middle := FRONT.get_center().x
	for bay: Rect2 in [FRONT, MAIN]:
		pen.box(bay)
		# Its doors stand open at both sides.
		for side in [-1, 1]:
			var x: float = middle + side * (bay.size.x * .5 + 5)
			pen.path([Vector2(x, bay.position.y), Vector2(x + side * 12, bay.position.y + 9), Vector2(x + side * 12, bay.end.y - 9), Vector2(x, bay.end.y)])
	pen.flush(on, Color(GREEN, .75), 1, 2.4)
	for item in see.weapons:
		var rack := Picture.rack(item.code)
		if not PLACES.has(rack):
			continue
		for side in 2:
			var left := Racks.on_wing(item.count, side) if item.carried else 0
			for i in 2:
				var place: Vector2 = PLACES[rack][i]
				_missile(on, pen, Vector2(middle + place.x * (side * 2 - 1), place.y), LONG.get(item.code, LONG[rack]), item, i < left, see.nav.armed)
	for i in see.weapons.size():
		var item: Dictionary = see.weapons[i]
		var at := Vector2(290, 142 + i * 40)
		var count: int = item.count if item.count >= 0 else (DRUM if item.code == "GUN" else 4)
		pen.text(at, NAMES.get(item.code, item.name), 19)
		pen.text(at + Vector2(190, 0), str(count) if item.carried else "-", 23, 1)
		if item.selected:
			pen.box(Rect2(at + Vector2(-9, -27), Vector2(208, 35)))
		pen.flush(on, WHITE if item.selected else (GREEN if item.carried else DIM), 1, 3)
	var stocked := see.flares >= 0
	for row in [["FLARE", see.flares if stocked else 60, 340], ["CHAFF", see.chaff if stocked else 60, 372]]:
		pen.text(Vector2(290, row[2]), row[0], 19)
		pen.text(Vector2(480, row[2]), str(row[1]), 23, 1)
		pen.flush(on, AMBER if row[1] < 4 else GREEN, 1, 3)
	pen.text(Vector2(290, 414), "ARM", 19)
	pen.text(Vector2(480, 414), "ON" if see.nav.armed else "SAFE", 23, 1)
	pen.flush(on, AMBER if see.nav.armed else GREEN, 1, 3)


# A missile from below, or the empty hook that held it.
static func _missile(on: Control, pen: Stroke, at: Vector2, half: float, item: Dictionary, full: bool, armed: bool) -> void:
	if not full:
		pen.line(at - Vector2(0, 9), at + Vector2(0, 9))
		pen.flush(on, DIM, 1, 3)
		return
	var color := (GREEN if armed else WHITE) if item.selected else ICE
	var shape := PackedVector2Array()
	for side in [1, -1]:
		var row := [Vector2(0, -half), Vector2(4, -half + 9), Vector2(4, half - 13), Vector2(11, half - 2), Vector2(4, half), Vector2(0, half)]
		if side < 0:
			row.reverse()
		for point: Vector2 in row:
			if point.x > 0 or side > 0:
				shape.append(at + point * Vector2(side, 1))
	on.draw_colored_polygon(shape, Color(color, .85 if item.selected else .5))
	pen.path(shape, true)
	pen.flush(on, color, 1, 2)
