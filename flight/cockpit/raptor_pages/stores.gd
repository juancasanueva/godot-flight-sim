extends "res://flight/cockpit/raptor_pages/signs.gd"
## SMS: the jet from the front with its bays open, the thrust, and what is left to shoot.
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const MID := Vector2(256, 232)
const DRUM := 480 # Rounds of the gun.
const NAMES := {"GUN": "GUN", "AIM9X": "AIM-9X", "AIM120": "AIM-120C", "AGM65": "AGM-65"}
## Places in the right half of the bays, from the middle of the jet.
const PLACES := {"AIM120": [Vector2(20, 96), Vector2(52, 96)], "AGM65": [Vector2(84, 96), Vector2(84, 96)], "AIM9X": [Vector2(134, 70), Vector2(158, 70)]}


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for side in 2:
		gauge(on, pen, Vector2(166 + side * 196, 84), 24, str(roundi(jet.thrust[side])), jet.thrust[side] / Systems.WET)
	pen.text(Vector2(256, 92), "THRUST", 17, .5)
	pen.flush(on, GREEN, 1, 2.8)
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
		words = "%s--%s" % [NAMES.get(chosen.code, chosen.name), "EMPTY" if chosen.count == 0 or not chosen.carried else ("SHOOT" if see.shoot else "READY")]
		color = YELLOW if words.ends_with("EMPTY") else GREEN
	plaque(on, Vector2(256, 136), words, 21, color, true)
	_front(on, pen)
	for item in see.weapons:
		var rack := Picture.rack(item.code)
		if PLACES.has(rack):
			for side in 2:
				var left := Racks.on_wing(item.count, side) if item.carried else 0
				for i in 2:
					if rack != "AGM65" or i == 0:
						_place(on, pen, MID + PLACES[rack][i] * Vector2(side * 2 - 1, 1), item, i < left, see.nav.armed)
	var gun: Dictionary = see.weapons[0]
	var stocked := see.flares >= 0
	var boxes := [["GUN", gun.count if gun.count >= 0 else DRUM, gun.selected], ["FLARE", see.flares if stocked else 60, false],
		["CHAFF", see.chaff if stocked else 60, false], ["PROG", 1, false]]
	for i in boxes.size():
		var at := Vector2(82 + i * 116, 408)
		pen.box(Rect2(at - Vector2(40, 20), Vector2(80, 38)))
		pen.text(at + Vector2(0, 11), str(boxes[i][1]), 23, .5)
		pen.text(at + Vector2(0, 42), boxes[i][0], 15, .5)
		pen.flush(on, WHITE if boxes[i][2] else (YELLOW if boxes[i][1] < 4 and i < 3 else GREEN), 1, 3)


static func _front(on: Control, pen: Stroke) -> void:
	for side in [-1, 1]:
		var way := Vector2(side, 1)
		pen.path([MID + Vector2(0, -34) * way, MID + Vector2(34, -34) * way, MID + Vector2(74, -4) * way, MID + Vector2(52, 34) * way, MID + Vector2(0, 34) * way])
		pen.path([MID + Vector2(74, -4) * way, MID + Vector2(232, 6) * way, MID + Vector2(232, 10) * way, MID + Vector2(70, 8) * way])
		pen.path([MID + Vector2(44, -28) * way, MID + Vector2(82, -74) * way, MID + Vector2(90, -74) * way, MID + Vector2(62, -14) * way])
		pen.path([MID + Vector2(24, -34) * way, MID + Vector2(18, -52) * way, MID + Vector2(0, -58) * way]) # Canopy.
		pen.path([MID + Vector2(52, 4) * way, MID + Vector2(62, 10) * way, MID + Vector2(48, 30) * way, MID + Vector2(34, 30) * way, MID + Vector2(34, 6) * way], true) # Intakes.
		# Bays: the big ones below, a small one at each side.
		pen.path([MID + Vector2(2, 62) * way, MID + Vector2(106, 62) * way, MID + Vector2(106, 124) * way, MID + Vector2(2, 124) * way], true)
		pen.path([MID + Vector2(116, 40) * way, MID + Vector2(176, 40) * way, MID + Vector2(176, 98) * way, MID + Vector2(116, 98) * way], true)
	pen.flush(on, GREEN, 1, 2.4)


# A missile seen from the front, in the colour of its state.
static func _place(on: Control, pen: Stroke, at: Vector2, item: Dictionary, full: bool, armed: bool) -> void:
	var color := (GREEN if armed else WHITE) if item.selected else FILL
	if not full:
		pen.line(at - Vector2(5, 0), at + Vector2(5, 0))
		pen.flush(on, DIM, 1, 2.6)
		return
	on.draw_circle(at, 6, color, true, -1, true)
	for i in 4:
		var way := Vector2.from_angle(PI / 4 + i * PI / 2)
		pen.line(at + way * 6, at + way * 13)
	if item.selected:
		pen.box(Rect2(at - Vector2(14, 20), Vector2(28, 40)))
	pen.flush(on, color, 1, 2.8)
