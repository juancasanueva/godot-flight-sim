extends "res://flight/cockpit/viper_pages/look.gd"
## STORES: the wing from behind with what hangs from each station, the gun and the master arm.
## Column and row of the stations that carry each weapon, from the middle outward.
const PLACES := {"AIM9X": Vector2(208, 0), "AIM120": Vector2(146, 1), "AGM65": Vector2(86, 2)}
const SHORT := {"AIM9X": "9X", "AIM120": "120C", "AGM65": "65F", "GBU24": "G24", "AGM88": "88C"}
const FULL := 412 # Rounds of the M61A2.
const WING := 118.0


## Weapons left on one wing, of those that the jet still carries; the left one fires last.
static func on_wing(count: int, side: int) -> int:
	return 2 if count < 0 else (ceili(count / 2.0) if side == 0 else floori(count / 2.0))


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_wing(on, pen)
	var chosen: Dictionary = {}
	for item in see.weapons:
		if item.selected:
			chosen = item
		if PLACES.has(Picture.rack(item.code)):
			for side in 2:
				_station(on, pen, item, side)
	var gun: Dictionary = see.weapons[0]
	var words := "GUN %d" % (gun.count if gun.count >= 0 else FULL)
	if gun.selected:
		tab(on, Vector2(256, 40), words, 24, GREEN)
	else:
		pen.text(Vector2(256, 52), words, 24, .5)
		pen.flush(on, GREEN, 1, 3.2)
	pen.text(Vector2(256, 212), "TANK", 18, .5)
	pen.text(Vector2(256, 236), "FLIR", 18, .5)
	pen.flush(on, DIM.lightened(.2), 1, 2.6)
	if chosen:
		var left: int = chosen.count
		pen.text(Vector2(256, 334), chosen.name, 32, .5)
		pen.text(Vector2(256, 374), "---" if not chosen.carried else ("X %d" % left if left >= 0 else "RDY"), 28, .5)
		pen.flush(on, AMBER, 1, 3.8)
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(256, 426), "IMPACT %02d" % ceili(seconds), 28, RED)
	elif see.nav.armed:
		tab(on, Vector2(256, 426), "ARM", 34, AMBER)
	else:
		pen.text(Vector2(256, 444), "SAFE", 38, .5)
		pen.flush(on, GREEN, 1, 4)
	if see.flares >= 0:
		pen.text(Vector2(20, 408), "FLR", 20)
		pen.text(Vector2(130, 408), str(see.flares), 24, 1)
		pen.text(Vector2(20, 444), "CHF", 20)
		pen.text(Vector2(130, 444), str(see.chaff), 24, 1)
		pen.flush(on, AMBER if mini(see.flares, see.chaff) < 4 else CYAN, 1, 3)


static func _wing(on: Control, pen: Stroke) -> void:
	var skin := PackedVector2Array()
	for point: Vector2 in [Vector2(0, -34), Vector2(22, -30), Vector2(38, -10), Vector2(232, -6), Vector2(236, 0), Vector2(40, 10), Vector2(30, 26), Vector2(0, 30)]:
		skin.append(Vector2(256, WING) + point)
	for i in range(skin.size() - 2, 0, -1):
		skin.append(Vector2(512 - skin[i].x, skin[i].y))
	on.draw_colored_polygon(skin, Color(GREEN, .12))
	pen.path(skin, true)
	for side in [-1, 1]:
		var fin := Vector2(256 + side * 26, WING - 28)
		pen.path([fin, fin + Vector2(side * 22, -52), fin + Vector2(side * 28, -52), fin + Vector2(side * 10, 12)])
	pen.flush(on, GREEN, 1, 2.6)


static func _station(on: Control, pen: Stroke, item: Dictionary, side: int) -> void:
	var spot: Vector2 = PLACES[Picture.rack(item.code)]
	var x := 256 + spot.x * (side * 2 - 1)
	var y := 172 + spot.y * 40
	pen.line(Vector2(x, WING + 6), Vector2(x, y - 24))
	pen.flush(on, Color(GREEN, .7), 1, 2.4)
	var left := on_wing(item.count, side) if item.carried else 0
	if left == 0:
		pen.line(Vector2(x - 11, y - 11), Vector2(x + 11, y + 11))
		pen.line(Vector2(x - 11, y + 11), Vector2(x + 11, y - 11))
		pen.flush(on, DIM, 1, 2.8)
		return
	var words := "%d %s" % [left, SHORT.get(item.code, item.name)]
	if item.selected:
		tab(on, Vector2(x, y), words, 18, AMBER)
	else:
		pen.text(Vector2(x, y + 9), words, 18, .5)
		pen.flush(on, GREEN, 1, 2.9)
