extends "res://flight/cockpit/viper_pages/look.gd"
## ARMT: the outline of the jet with what hangs from each station, the gun and the master arm.
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
## Middle of the two stations on the right wing that carry each weapon; the left mirrors it.
const PLACES := {"AIM120": [Vector2(40, 212), Vector2(40, 290)], "AIM9X": [Vector2(102, 256), Vector2(164, 266)],
	"AGM65": [Vector2(102, 326), Vector2(164, 326)]}
const SHORT := {"AIM120": "120C", "AIM9X": "9X", "AGM65": "65D", "GBU24": "G24", "AGM88": "88C", "GUN": "GUN"}
const PLANFORM := [Vector2(0, 104), Vector2(26, 156), Vector2(40, 176), Vector2(196, 268), Vector2(196, 300), Vector2(150, 356), Vector2(44, 360), Vector2(36, 392), Vector2(0, 392)]
const ROUNDS := 500 # The drum of the gun.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	pen.path(PLANFORM.map(func(p: Vector2) -> Vector2: return p + Vector2(256, 0)))
	pen.path(PLANFORM.map(func(p: Vector2) -> Vector2: return Vector2(256 - p.x, p.y)))
	pen.flush(on, Color(GREEN, .7), 1, 2.4)
	var shown := 0
	for item in see.weapons:
		# A row of what is left along the top, with the selected one boxed.
		var at := Vector2(82 + shown * 116, 34)
		var count := str(item.count if item.count >= 0 else (ROUNDS if item.code == "GUN" else 4)) if item.carried else "-"
		pen.text(at, SHORT.get(item.code, item.name), 20, .5)
		pen.text(at + Vector2(0, 30), count, 22, .5)
		if item.selected:
			pen.box(Rect2(at + Vector2(-46, -28), Vector2(92, 66)))
		pen.flush(on, WHITE if item.selected else (GREEN if item.carried else DIM), 1, 3.1)
		shown += 1
		if PLACES.has(Picture.rack(item.code)):
			for side in 2:
				var left := Racks.on_wing(item.count, side) if item.carried else 0
				for i in 2:
					var spot: Vector2 = PLACES[Picture.rack(item.code)][i]
					_station(on, pen, Vector2(256 + spot.x * (side * 2 - 1), spot.y), item, i < left, see.nav.armed)
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(256, 426), "IMPACT %02d" % ceili(seconds), 26, RED)
	else:
		pen.text(Vector2(256, 436), "ARM" if see.nav.armed else "SAFE", 28, .5)
		if see.nav.armed:
			pen.box(Rect2(206, 402, 100, 42))
		pen.flush(on, AMBER if see.nav.armed else GREEN, 1, 3.6)
	pen.text(Vector2(14, 122), "HIGH", 17)
	pen.text(Vector2(14, 146), "%d" % (see.weapons[0].count if see.weapons[0].count >= 0 else ROUNDS), 17)
	var ground: bool = see.strikes
	for i in 2:
		pen.text(Vector2(498, 122 + i * 30), ["A/G CMBT", "A/A CMBT"][i], 16, 1)
		if i == int(not ground):
			pen.box(Rect2(372, 101 + i * 30, 132, 27))
	if see.flares >= 0:
		pen.text(Vector2(14, 414), "FLR %d" % see.flares, 18)
		pen.text(Vector2(14, 440), "CHF %d" % see.chaff, 18)
	pen.flush(on, GREEN, 1, 2.7)


static func _station(on: Control, pen: Stroke, at: Vector2, item: Dictionary, full: bool, armed: bool) -> void:
	if not full:
		pen.line(at + Vector2(-8, 0), at + Vector2(8, 0))
		pen.flush(on, DIM, 1, 2.6)
		return
	pen.text(at + Vector2(0, -4), "RDY" if item.selected and armed else "STBY", 12, .5)
	pen.text(at + Vector2(0, 14), SHORT.get(item.code, item.name), 14, .5)
	if item.selected:
		pen.box(Rect2(at + Vector2(-28, -23), Vector2(56, 43)))
	pen.flush(on, AMBER if item.selected and armed else (WHITE if item.selected else GREEN), 1, 2.6)
