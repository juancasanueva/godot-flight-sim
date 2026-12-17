extends RefCounted
## Cosmetic selection restored when the hangar opens. The preview and flight have separate meshes.

const Hud := preload("res://flight/hud.gd")
# Part order defines the saved mask for each aircraft. Clean has no bit.
const STRIKE := {
	"name": "Strike",
	"parts": ["TankLeft", "TankCenter", "TankRight", "BodyArt", "WingArt", "PodArt"],
	"shortcuts": [KEY_L, KEY_C, KEY_R, KEY_B, KEY_W, KEY_P, KEY_0],
	"labels": ["Left", "Center", "Right", "Body", "Wings", "Pods", "Clean"],
	"headings": {0: "FUEL TANKS", 3: "WEAPONS", 5: "EXTRAS", 6: "RESET"},
}
const TOMCAT := {
	"name": "Tomcat",
	"parts": ["BodyArt", "WingArt", "RailArt", "Tanks"],
	"shortcuts": [KEY_B, KEY_W, KEY_R, KEY_K, KEY_0],
	"labels": ["Belly", "Wings", "Rails", "Tanks", "Clean"],
	"headings": {0: "LONG MISSILES", 2: "SHORT", 3: "FUEL", 4: "RESET"},
}
const FLANKER := preload("res://flight/airframe/flanker_stores.gd").KIT
const VIEW := 4
var kit := STRIKE
var masks := {"Strike": 0, "Tomcat": 0, "Flanker": 0}
var available := false
var selected: int:
	get: return masks[kit.name]
	set(value): masks[kit.name] = value


func preview(jet: Node3D) -> void:
	# Earlier exports have no separate artwork. Keep their existing hangar.
	if jet.has_node("FlankerBody"):
		kit = FLANKER
	elif jet.has_node("TomcatBody"):
		kit = TOMCAT
	else:
		kit = STRIKE
	available = jet.has_node(kit.name + "Body") and kit.parts.all(func(part): return jet.has_node(part))
	if available:
		apply(jet)


func apply(jet: Node3D) -> void:
	if not available or not jet.has_node(kit.name + "Body"):
		return
	for i in kit.parts.size():
		jet.get_node(kit.parts[i]).visible = bool(selected & (1 << i))


func toggle(index: int, jet: Node3D) -> void:
	if index == kit.parts.size():
		selected = 0
	else:
		if kit.name == "Flanker":
			selected &= ~(1 << (index ^ 1))
		selected ^= 1 << index
	apply(jet)


func button(size: Vector2) -> Rect2:
	return Rect2(floor(size.x * .5) - 96, 90, 192, 41)


func _span() -> int:
	if kit.name == "Flanker":
		return 5 * 168 - 16
	return 116 * kit.shortcuts.size() - 6 + 20 * (kit.headings.size() - 1)


func slot(size: Vector2, index: int) -> Rect2:
	var origin := floorf((size.x - _span()) * .5)
	if kit.name == "Flanker":
		return Rect2(origin + 168 * (index >> 1), size.y - 143 + 54 * (index % 2), 152, 48)
	var x := origin + 116 * index
	for boundary in kit.headings:
		if boundary > 0 and index >= boundary:
			x += 20
	return Rect2(x, size.y - 91, 110, 50)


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

	var panel := Rect2(slot(ui.size, 0).position - Vector2(16, 44), Vector2(_span() + 32, 162 if kit.name == "Flanker" else 110))
	ui.draw_rect(panel, Color("101b26f5"))
	ui.draw_rect(panel, Color("53616e"), false, 1)
	for i in kit.shortcuts.size():
		var rect := slot(ui.size, i)
		if kit.headings.has(i):
			ui.draw_string(face, rect.position + Vector2(0,-14), kit.headings[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Hud.GOLD)
		var active := bool(selected & (1 << i))
		var hover := rect.has_point(mouse)
		var ink := Hud.INK if active else Hud.CLOUD
		ui.draw_rect(rect, Hud.GOLD if active else Color("293c4b"))
		if hover:
			ui.draw_rect(rect, Color.WHITE, false, 2)
		var cap := Rect2(rect.position + Vector2(10,12), Vector2(26,26))
		ui.draw_rect(cap, Color("101b26"))
		ui.draw_string(face, cap.position + Vector2(0,19), OS.get_keycode_string(kit.shortcuts[i]),
			HORIZONTAL_ALIGNMENT_CENTER, 26, 15, Hud.CLOUD)
		ui.draw_string(face, rect.position + Vector2(43,32), kit.labels[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
