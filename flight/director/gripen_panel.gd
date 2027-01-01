extends RefCounted
## Match the nose-on view: the pilot's left wing is on screen right.

const Hud := preload("res://flight/hud.gd")
const Stores := preload("res://flight/airframe/station_stores.gd")
const WIDTH := 1096


static func slot(size: Vector2, index: int, options: Array, count: int) -> Rect2:
	var rect := _cell(index, options, count)
	if not rect.has_area():
		return rect
	var width := minf(WIDTH, size.x - 32)
	rect.position.x = floorf((size.x - width) / 2 + rect.position.x * width / WIDTH)
	rect.position.y += size.y - 269
	rect.size.x = floorf(rect.size.x * width / WIDTH)
	return rect


static func _cell(index: int, options: Array, count: int) -> Rect2:
	if index >= Stores.FIRST_PYLON:
		var column := count - 1 - (index - Stores.FIRST_PYLON)
		var pitch := 1008.0 / count
		return Rect2(47 + pitch * column, 0, pitch - 6, 47)
	if index >= Stores.PREVIOUS:
		return Rect2(0 if index == Stores.PREVIOUS else WIDTH - 38, 0, 38, 47)
	if index >= Stores.CLEAN:
		return Rect2(924, 57 + 45 * (index - Stores.CLEAN), 172, 39)
	var item := options.find(index)
	if item < 0:
		return Rect2()
	return Rect2(183 * (item % 5), 57 + 45 * floori(item / 5.0), 177, 39)


## What a store is called: one jet has more of them than places, and uses some twice.
static func _name(kit: Dictionary, station: int, code: int) -> String:
	return kit.names[station].get(code, kit.labels[code]) if kit.has("names") else kit.labels[code]


static func _label(ui: Control, face: Font, rect: Rect2, y: int, text: String, px: int, ink: Color) -> void:
	ui.draw_string(face, rect.position + Vector2(0, y), text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, px, ink)


static func draw(ui: Control, face: Font, kit: Dictionary, mask: int, station: int) -> void:
	var mouse := ui.get_local_mouse_position()
	var options: Array = kit.options[station]
	var origin := slot(ui.size, Stores.PREVIOUS, options, kit.parts.size()).position
	var width := minf(WIDTH, ui.size.x - 32)
	var panel := Rect2(origin - Vector2(14, 35), Vector2(width + 28, 190))
	ui.draw_rect(panel, Color("101b26f5"))
	ui.draw_rect(panel, Color("53616e"), false, 1)
	ui.draw_string(face, origin + Vector2(0, -12), kit.name.to_upper() + "   /   " + kit.stations[station],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Hud.GOLD)
	var hint: String = "[  ]   Select station     /     " + kit.hint
	ui.draw_string(face, origin + Vector2(0, -12), hint, HORIZONTAL_ALIGNMENT_RIGHT, width, 15, Hud.CLOUD)
	for i in kit.slot_count:
		var rect := slot(ui.size, i, options, kit.parts.size())
		if not rect.has_area():
			continue
		var pylon: int = i - Stores.FIRST_PYLON
		var active: bool = pylon == station or i == Stores.choice(mask, station)
		var ink := Hud.INK if active else Hud.CLOUD
		ui.draw_rect(rect, Hud.GOLD if active else Color("293c4b"))
		if rect.has_point(mouse):
			ui.draw_rect(rect, Color.WHITE, false, 2)
		if pylon >= 0:
			var code := Stores.choice(mask, pylon)
			var label: String = _name(kit, pylon, code) if code in kit.options[pylon] else "Unavailable"
			var compact := rect.size.x < 80
			var title: String = str(pylon + 1) if compact else kit.stations[pylon]
			if compact and label == "Unavailable":
				label = "N/A"
			_label(ui, face, rect, 17, title, 12, ink if active else Hud.GOLD)
			_label(ui, face, rect, 38, label, clampi(int(rect.size.x / 6), 11, 16), ink)
		elif i < kit.labels.size():
			var cap := Rect2(rect.position + Vector2(7, 7), Vector2(25, 25))
			ui.draw_rect(cap, Color("101b26"))
			_label(ui, face, cap, 18, OS.get_keycode_string(kit.shortcuts[i]), 15, Hud.CLOUD)
			_label(ui, face, rect.grow_side(SIDE_LEFT, -33), 25, _name(kit, station, i), 16, ink)
		else:
			_label(ui, face, rect, 31, "‹" if i == Stores.PREVIOUS else "›", 28, ink)
