extends RefCounted
## Cosmetic selection restored when the hangar opens. The preview and flight have separate meshes.

const Hud := preload("res://flight/hud.gd")
const PARTS := ["TankLeft", "TankCenter", "TankRight", "BodyArt", "WingArt", "PodArt"]
const KEYS := [KEY_L, KEY_C, KEY_R, KEY_B, KEY_W, KEY_P, KEY_0]
const LABELS := ["Left", "Center", "Right", "Body", "Wings", "Pods", "Clean"]
const HEADINGS := {0: "FUEL TANKS", 3: "WEAPONS", 5: "EXTRAS", 6: "RESET"}
const VIEW := 4
var available := false
var selected := 0


func preview(jet: Node3D) -> void:
	# Earlier exports have no separate artwork. Keep their existing hangar.
	available = jet.has_node("StrikeBody") and PARTS.all(func(part): return jet.has_node(part))
	if available:
		apply(jet)


func apply(jet: Node3D) -> void:
	if not available or not jet.has_node("StrikeBody"):
		return
	for i in PARTS.size():
		jet.get_node(PARTS[i]).visible = bool(selected & (1 << i))


func toggle(index: int, jet: Node3D) -> void:
	selected = 0 if index == PARTS.size() else selected ^ (1 << index)
	apply(jet)


func button(size: Vector2) -> Rect2:
	return Rect2(floor(size.x * .5) - 96, 90, 192, 41)


func slot(size: Vector2, index: int) -> Rect2:
	var group := int(index >= 3) + int(index >= 5) + int(index == 6)
	return Rect2(floor(size.x * .5) - 434 + 116 * index + group * 20, size.y - 91, 110, 50)


func draw(ui: Control, face: Font, open: bool) -> void:
	var mouse := ui.get_local_mouse_position()
	var tab := button(ui.size)
	var accent := Hud.GOLD if open or tab.has_point(mouse) else Hud.CLOUD
	ui.draw_rect(tab, Color("101b26ed"))
	ui.draw_rect(tab, accent, false, 1)
	var title := "5    Close loadout" if open else "5    Loadout"
	ui.draw_string(face, tab.position + Vector2(0,27), title, HORIZONTAL_ALIGNMENT_CENTER, tab.size.x, 18, accent)
	if not open:
		return

	var panel := Rect2(slot(ui.size, 0).position - Vector2(16, 44), Vector2(898, 110))
	ui.draw_rect(panel, Color("101b26f5"))
	ui.draw_rect(panel, Color("53616e"), false, 1)
	for i in KEYS.size():
		var rect := slot(ui.size, i)
		if HEADINGS.has(i):
			ui.draw_string(face, rect.position + Vector2(0,-14), HEADINGS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Hud.GOLD)
		var active := bool(selected & (1 << i))
		var hover := rect.has_point(mouse)
		var ink := Hud.INK if active else Hud.CLOUD
		ui.draw_rect(rect, Hud.GOLD if active else Color("293c4b"))
		if hover:
			ui.draw_rect(rect, Color.WHITE, false, 2)
		var cap := Rect2(rect.position + Vector2(10,12), Vector2(26,26))
		ui.draw_rect(cap, Color("101b26"))
		ui.draw_string(face, cap.position + Vector2(0,19), OS.get_keycode_string(KEYS[i]),
			HORIZONTAL_ALIGNMENT_CENTER, 26, 15, Hud.CLOUD)
		ui.draw_string(face, rect.position + Vector2(43,32), LABELS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
