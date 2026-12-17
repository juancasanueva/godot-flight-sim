extends RefCounted
## Keep model-specific choices separate from global graphics and keyboard settings.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Loadout := preload("res://flight/director/loadout.gd")
var path := "user://bay-fleet.json"
var paints := {}
var artwork := 0
var tomcat_artwork := 0
var flanker_artwork := 0
var startup_paint := 0

func restore(game: Node) -> void:
	startup_paint = game.effects.livery
	paints.clear()
	artwork = 0
	tomcat_artwork = 0
	flanker_artwork = 0
	if not FileAccess.file_exists(path):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	for name in Aircraft.PATHS:
		var color = data.get(name)
		if color is float and color == floorf(color) and color >= 0 and color < game.effects.LIVERIES.size():
			paints[name] = int(color)
	artwork = _read_mask(data.get("artwork"), Loadout.STRIKE)
	tomcat_artwork = _read_mask(data.get("tomcat_artwork"), Loadout.TOMCAT)
	flanker_artwork = _read_mask(data.get("flanker_artwork"), Loadout.FLANKER)
	# Reject a corrupt selection with two stores on the same pair of rails.
	if flanker_artwork & (flanker_artwork >> 1) & 0x55:
		flanker_artwork = 0
	game.settings.values[7] = paint_for(game.effects.trim.airframe, game.effects.livery)
	game.effects.set_livery(game.settings.values[7])


func _read_mask(mask: Variant, kit: Dictionary) -> int:
	if mask is float and mask == floorf(mask) and mask >= 0 and mask < (1 << kit.parts.size()):
		return int(mask)
	return 0


func paint_for(name: String, fallback: int) -> int:
	return paints.get(name, fallback)


func remember_paint(name: String, paint: int) -> bool:
	var next := paints.duplicate()
	# The older settings file contains only the last paint. Preserve the
	# launch aircraft even if the first customisation is on a different jet.
	if not next.has("Falcon"):
		next["Falcon"] = startup_paint
	next[name] = paint
	if not _save(next, artwork, tomcat_artwork, flanker_artwork):
		return false
	paints = next
	return true


func remember_artwork(mask: int, tomcat := tomcat_artwork, flanker := flanker_artwork) -> bool:
	if mask == artwork and tomcat == tomcat_artwork and flanker == flanker_artwork:
		return true
	if not _save(paints, mask, tomcat, flanker):
		return false
	artwork = mask
	tomcat_artwork = tomcat
	flanker_artwork = flanker
	return true


func _save(colors: Dictionary, mask: int, tomcat: int, flanker: int) -> bool:
	var data := colors.duplicate()
	data["artwork"] = mask
	if tomcat:
		data["tomcat_artwork"] = tomcat
	if flanker:
		data["flanker_artwork"] = flanker
	var file := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if not file:
		return false
	var ok := file.store_string(JSON.stringify(data))
	file.close()
	return ok and DirAccess.rename_absolute(path + ".tmp",path) == OK
