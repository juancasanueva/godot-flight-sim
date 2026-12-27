extends VBoxContainer
## Who fights: airfields, squadrons, battalions and batteries. Ours in full; theirs as
## far as somebody has seen them, with the age of the news.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Sheet := preload("res://flight/campaign/screen/sheet.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")

signal pointed(at: Vector2)

var war: War
var side := Theatre.BLUE
var sides := {}
var words := Control.new()
var list := List.new()
var _note := ""
var _was := []


class List extends Sheet:
	const EDGES := [48.0, .36, .51, .71, .87] # The first in units, the others as shares of the width.


	func _tall(row: Variant) -> float:
		return 42.0 if row.has("head") else 34.0


	func _live(i: int, _at: Vector2) -> bool:
		return rows[i].get("at", Vector2.INF) != Vector2.INF


	func _paint(i: int, r: Rect2) -> void:
		var row: Dictionary = rows[i]
		var x := EDGES.map(func(e): return e if e > 1 else e * r.size.x)
		var y := r.position.y + 23
		if row.has("head"):
			Look.write(sheet, Vector2(12, y + 8), row.head, 20, Look.WHITE, Look.BOLD)
			for k in row.titles.size():
				Look.write(sheet, Vector2(x[k + 1], y + 8), row.titles[k], 17, Look.MUTED)
			sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Look.LINE)
			return
		if i == over and _live(i, spot):
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Color(Look.LINE, .6))
		var at := Vector2(24, r.get_center().y)
		var color: Color = Look.SIDES[row.side]
		match row.sign:
			"field": Symbols.place(sheet, at, Theatre.Kind.AIRFIELD, color, [.6], row.open)
			"jet": Symbols.plane(sheet, at, 0, Look.AMBER if row.own else color, 1.25)
			_:
				sheet.draw_set_transform(at, 0, Vector2.ONE * .86)
				sheet.draw_colored_polygon(Symbols.frame(row.side), color)
				Symbols.glyph(sheet, Vector2.ZERO, row.side, row.sign, Look.INK)
				sheet.draw_set_transform(Vector2.ZERO)
		Look.write(sheet, Vector2(x[0], y), row.name, 19, Look.AMBER if row.get("own") else Look.WHITE, Look.BOLD, x[1] - x[0] - 8)
		for k in row.cells.size():
			var cell: Variant = row.cells[k]
			var left: float = x[k + 1]
			var room: float = (x[k + 2] if k + 2 < x.size() else r.size.x) - left - 10
			if cell is Array: # A share as a bar, and in words.
				var full := minf(60, room * .5)
				sheet.draw_rect(Rect2(left, r.get_center().y - 2.5, full, 5), Look.LINE)
				sheet.draw_rect(Rect2(left, r.get_center().y - 2.5, full * clampf(cell[0], 0, 1), 5), color if cell[0] > .5 else Look.AMBER)
				Look.write(sheet, Vector2(left + full + 9, y), cell[1], 16, Look.SOFT, Look.MONO, room - full - 9)
			else:
				Look.write(sheet, Vector2(left, y), cell, 18, Look.SOFT, Look.TEXT, room)


func _init() -> void:
	add_theme_constant_override("separation", 0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	add_child(row)
	var group := ButtonGroup.new()
	for i in 2:
		var button := Look.button(["Our forces", "The enemy"][i], "Speed", true)
		button.custom_minimum_size.y = 36
		button.button_group = group
		button.pressed.connect(func():
			side = i
			list.scroll_vertical = 0
			refresh())
		sides[i] = button
		row.add_child(button)
	sides[0].set_pressed_no_signal(true)
	words.size_flags_horizontal = SIZE_EXPAND_FILL
	words.draw.connect(func(): Look.write(words, Vector2(10, 24), _note, 18, Look.MUTED, Look.TEXT, words.size.x - 12))
	row.add_child(words)
	add_child(list)
	list.pressed.connect(func(i, _at):
		if list.rows[i].get("at", Vector2.INF) != Vector2.INF:
			pointed.emit(list.rows[i].at))


func show_war(new: War) -> void:
	war = new
	_was = []
	refresh()


func refresh() -> void:
	if war == null:
		return
	var rows := _ours() if side == Theatre.BLUE else _theirs()
	if rows == _was:
		return
	_was = rows
	list.fill(rows)
	words.queue_redraw()


func _ours() -> Array:
	var rows := [{"head": "Airfields", "titles": ["Runways", "Aircraft", "Buildings", ""]}]
	for i in war.airfields(Theatre.BLUE):
		var field := Facts.airfield(war, i)
		var here := war.squadrons.filter(func(s): return s.base == i)
		var jets: int = here.reduce(func(n, s): return n + s.ready + s.resting.size(), 0)
		rows.append({"sign": "field", "side": 0, "open": field.open, "name": Theatre.PLACES[i].title, "at": Theatre.PLACES[i].at,
			"cells": [[field.runway, "open" if field.open else "closed"], Facts.many(jets, "aircraft", "aircraft"), [Facts.stands(war, i), "%d%%" % roundi(Facts.stands(war, i) * 100)]]})
	rows.append({"head": "Squadrons", "titles": ["Aircraft", "Base", "Ready", "Sorties"]})
	for squadron: Pieces.Squadron in war.squadrons:
		if squadron.side == Theatre.BLUE:
			rows.append({"sign": "jet", "side": 0, "own": squadron.own, "name": squadron.title, "at": war.base_at(squadron.base, 0), "cells": [
				Roster.label(squadron.type), Facts.base(war, squadron.base), [float(squadron.ready) / maxi(1, squadron.full), "%d/%d" % [squadron.ready, squadron.full]],
				"%d, %d lost" % [squadron.sorties, squadron.lost]]})
	_units(rows, Theatre.BLUE)
	_note = "%s of %d places held. Supply %d%%." % [war.held(0), Theatre.PLACES.size(), roundi(minf(1, war.supply[0]) * 100)]
	return rows


func _theirs() -> Array:
	var rows := [{"head": "Airfields", "titles": ["Runways", "Buildings", "Pictures", ""]}]
	for i in war.airfields(Theatre.RED):
		var field := Facts.airfield(war, i)
		rows.append({"sign": "field", "side": 1, "open": field.open, "name": Theatre.PLACES[i].title, "at": Theatre.PLACES[i].at, "cells": [
			[field.runway, "open" if field.open else "closed"], [Facts.stands(war, i), "%d%%" % roundi(Facts.stands(war, i) * 100)], Facts.ago(field.ago)]})
	var count := _units(rows, Theatre.RED)
	_note = "Only what somebody has seen: %s and %s." % [Facts.many(count[0], "battalion"), Facts.many(count[1], "battery", "batteries")]
	return rows


func _units(rows: Array, who: int) -> Array[int]:
	var all := Facts.units(war).filter(func(u): return u.side == who)
	var count: Array[int] = [0, 0]
	for batteries in [false, true]:
		var list_ := all.filter(func(u): return u.battery == batteries)
		count[int(batteries)] = list_.size()
		if list_.is_empty():
			continue
		rows.append({"head": "Air defences" if batteries else "Ground units",
			"titles": ["Kind", "What it does", "Vehicles", "" if who == Theatre.BLUE else "Seen"]})
		for unit in list_:
			var cells := [Facts.kind_title(unit.kind), Facts.doing(war, unit), [unit.strength, "%d/%d" % [unit.count, unit.full]] if unit.count >= 0 else "Unknown"]
			if who == Theatre.RED:
				cells.append(Facts.ago(unit.ago))
			rows.append({"sign": unit.kind, "side": who, "name": unit.title, "at": unit.at, "cells": cells})
	return count
