extends RefCounted
## The hangar loadout camera faces the nose, so the pilot's right is screen left.

const Hud := preload("res://flight/hud.gd")
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const KIT := Warthog.KIT
const WIDTH := 1096


static func slot(size: Vector2, index: int) -> Rect2:
	var origin := Vector2(floorf((size.x - WIDTH) / 2), size.y - 227)
	if index < Warthog.PREVIOUS:
		return Rect2(origin + Vector2(136 * index + (8 if index >= Warthog.CLEAN else 0), 57), Vector2(130, 39))
	if index < Warthog.FIRST_PYLON:
		return Rect2(origin + Vector2(0 if index == Warthog.PREVIOUS else WIDTH - 38, 0), Vector2(38, 47))
	var column: int = KIT.parts.size() - 1 - (index - Warthog.FIRST_PYLON)
	var gap := 0 if column < 4 else (10 if column < 7 else 20)
	return Rect2(origin + Vector2(51 + 89 * column + gap, 0), Vector2(84, 47))


static func _label(ui: Control, face: Font, rect: Rect2, y: int, text: String, font_size: int, ink: Color) -> void:
	ui.draw_string(face, rect.position + Vector2(0, y), text, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, font_size, ink)


static func draw(ui: Control, face: Font, mask: int, station: int) -> void:
	var mouse := ui.get_local_mouse_position()
	var origin := slot(ui.size, Warthog.PREVIOUS).position
	var panel := Rect2(origin - Vector2(14, 35), Vector2(WIDTH + 28, 145))
	ui.draw_rect(panel, Color("101b26f5"))
	ui.draw_rect(panel, Color("53616e"), false, 1)
	ui.draw_string(face, origin + Vector2(0, -12), "A-10   /   PYLON %02d" % (station + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Hud.GOLD)
	var hint := "Pylons 1 and 11: AIM-9 pairs only     /     Pylons 2–10: ground stores only"
	ui.draw_string(face, origin + Vector2(0, -12), hint, HORIZONTAL_ALIGNMENT_RIGHT, WIDTH, 15, Hud.CLOUD)
	for i in KIT.slot_count:
		var rect := slot(ui.size, i)
		if i < Warthog.CLEAN and not Warthog.allows(station, i):
			ui.draw_rect(rect, Color("192936"))
			_label(ui, face, rect, 25, KIT.labels[i], 16, Color("8594a0"))
			continue
		var pylon: int = i - Warthog.FIRST_PYLON
		var active := pylon == station or i == Warthog.choice(mask, station)
		var ink := Hud.INK if active else Hud.CLOUD
		ui.draw_rect(rect, Hud.GOLD if active else Color("293c4b"))
		if rect.has_point(mouse):
			ui.draw_rect(rect, Color.WHITE, false, 2)
		if pylon >= 0:
			var code := Warthog.choice(mask, pylon)
			var side := "LEFT" if pylon < 4 else ("RIGHT" if pylon > 6 else "BODY")
			_label(ui, face, rect, 17, "%s  %02d" % [side, pylon + 1], 12, ink if active else Hud.GOLD)
			_label(ui, face, rect, 38, _store(code, pylon), 16, ink)
		elif i < KIT.labels.size():
			var cap := Rect2(rect.position + Vector2(7, 7), Vector2(25, 25))
			ui.draw_rect(cap, Color("101b26"))
			_label(ui, face, cap, 18, OS.get_keycode_string(KIT.shortcuts[i]), 15, Hud.CLOUD)
			_label(ui, face, rect.grow_side(SIDE_LEFT, -33), 25, _store(i, station), 16, ink)
		else:
			_label(ui, face, rect, 31, "‹" if i == Warthog.PREVIOUS else "›", 28, ink)


static func _store(code: int, station: int) -> String:
	if code == Warthog.SIDEWINDER and station in [0, 10]:
		return "AIM-9 ×2"
	return KIT.labels[code]
