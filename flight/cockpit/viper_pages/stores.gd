extends "res://flight/cockpit/viper_pages/look.gd"
## SMS: what hangs on each station, what is selected and what is left.
const Jet := preload("res://flight/gunnery/combat_hud.gd")
const MIDDLE := Vector2(150, 236)
const LENGTH := 330.0
## Stations of each weapon from the wing tip inward, in jet lengths.
const RACKS := {
	"AIM120": [Vector2(.31, .10), Vector2(.255, .12)],
	"AIM9X": [Vector2(.215, .10), Vector2(.175, .07)],
	"AGM65": [Vector2(.135, .06), Vector2(.10, .03)],
}


## Places of a weapon on the right wing.
static func places(code: String) -> Array:
	return RACKS.get(Picture.rack(code), [])


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var skin := PackedVector2Array()
	for point in Jet.JET:
		skin.append(MIDDLE + point * LENGTH)
	for i in range(Jet.JET.size() - 1, 0, -1):
		skin.append(MIDDLE + Jet.JET[i] * Vector2(-1, 1) * LENGTH)
	on.draw_colored_polygon(skin, Color(CYAN, .1))
	pen.path(skin, true)
	pen.flush(on, Color(CYAN, .8), 1, 2.6)
	for item in see.weapons:
		if places(item.code) and item.carried:
			_rack(on, pen, item)
	_gun(on, pen, see.weapons[0])
	_list(on, pen, see)


static func _rack(on: Control, pen: Stroke, item: Dictionary) -> void:
	var color := AMBER if item.selected else GREEN
	var slots := places(item.code)
	for i in 4:
		# The outer pair goes last, left before right.
		var spot: Vector2 = slots[i / 2] * Vector2(1 if i % 2 else -1, 1)
		var at := MIDDLE + spot * LENGTH
		var body := Rect2(at - Vector2(4, 26), Vector2(8, 46))
		if item.count >= 0 and i >= item.count:
			on.draw_rect(body, Color(GREEN, .25), false, 2)
			continue
		on.draw_rect(body, color)
		on.draw_colored_polygon([at + Vector2(-4, -26), at + Vector2(0, -36), at + Vector2(4, -26)], color)
		on.draw_colored_polygon([at + Vector2(-9, 20), at + Vector2(0, 8), at + Vector2(9, 20)], color)


static func _gun(on: Control, pen: Stroke, item: Dictionary) -> void:
	var muzzle := MIDDLE + Vector2(-.052, -.13) * LENGTH
	pen.line(muzzle, muzzle + Vector2(0, -26))
	pen.flush(on, AMBER if item.selected else GREEN, 1, 5)


static func _list(on: Control, pen: Stroke, see: Picture) -> void:
	var y := 74.0
	for item in see.weapons:
		var empty: bool = item.count == 0 and item.carried
		var color := RED if empty else (AMBER if item.selected else (GREEN if item.carried else DIM))
		if item.selected:
			on.draw_rect(Rect2(296, y - 32, 200, 42), Color(AMBER, .2))
			pen.box(Rect2(296, y - 32, 200, 42))
		pen.text(Vector2(306, y), item.name, 22)
		pen.text(Vector2(488, y), "---" if not item.carried else ("∞" if item.count < 0 else str(item.count)), 25, 1)
		pen.flush(on, color, 1, 3.2)
		y += 49
	if see.flares >= 0:
		y += 8
		for row in [["FLARE", see.flares], ["CHAFF", see.chaff]]:
			pen.text(Vector2(306, y), row[0], 20)
			pen.text(Vector2(488, y), str(row[1]), 24, 1)
			pen.flush(on, RED if row[1] == 0 else (AMBER if row[1] < 4 else CYAN), 1, 3)
			y += 40
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(396, 408), "IMPACT %02d" % ceili(seconds), 24, RED)
	elif see.weapon:
		tab(on, Vector2(396, 408), "MASTER ARM", 22, AMBER)
	else:
		pen.text(Vector2(396, 418), "SAFE", 28, .5)
		pen.flush(on, GREEN, 1, 3.4)
