extends RefCounted
## Keep model-specific choices separate from global graphics and keyboard settings.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Loadout := preload("res://flight/director/loadout.gd")
var path := "user://bay-fleet.json"
var paints := {}
var artwork := 0
var startup_paint := 0

func restore(game: Node) -> void:
	startup_paint = game.effects.livery
	paints.clear()
	artwork = 0
	if not FileAccess.file_exists(path):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	for name in Aircraft.PATHS:
		var color = data.get(name)
		if color is float and color == floorf(color) and color >= 0 and color < game.effects.LIVERIES.size():
			paints[name] = int(color)
	var mask = data.get("artwork")
	if mask is float and mask == floorf(mask) and mask >= 0 and mask < (1 << Loadout.PARTS.size()):
		artwork = int(mask)
	game.settings.values[7] = paint_for(game.effects.trim.airframe, game.effects.livery)
	game.effects.set_livery(game.settings.values[7])


func paint_for(name: String, fallback: int) -> int:
	return paints.get(name, fallback)


func remember_paint(name: String, paint: int) -> bool:
	var next := paints.duplicate()
	# The older settings file contains only the last paint. Preserve the
	# launch aircraft even if the first customisation is on a different jet.
	if not next.has("Falcon"):
		next["Falcon"] = startup_paint
	next[name] = paint
	if not _save(next, artwork):
		return false
	paints = next
	return true


func remember_artwork(mask: int) -> bool:
	if mask == artwork:
		return true
	if not _save(paints, mask):
		return false
	artwork = mask
	return true


func _save(colors: Dictionary, mask: int) -> bool:
	var data := colors.duplicate()
	data["artwork"] = mask
	var file := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if not file:
		return false
	var ok := file.store_string(JSON.stringify(data))
	file.close()
	return ok and DirAccess.rename_absolute(path + ".tmp",path) == OK
