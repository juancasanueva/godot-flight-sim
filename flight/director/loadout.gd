extends RefCounted
## Cosmetic selection restored when the hangar opens. The preview and flight have separate meshes.

const Hud := preload("res://flight/hud.gd")
const Block52 := preload("res://flight/airframe/blk52.gd")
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
const TOMCAT_US := {
	"name": "Tomcat",
	"parts": ["BodyArt", "WingArt", "RailArt", "Tanks", "Sparrows"],
	"shortcuts": [KEY_B, KEY_W, KEY_R, KEY_K, KEY_S, KEY_0],
	"labels": ["Belly", "AIM-54", "Rails", "Tanks", "AIM-7", "Clean"],
	"headings": {0: "BELLY", 1: "WINGS", 2: "SHORT", 3: "FUEL", 4: "ALT WINGS", 5: "RESET"},
}
const US_TYPES := ["Falcon", "Hornet", "Eagle"]
const US := {
	"parts": preload("res://flight/airframe/us_wings.gd").PARTS,
	"shortcuts": [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D, KEY_0],
	"labels": ["AIM-9X", "AIM-120", "AIM-7", "AGM-88", "AGM-65", "GBU-24", "Clean"],
	"headings": {0: "OUTER", 2: "MIDDLE", 4: "INNER", 6: "RESET"},
}
const FALCON := {
	"name": "Falcon",
	"parts": US.parts + ["InnerTanks"],
	"shortcuts": [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D, KEY_K, KEY_0],
	"labels": ["AIM-9X", "AIM-120", "AIM-7", "AGM-88", "AGM-65", "GBU-24", "Tanks ×2", "Clean"],
	"headings": {0: "WINGTIPS", 2: "OUTER", 4: "MIDDLE", 6: "INNER / RESET"},
}
const BARAK_FULL := 0b1111
const BARAK := {
	"name": "Barak",
	"full": BARAK_FULL,
	"parts": ["BarakTip", "BarakOuter", "BarakTanks", "BarakCenter"],
	"shortcuts": [KEY_Q, KEY_W, KEY_K, KEY_C, KEY_0],
	"labels": ["AIM-9", "AIM-120", "Wings", "Center", "Clean"],
	"headings": {0: "WINGTIPS", 1: "OUTER", 2: "FUEL TANKS", 4: "RESET"},
}
const FLAGON_FULL := 0b11
const FLAGON := {
	"name": "Flagon",
	"full": FLAGON_FULL,
	"width": 140,
	"parts": ["FlagonMissiles", "FlagonGunPods"],
	"shortcuts": [KEY_Q, KEY_W, KEY_0],
	"labels": ["Missiles", "Gun pods", "Clean"],
	"headings": {0: "WINGS", 1: "BELLY", 2: "RESET"},
}
const KURNASS := {
	"name": "Kurnass",
	"full": 1, # Original GBU-15 pair; the outer pylons start empty.
	"width": 144,
	"parts": ["KurnassGBU15", "KurnassGBU24", "KurnassWalleye", "KurnassOuterWalleye"],
	"shortcuts": [KEY_Q, KEY_W, KEY_E, KEY_R, KEY_0],
	"labels": ["GBU-15", "GBU-24", "AGM-62A", "AGM-62A", "Clean"],
	"headings": {0: "INNER PAIR", 3: "OUTER PAIR", 4: "RESET"},
	"groups": [7, 7, 7, 8],
}
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const Pylons := preload("res://flight/director/warthog_panel.gd")
const Gripen := preload("res://flight/airframe/gripen_stores.gd")
const Typhoon := preload("res://flight/airframe/typhoon_stores.gd")
const Mirage := preload("res://flight/airframe/mirage_stores.gd")
const Rafale := preload("res://flight/airframe/rafale_stores.gd")
const Fishbed := preload("res://flight/airframe/fishbed_stores.gd")
const STATIONED := [Gripen, Typhoon, Mirage, Rafale, Fishbed] ## One store of its choice at every station.
const Stations := preload("res://flight/airframe/station_stores.gd")
const StationPanel := preload("res://flight/director/gripen_panel.gd")
const NATIVE := [BARAK, FLAGON, KURNASS]
var station := 0
const EAGLE := {
	"name": "EagleEX",
	"parts": preload("res://flight/airframe/us_wings.gd").EAGLE_PARTS,
	"shortcuts": [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D, KEY_C, KEY_R, KEY_0],
	"labels": ["AIM-9X", "AIM-120", "AIM-9X", "AIM-120", "AGM-65", "GBU-24", "AIM-7", "AGM-88", "Clean"],
	"headings": {0: "OUTER", 2: "MIDDLE", 4: "INNER", 8: "RESET"},
	"cells": [Vector2(0,0), Vector2(0,1), Vector2(1,0), Vector2(1,1),
		Vector2(2,0), Vector2(2,1), Vector2(2,2), Vector2(2,3), Vector2(3,0)],
	"groups": [3, 3, 12, 12, 240, 240, 240, 240],
}
const FLANKER := preload("res://flight/airframe/flanker_stores.gd").KIT
const FULCRUM := {
	"name": "Fulcrum",
	"parts": FLANKER.parts,
	"shortcuts": FLANKER.shortcuts,
	"labels": FLANKER.labels,
	"headings": EAGLE.headings,
	"cells": EAGLE.cells,
	"groups": EAGLE.groups,
}
const VIEW := 4
var kit := STRIKE
var masks := {"Strike": 0, "Tomcat": 0, "Flanker": 0, "Fulcrum": 0, "Falcon": 0, "Hornet": 0, "Eagle": 0}
var available := false
var selected: int:
	get: return masks.get(kit.name, kit.get("full", 0))
	set(value): masks[kit.name] = value


func _matches(jet: Node3D) -> bool:
	if kit.name == Warthog.KIT.name:
		return jet.has_node("WarthogBody")
	if kit.name == "EagleEX":
		return jet.has_node("EagleBody")
	if kit.name == "Falcon52":
		return jet.has_node("FalconBody") and jet.has_node("OuterAim9")
	return jet.has_node(kit.name + "Body") or (kit.name == "Falcon" and jet.has_node("jet"))


func _paired() -> bool:
	return kit.name == "Flanker" or kit.name in US_TYPES


func preview(jet: Node3D) -> void:
	var previous: String = kit.name
	# Earlier exports have no separate artwork. Keep their existing hangar.
	if jet.has_node("FlankerBody"):
		kit = FLANKER
	elif jet.has_node("FulcrumBody"):
		kit = FULCRUM
	elif jet.has_node("TomcatBody"):
		kit = TOMCAT_US if jet.has_node("Sparrows") else TOMCAT
	elif jet.has_node("StrikeBody"):
		kit = STRIKE
	elif jet.has_node("BarakBody"):
		kit = BARAK
	elif jet.has_node("FlagonBody"):
		kit = FLAGON
	elif jet.has_node("KurnassBody"):
		kit = KURNASS
	elif jet.has_node("GripenBody"):
		kit = Gripen.kit_for(jet)
		station %= kit.parts.size()
	elif jet.has_node("TyphoonBody"):
		kit = Typhoon.kit_for(jet)
	elif jet.has_node("MirageBody"):
		kit = Mirage.kit_for(jet)
		station %= kit.parts.size()
	elif jet.has_node("RafaleBody"):
		kit = Rafale.kit_for(jet)
		station %= kit.parts.size()
	elif jet.has_node("FishbedBody"):
		kit = Fishbed.kit_for(jet)
		station %= kit.parts.size()
	elif jet.has_node("WarthogBody"):
		kit = Warthog.KIT
		if masks.has(kit.name):
			selected = Warthog.compatible_mask(selected)
		else:
			selected = Warthog.from_legacy(masks.get("Warthog", 63))
	elif jet.has_node("FalconBody") and jet.has_node("OuterAim9"):
		kit = Block52.kit if jet.has_node("ASQ213") and jet.has_node("Sniper") else Block52.wing_kit
		if not masks.has(kit.name):
			selected = Block52.from_legacy(masks.Falcon)
	elif jet.has_node("FalconBody") and jet.has_node("InnerTanks"):
		kit = FALCON
	elif jet.has_node("EagleBody"):
		kit = EAGLE
		if not masks.has(kit.name):
			# Old middle stores moved to inner. Never displace an existing inner pair.
			var old: int = masks.Eagle
			selected = old & 0x33
			if not (old & 0x30):
				selected |= (old & 0x0c) << 4
	else:
		kit = US.duplicate()
		kit.name = "Hornet" if jet.has_node("HornetBody") else "Falcon"
		if kit.name == "Hornet":
			kit.headings = US.headings.duplicate()
			kit.headings[0] = "WINGTIP"
	if previous != kit.name and Typhoon.KIT.name in [previous, kit.name]:
		station = 0
	# Station defaults depend on installed artwork. Merely browsing the
	# hangar must not turn a partial set of assets into a saved selection.
	if kit in NATIVE and not masks.has(kit.name):
		selected = kit.full
	available = _matches(jet) and kit.parts.all(func(part): return jet.has_node(part))
	if available:
		apply(jet)


func apply(jet: Node3D) -> void:
	if not available or not _matches(jet):
		return
	if kit.has("options"):
		Stations.apply_mask(jet, kit, selected)
		return
	if kit.name == Warthog.KIT.name:
		Warthog.apply(jet, selected)
		return
	if kit.name == "EagleEX" and jet.has_node("EaglePylons"):
		jet.get_node("EaglePylons").visible = selected != 0
	for i in kit.parts.size():
		jet.get_node(kit.parts[i]).visible = bool(selected & (1 << i))


func toggle(index: int, jet: Node3D) -> void:
	if kit.has("options"):
		if index >= Stations.FIRST_PYLON and index < kit.slot_count:
			station = index - Stations.FIRST_PYLON
			return
		match index:
			Stations.CLEAN: selected = 0
			Stations.RESTORE: selected = kit.full
			Stations.PREVIOUS, Stations.NEXT:
				station = posmod(station + (1 if index == Stations.PREVIOUS else -1), kit.parts.size())
				return
			_:
				if index not in kit.options[station]:
					return
				var shift := station * 4
				selected = (selected & ~(15 << shift)) | (index << shift)
		apply(jet)
		return
	if kit.name == Warthog.KIT.name:
		if index >= Warthog.FIRST_PYLON:
			station = index - Warthog.FIRST_PYLON
			return
		match index:
			Warthog.CLEAN: selected = 0
			Warthog.RESTORE: selected = Warthog.from_legacy()
			Warthog.PREVIOUS, Warthog.NEXT:
				# Station numbers run right to left in the nose-on view.
				station = posmod(station + (1 if index == Warthog.PREVIOUS else -1), kit.parts.size())
				return
			_:
				if not Warthog.allows(station, index):
					return
				var shift := station * 3
				selected = (selected & ~(7 << shift)) | (index << shift)
		apply(jet)
		return
	if index == kit.parts.size():
		selected = 0
	else:
		if kit.has("groups"):
			selected &= ~kit.groups[index] | (1 << index)
		elif _paired() and (index ^ 1) < kit.parts.size():
			selected &= ~(1 << (index ^ 1))
		elif kit.name == "Tomcat" and index in [1, 4]:
			# Phoenix and Sparrow share the same two pylons.
			selected &= ~(1 << (4 if index == 1 else 1))
		selected ^= 1 << index
	apply(jet)


func button(size: Vector2) -> Rect2:
	return Rect2(floor(size.x * .5) - 96, 90, 192, 41)


func _span() -> int:
	if _paired() or kit.has("cells"):
		return kit.headings.size() * 168 - 16
	return (kit.get("width", 110) + 6) * kit.shortcuts.size() - 6 + 20 * (kit.headings.size() - 1)


func slot(size: Vector2, index: int) -> Rect2:
	if kit.has("options"):
		return StationPanel.slot(size, index, kit.options[station], kit.parts.size())
	if kit.name == Warthog.KIT.name:
		return Pylons.slot(size, index)
	var origin := floorf((size.x - _span()) * .5)
	if kit.has("cells"):
		var cell: Vector2 = kit.cells[index]
		return Rect2(origin + 168 * cell.x, size.y - 190 + 42 * cell.y, 152, 37)
	if _paired():
		return Rect2(origin + 168 * (index >> 1), size.y - 143 + 54 * (index % 2), 152, 48)
	var width: int = kit.get("width", 110)
	var x := origin + (width + 6) * index
	for boundary in kit.headings:
		if boundary > 0 and index >= boundary:
			x += 20
	return Rect2(x, size.y - 91, width, 50)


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
	if kit.has("options"):
		StationPanel.draw(ui, face, kit, selected, station)
		return
	if kit.name == Warthog.KIT.name:
		Pylons.draw(ui, face, selected, station)
		return

	var height := 216 if kit.has("cells") else (162 if _paired() else 110)
	var panel := Rect2(slot(ui.size, 0).position - Vector2(16, 44), Vector2(_span() + 32, height))
	ui.draw_rect(panel, Color("101b26f5"))
	ui.draw_rect(panel, Color("53616e"), false, 1)
	for i in kit.shortcuts.size():
		var rect := slot(ui.size, i)
		if kit.headings.has(i):
			ui.draw_string(face, rect.position + Vector2(0,-14), kit.headings[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Hud.GOLD)
		var active: bool = i < kit.parts.size() and bool(selected & (1 << i))
		var hover := rect.has_point(mouse)
		var ink := Hud.INK if active else Hud.CLOUD
		ui.draw_rect(rect, Hud.GOLD if active else Color("293c4b"))
		if hover:
			ui.draw_rect(rect, Color.WHITE, false, 2)
		var cap := Rect2(rect.position + Vector2(10, floorf(rect.size.y * .5) - 13), Vector2(26,26))
		ui.draw_rect(cap, Color("101b26"))
		ui.draw_string(face, cap.position + Vector2(0,19), OS.get_keycode_string(kit.shortcuts[i]),
			HORIZONTAL_ALIGNMENT_CENTER, 26, 15, Hud.CLOUD)
		ui.draw_string(face, cap.position + Vector2(33,20), kit.labels[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
