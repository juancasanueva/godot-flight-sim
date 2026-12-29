extends "res://flight/cockpit/typhoon_pages/signs.gd"
## STOR: the jet from above with a missile in each place that still holds one.
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const MID := Vector2(256, 262)
const TALL := 226.0 # Half the length of the jet.
const DRUM := 150 # Rounds of the gun.
## Places at the right half of the jet, the first ones filled first.
const PLACES := {"AIM120": [Vector2(22, 0), Vector2(22, 84)], "AGM65": [Vector2(56, 100), Vector2(86, 106)], "AIM9X": [Vector2(146, 132), Vector2(116, 112)]}


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	pen.path(outline(HALF, MID, 0, TALL), true)
	pen.path([MID + Vector2(-10, -150), MID + Vector2(0, -186), MID + Vector2(10, -150), MID + Vector2(0, -128)], true)
	pen.flush(on, BLUE, 1, 3.4)
	var stocked := see.flares >= 0
	for row in [["CHAFF", see.chaff if stocked else 212, 32], ["FLARE", see.flares if stocked else 172, 58], ["DECOY", 2, 84]]:
		pen.text(Vector2(14, row[2]), "%s %d" % [row[0], row[1]], 17)
		pen.flush(on, AMBER if row[1] < 4 and row[2] < 84 else WHITE, 1, 2.8)
	pen.text(Vector2(498, 34), "MASS", 18, 1)
	pen.flush(on, WHITE, 1, 3)
	var live: bool = see.nav.armed
	caption(on, Vector2(428, 64), "LIVE" if live else "SAFE", 18, ALARM if live else LIME, 70)
	var chosen := {}
	for item in see.weapons:
		if item.selected:
			chosen = item
		if PLACES.has(Picture.rack(item.code)):
			for side in 2:
				var left := Racks.on_wing(item.count, side) if item.carried else 0
				for i in 2:
					_missile(on, pen, MID + PLACES[Picture.rack(item.code)][i] * Vector2(side * 2 - 1, 1), item, i < left, live)
	var gun: Dictionary = see.weapons[0]
	var rounds := str(gun.count if gun.count >= 0 else DRUM)
	var half := maxf(26, Stroke.width(rounds, 17) * .5 + 7)
	pen.box(Rect2(MID + Vector2(-half, -92), Vector2(half * 2, 28)))
	pen.text(MID + Vector2(0, -71), rounds, 17, .5)
	pen.flush(on, LIME if gun.selected else WHITE, 1, 3)
	if chosen:
		var words := short_name(chosen.code)
		var empty: bool = chosen.count == 0 or not chosen.carried
		words += " EMPTY" if empty else (" SAFE" if not live else (" SHOOT" if see.shoot else " READY"))
		pen.text(Vector2(14, 492), words, 20)
		pen.flush(on, AMBER if empty or not live else LIME, 1, 3.2)
	if see.impact() >= 0:
		pen.text(Vector2(498, 492), "TTI %02d" % ceili(see.impact()), 20, 1)
		pen.flush(on, ALARM, 1, 3.2)


static func _missile(on: Control, pen: Stroke, at: Vector2, item: Dictionary, full: bool, live: bool) -> void:
	if not full:
		pen.line(at + Vector2(0, -8), at + Vector2(0, 8))
		pen.flush(on, Color(WHITE, .35), 1, 2.4)
		return
	pen.path([at + Vector2(-4, 28), at + Vector2(-4, -20), at + Vector2(0, -31), at + Vector2(4, -20), at + Vector2(4, 28)], true)
	pen.path([at + Vector2(-4, 14), at + Vector2(-12, 28), at + Vector2(-4, 28)])
	pen.path([at + Vector2(4, 14), at + Vector2(12, 28), at + Vector2(4, 28)])
	pen.flush(on, WHITE, 1, 2.6)
	if item.selected:
		var words: String = short_name(item.code)
		var room := Vector2(Stroke.width(words, 11) + 8, 18)
		on.draw_rect(Rect2(at + Vector2(-room.x * .5, 30), room), LIME if live else CAPTION)
		print_dark(on, at + Vector2(0, 44), words, 11, .5)
