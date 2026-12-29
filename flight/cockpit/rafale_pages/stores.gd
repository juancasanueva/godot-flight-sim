extends "res://flight/cockpit/rafale_pages/signs.gd"
## STORES: the jet from above in thin blue lines, with what hangs from each of its ten stations.
## Missiles are white, purple when the pilot has chosen them and green with a target; tanks are yellow.
const Stores := preload("res://flight/airframe/rafale_stores.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MID := Vector2(284, -4)
const DRUM := 125 # Rounds of the gun.
const RACK := 3 # Bombs on one rack.
## Half of the outline, from the open nose to the tail, and its canard; pixels from the middle.
const SKIN := [Vector2(27, 62), Vector2(39, 116), Vector2(41, 176), Vector2(60, 184), Vector2(70, 226), Vector2(196, 352), Vector2(196, 386), Vector2(38, 402), Vector2(30, 440), Vector2(0, 440)]
const CANARD := [Vector2(39, 116), Vector2(88, 166), Vector2(88, 186), Vector2(41, 176)]
## Where each station lies, left to right as in rafale_stores.gd: the middle of its store.
const PLACES := [Vector2(-196, 330), Vector2(-138, 338), Vector2(-92, 300), Vector2(-40, 374), Vector2(0, 306),
	Vector2(30, 162), Vector2(40, 374), Vector2(92, 300), Vector2(138, 338), Vector2(196, 330)]
## Which of the game's weapons each store belongs to; all others are for the ground.
const CLASS := {Stores.MAGIC: "AIM9X", Stores.MICA: "AIM9X", Stores.METEOR: "AIM120"}
const PASSIVE := [Stores.EMPTY, Stores.TANK, Stores.POD]


## Whether what hangs from a station has gone. The outer ones leave first, left before right.
static func gone(see: Picture, station: int) -> bool:
	var code: int = see.stations[station]
	if code in PASSIVE:
		return false
	var item := weapon_of(see, code)
	if item.is_empty() or item.count < 0:
		return false
	var before := 0 # Those of the same kind that stay longer.
	for i in see.stations.size():
		if i != station and see.stations[i] not in PASSIVE and CLASS.get(see.stations[i], "") == CLASS.get(code, "") and _order(i) < _order(station):
			before += RACK if see.stations[i] == Stores.HAMMER else 1
	return item.count <= before


# The middle stations come first.
static func _order(station: int) -> int:
	return absi(station * 2 - 9) * 2 + int(station < 5)


## The weapon of the game behind a store, or an empty dictionary.
static func weapon_of(see: Picture, code: int) -> Dictionary:
	for item in see.weapons:
		if item.code == CLASS.get(code, "") or not CLASS.has(code) and item.code not in ["GUN", "AIM9X", "AIM120"]:
			return item
	return {}


static func label(code: int) -> String:
	return String(Stores.KIT.labels[code]).to_upper().replace("×", "X")


## What the pilot calls a weapon; the game knows them by the names of American jets.
static func called(see: Picture, item: Dictionary) -> String:
	match item.code:
		"AIM9X": return String(Aircraft.missiles("Rafale")[0]).to_upper()
		"AIM120": return String(Aircraft.missiles("Rafale")[1]).to_upper()
		"AGM65":
			for code in see.stations:
				if code not in PASSIVE and not CLASS.has(code):
					return label(code)
	# In the campaign the armourers say what it is: the code only names the shape that it borrows.
	return String(item.get("title", item.name)).to_upper()


## What the jet carries, as lines of number and name.
static func manifest(see: Picture) -> PackedStringArray:
	var sum := {}
	for i in see.stations.size():
		if see.stations[i] != Stores.EMPTY and not gone(see, i):
			sum[see.stations[i]] = sum.get(see.stations[i], 0) + 1
	var lines := PackedStringArray()
	for code: int in sum:
		lines.append("%d %s" % [sum[code], label(code)])
	return lines


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var skin := PackedVector2Array()
	for side in [-1, 1]:
		for shape: Array in [SKIN, CANARD]:
			skin.clear()
			for point: Vector2 in shape:
				skin.append(MID + point * Vector2(side, 1))
			pen.path(skin)
	pen.flush(on, AQUA, 1, 2.2)
	for i in PLACES.size():
		pen.arc(MID + PLACES[i], 3, 0, TAU, 10)
	pen.flush(on, Color(AQUA, .7), 1, 1.8)
	for i in mini(see.stations.size(), PLACES.size()):
		if not gone(see, i):
			_store(on, pen, MID + PLACES[i], see.stations[i], _tint(see, see.stations[i]), signf(PLACES[i].x))
	_gun(on, pen, see)
	key(on, pen, Rect2(12, 56, 70, 26), "REAL" if see.nav.armed else "SAFE", see.nav.armed, 16, AMBER)
	var lines := manifest(see)
	for i in lines.size():
		pen.text(Vector2(12, 108 + i * 21), lines[i], 13)
	pen.flush(on, PAPER, 1, 2.1)
	_chosen(on, pen, see)


static func _tint(see: Picture, code: int) -> Color:
	var item := weapon_of(see, code)
	if code in PASSIVE or item.is_empty() or not item.selected:
		return PAPER
	return LIME if see.target else PURPLE


# The weapon in use, and what the pilot can do with it.
static func _chosen(on: Control, pen: Stroke, see: Picture) -> void:
	var stocked := see.flares >= 0
	for row in [["CHF", see.chaff if stocked else 60, 460], ["FLR", see.flares if stocked else 32, 485]]:
		say(on, pen, Vector2(400, row[2]), row[0], 16, PAPER)
		say(on, pen, Vector2(500, row[2]), str(row[1]), 18, AMBER if row[1] < 4 else LIME, 1)
	for item in see.weapons:
		if not item.selected:
			continue
		var empty: bool = item.count == 0 or not item.carried
		var words := called(see, item)
		say(on, pen, Vector2(12, 460), words + ("" if item.count < 0 else " %d" % item.count), 20, PURPLE if not see.target else LIME)
		var state := "EMPTY" if empty else ("SHOOT" if see.shoot else ("LOCKED" if see.target else "READY"))
		say(on, pen, Vector2(12, 485), state, 18, AMBER if empty else LIME)
	if see.impact() >= 0:
		say(on, pen, Vector2(272, 478), "IMPACT %02d" % ceili(see.impact()), 19, ALARM, .5)


static func _gun(on: Control, pen: Stroke, see: Picture) -> void:
	var gun: Dictionary = see.weapons[0] if see.weapons else {"count": -1, "selected": false}
	var at := MID + Vector2(112, 118)
	var tone := LIME if gun.selected else PAPER
	pen.path([at + Vector2(-3, -36), at + Vector2(3, -36), at + Vector2(3, 0), at + Vector2(-3, 0)], true)
	pen.path([at + Vector2(-12, -4), at + Vector2(-6, 6), at + Vector2(6, 6), at + Vector2(12, -4)])
	pen.flush(on, tone, 1, 2.4)
	say(on, pen, at + Vector2(0, 28), str(gun.count if gun.count >= 0 else DRUM), 18, tone, .5)


static func _store(on: Control, pen: Stroke, at: Vector2, code: int, tone: Color, side: float) -> void:
	match code:
		Stores.EMPTY:
			pass
		Stores.TANK:
			var tank := PackedVector2Array()
			for i in 13:
				tank.append(at + Vector2(-cos(i * PI / 12) * 17, -62 - sin(i * PI / 12) * 20))
			tank.append_array([at + Vector2(17, 40), at + Vector2(5, 88), at + Vector2(-5, 88), at + Vector2(-17, 40)])
			on.draw_colored_polygon(tank, Color(YELLOW, .10))
			pen.path(tank, true)
			for s in [-1, 1]:
				pen.path([at + Vector2(s * 14, 52), at + Vector2(s * 19, 78), at + Vector2(s * 8, 78)])
			pen.flush(on, YELLOW, 1, 2.6)
		Stores.POD:
			pen.arc(at + Vector2(0, -38), 9, PI * .85, PI * 2.15, 14)
			pen.path([at + Vector2(-5, -32), at + Vector2(-5, 36), at + Vector2(5, 36), at + Vector2(5, -32)])
			pen.flush(on, LIME, 1, 2.6)
			say(on, pen, at + Vector2(-14, -36), "TP", 13, YELLOW, 1)
		Stores.HAMMER:
			pen.path([at + Vector2(-19, -34), at + Vector2(-10, -46), at + Vector2(10, -46), at + Vector2(19, -34), at + Vector2(19, 46), at + Vector2(-19, 46)], true)
			pen.flush(on, YELLOW, 1, 2.2)
			for spot: Vector2 in [Vector2(0, -16), Vector2(-11, 26), Vector2(11, 26)]:
				_round(on, pen, at + spot, 24, 4.4, 8, tone)
		Stores.MAGIC: _round(on, pen, at, 34, 3.2, 10, tone)
		Stores.MICA: _round(on, pen, at, 40, 3.4, 9, tone)
		Stores.METEOR: _round(on, pen, at, 46, 4.0, 9, tone, true)
		Stores.EXOCET: _round(on, pen, at, 58, 7.0, 17, tone)
		Stores.SCALP: _round(on, pen, at, 62, 9.0, 15, tone)
		Stores.GBU24: _round(on, pen, at, 54, 6.5, 16, tone)
		_: _round(on, pen, at, 42, 5.0, 12, tone)


# A missile or a bomb: half its length and width, how far the fins reach, and a red nose.
static func _round(on: Control, pen: Stroke, at: Vector2, long: float, wide: float, fins: float, tone: Color, inlets := false) -> void:
	pen.path([at + Vector2(-wide, long), at + Vector2(-wide, -long * .72), at + Vector2(0, -long), at + Vector2(wide, -long * .72), at + Vector2(wide, long)], true)
	for s in [-1, 1]:
		pen.path([at + Vector2(s * wide, long * .60), at + Vector2(s * fins, long * .80), at + Vector2(s * fins, long), at + Vector2(s * wide, long)])
		if inlets:
			pen.path([at + Vector2(s * wide, -long * .1), at + Vector2(s * (wide + 3.4), 0), at + Vector2(s * (wide + 3.4), long * .55)])
	pen.flush(on, tone, 1, 2.2)
	on.draw_colored_polygon([at + Vector2(-wide, -long * .70), at + Vector2(0, -long - 1), at + Vector2(wide, -long * .70)], ALARM)
