extends "res://flight/cockpit/lightning_pages/signs.gd"
## FCS: the jet from its side and from above, with its surfaces and its doors. SMS: the same outline with
## the weapons in its bays.
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
## Middle of each weapon's place in the right half, in units of the outline: two inside, one at the door,
## and one under the wing tip.
const PLACES := {"AIM120": [Vector2(.055, .02), Vector2(.165, .02)], "AGM65": [Vector2(.30, .12), Vector2(.42, .16)], "AIM9X": [Vector2(.56, .15), Vector2(.655, .20)]}
const NUMBERS := {"AIM120": [5, 4], "AGM65": [3, 3], "AIM9X": [2, 1]} # Stations at the left; the right ones count on from 6.
const DRUM := 180 # Rounds of the gun.


static func controls(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var drop := (room.y - 588) * .3
	var side_ := Vector2(room.x * .5 + 46, 104 + drop * .5)
	pen.path(half(SIDE, side_, 168), true)
	pen.path(half(HOOD, side_, 168))
	pen.path(half(BOW, side_, 168))
	var at := Vector2(room.x * .5, 372 + drop)
	planform(pen, at, 192)
	pen.flush(on, PALE, 1, 2.4)
	var angles := jet.surfaces()
	# Doors of the gear: open ones are drawn full.
	for spot: Vector2 in [Vector2(0, -.70), Vector2(-.155, .06), Vector2(.155, .06)]:
		var door := Rect2(at + spot * 192 - Vector2(10, 14), Vector2(20, 28))
		if jet.wheels > 0:
			on.draw_rect(door, LIME if jet.wheels >= 1 else YELLOW)
		else:
			pen.box(door)
	pen.text(at + Vector2(0, -44), "CG %d" % (24 - roundi(9 * (1 - jet.fuel / Systems.INTERNAL))), 15, .5)
	pen.text(at + Vector2(0, -20), "15 C", 15, .5)
	for i in 2:
		var way := i * 2 - 1
		for item in [["LEF", Vector2(.50, .03)], ["FLPN", Vector2(.45, .27)], ["RUD", Vector2(.22, .37)], ["STAB", Vector2(.37, .68)]]:
			var angle := roundi(angles[item[0]][i])
			var spot: Vector2 = at + item[1] * Vector2(way, 1) * 192
			pen.text(spot + Vector2(0, 6), str(absi(angle)), 14, .5)
			if angle and item[0] != "RUD":
				# An arrow beside the edge that moved, the way it went.
				var out := spot + Vector2(way * 27, 0)
				var tall := 9.0 * signi(angle)
				pen.line(out - Vector2(0, tall), out + Vector2(0, tall))
				pen.path([out + Vector2(-4, tall * .3), out + Vector2(0, tall), out + Vector2(4, tall * .3)])
	legend(pen, Vector2(38, 216 + drop), ["GWT %s" % Systems.thousands(jet.weight()), "G-LIM 9", "AOA %.1f" % jet.alpha, "%.1f G" % jet.load], 0, 14)
	pen.flush(on, LIME, 1, 2.7)
	_stick(on, pen, jet, Vector2(room.x - 72, 238 + drop))
	var sound := jet.condition > .6
	legend(pen, Vector2(14, room.y - 62), ["FCS", "INTEG", "PASS" if jet.condition >= 1 else ("DEGD" if sound else "FAIL")], 0, 15)
	pen.flush(on, LIME if jet.condition >= 1 else (YELLOW if sound else RED), 1, 2.9)
	legend(pen, Vector2(room.x - 14, room.y - 40), ["GEAR", "DOWN" if jet.wheels >= 1 else ("UP" if jet.wheels <= 0 else "MOVING")], 1, 15)
	pen.flush(on, YELLOW if jet.wheels > 0 and jet.wheels < 1 else LIME, 1, 2.9)
	title(on, pen, see, "FCS")


# What the pilot asks for: the square follows the stick.
static func _stick(on: Control, pen: Stroke, jet: Systems, at: Vector2) -> void:
	const HALF := 42.0
	pen.box(Rect2(at - Vector2.ONE * HALF, Vector2.ONE * HALF * 2))
	pen.line(at - Vector2(HALF, 0), at + Vector2(HALF, 0))
	pen.line(at - Vector2(0, HALF), at + Vector2(0, HALF))
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		pen.path([at + corner * Vector2(22, 9), at + corner * 22, at + corner * Vector2(9, 22)])
	pen.flush(on, PALE, 1, 2.2)
	var spot := at + jet.stick * Vector2(HALF - 6, HALF - 6)
	pen.box(Rect2(spot - Vector2.ONE * 6, Vector2.ONE * 12))
	pen.flush(on, AQUA, 1, 2.8)
	on.draw_circle(spot, 2.6, LIME, true, -1, true)


static func glance(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var at := room * .5 + Vector2(0, 14)
	planform(pen, at, room.y * .46)
	pen.flush(on, PALE if jet.condition > .6 else YELLOW, 1, 2.2)
	for spot: Vector2 in [Vector2(0, -.70), Vector2(-.155, .06), Vector2(.155, .06)]:
		var door := Rect2(at + spot * room.y * .46 - Vector2(4, 6), Vector2(8, 12))
		if jet.wheels > 0:
			on.draw_rect(door, LIME if jet.wheels >= 1 else YELLOW)
	pen.text(Vector2(12, 28), "%.1f G" % jet.load, 15)
	pen.text(Vector2(room.x - 12, 28), "%.1f" % jet.alpha, 15, 1)
	pen.flush(on, LIME, 1, 2.7)


# --- SMS ----------------------------------------------------------------------------------------

static func stores(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var size := 372.0
	var at := Vector2(room.x * .5, 262 + (room.y - 588) * .3)
	for side: int in [-1, 1]:
		pen.path(half(BODY.slice(3), at, size, side))
		pen.path(half([Vector2(.02, -.26), Vector2(.215, -.26), Vector2(.235, -.14), Vector2(.235, .28), Vector2(.02, .28)], at, size, side), true) # Bay.
	pen.flush(on, GREY, 1, 2.3)
	for item in see.weapons:
		var rack := Picture.rack(item.code)
		if PLACES.has(rack):
			for side in 2:
				var left: int = mini(Racks.on_wing(item.count, side) if item.carried else 0, 2)
				for i in 2:
					if rack == "AGM65" and i > 0 and left < 2:
						continue
					var spot: Vector2 = at + PLACES[rack][i] * Vector2(side * 2 - 1, 1) * size
					_weapon(on, pen, spot, item, i < left)
					var number: int = NUMBERS[rack][i]
					pen.text(spot + Vector2(0, -78), str(12 - number if side else number), 13, .5)
					pen.flush(on, GREY.lightened(.2), 1, 2.4)
	var gun: Dictionary = see.weapons[0]
	pen.text(at + Vector2(-134, -132), "GUN %d" % (gun.count if gun.count >= 0 else DRUM), 15, .5)
	pen.flush(on, LIME if gun.selected else GREY.lightened(.2), 1, 2.8)
	var words := weapon(see)
	var wide := Stroke.width(words, 17) + 26
	var plate := Rect2(at.x - wide * .5, at.y + 146, wide, 34)
	on.draw_rect(plate, NIGHT)
	pen.box(plate)
	pen.text(plate.get_center() + Vector2(0, 8), words, 17, .5)
	pen.flush(on, YELLOW if words.ends_with("EMPTY") else LIME, 1, 3)
	var stocked := see.flares >= 0
	var box := Rect2(at.x - 74, at.y + 194, 148, 62)
	on.draw_rect(box, NIGHT)
	pen.box(box)
	legend(pen, box.position + Vector2(12, 25), ["CHAFF", "FLARE"], 0, 15)
	legend(pen, Vector2(box.end.x - 12, box.position.y + 25), [str(see.chaff if stocked else 60), str(see.flares if stocked else 60)], 1, 15)
	pen.flush(on, PALE, 1, 2.8)
	var open := see.nav.armed and (see.weapon == "AIM-120" or see.strikes)
	legend(pen, Vector2(14, room.y - 62), ["DOORS", "OPEN" if open else "CLOSED"], 0, 15)
	pen.flush(on, YELLOW if open else LIME, 1, 2.8)
	legend(pen, Vector2(room.x - 14, 28), ["LIVE" if see.nav.armed else "SAFE"], 1, 17)
	pen.flush(on, RED if see.nav.armed else PALE, 1, 3)
	var seconds := see.impact()
	if seconds >= 0:
		legend(pen, Vector2(room.x - 14, room.y - 40), ["IMPACT", "%02d" % ceili(seconds)], 1, 17)
		pen.flush(on, YELLOW, 1, 3)
	title(on, pen, see, "SMS")


# A missile from above: full while it is there.
static func _weapon(on: Control, pen: Stroke, at: Vector2, item: Dictionary, there: bool) -> void:
	var long: float = {"AIM120": 62.0, "AIM9X": 52.0, "GBU24": 68.0, "AGM88": 66.0}.get(item.code, 40.0)
	var wide: float = {"AIM120": 4.6, "AIM9X": 3.4, "AGM88": 5.6}.get(item.code, 8.0)
	var shape := PackedVector2Array([Vector2(0, -long), Vector2(wide, -long + wide * 3), Vector2(wide, -4), Vector2(wide + 8, 6), Vector2(wide, 6), Vector2(wide, long - 17), Vector2(wide + 8, long - 5),
		Vector2(wide + 8, long), Vector2(-wide - 8, long), Vector2(-wide - 8, long - 5), Vector2(-wide, long - 17), Vector2(-wide, 6), Vector2(-wide - 8, 6), Vector2(-wide, -4), Vector2(-wide, -long + wide * 3)])
	for i in shape.size():
		shape[i] += at
	if there:
		on.draw_colored_polygon(shape, LIME if item.selected else Color(LIME, .5))
	else:
		pen.path(shape, true)
		pen.flush(on, GREY, 1, 1.8)
	if item.selected and there:
		pen.path(shape, true)
		pen.flush(on, PALE, 1, 1.6)


static func bays(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var at := room * .5 + Vector2(0, 8)
	for side: int in [-1, 1]:
		pen.path(half(BODY.slice(4), at, 150, side))
		pen.path(half(FIN, at, 150, side), true)
	pen.flush(on, GREY, 1, 2.2)
	var words := weapon(see)
	var height := minf(15, 15 * (room.x - 60) / Stroke.width(words, 15))
	var plate := Rect2(at.x - Stroke.width(words, height) * .5 - 10, at.y - 14, Stroke.width(words, height) + 20, 30)
	on.draw_rect(plate, NIGHT)
	pen.box(plate)
	pen.text(plate.get_center() + Vector2(0, height * .5), words, height, .5)
	pen.flush(on, YELLOW if words.ends_with("EMPTY") else LIME, 1, 2.8)
