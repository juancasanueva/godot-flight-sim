extends RefCounted
## Keep model-specific choices separate from global graphics and keyboard settings.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Loadout := preload("res://flight/director/loadout.gd")
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
var path := "user://bay-fleet.json"
var paints := {}
var artwork := 0
var tomcat_artwork := 0
var flanker_artwork := 0
var fulcrum_artwork := 0
var us_artwork := {}
var startup_paint := 0

func restore(game: Node) -> void:
	startup_paint = game.effects.livery
	paints.clear()
	us_artwork.clear()
	artwork = 0
	tomcat_artwork = 0
	flanker_artwork = 0
	fulcrum_artwork = 0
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
	if data.get("tomcat_sparrows") is bool and data.tomcat_sparrows and not (tomcat_artwork & 2):
		tomcat_artwork |= 16
	var us = data.get("us_artwork")
	if us is Dictionary:
		var legacy = us.get("Warthog")
		if legacy is float and legacy == floorf(legacy) and legacy >= 0 and legacy < 64:
			us_artwork.Warthog = int(legacy)
		if Warthog.valid(us.get("WarthogStations")):
			us_artwork.WarthogStations = int(us.WarthogStations)
		if Loadout.Gripen.valid(us.get("Gripen")):
			us_artwork.Gripen = int(us.Gripen)
		if Loadout.Typhoon.valid(us.get("Typhoon")):
			us_artwork.Typhoon = int(us.Typhoon)
		# Only an explicit zero means Clean. Missing or invalid masks keep the native stores.
		for kit in Loadout.NATIVE:
			var raw = us.get(kit.name)
			var mask := _read_mask(raw, kit)
			if kit.has("groups") and not _valid_stations(mask, kit):
				continue
			if mask or (raw is float and raw == 0):
				us_artwork[kit.name] = mask
		for name in Loadout.US_TYPES:
			var mask := _read_pairs(us.get(name), Loadout.FALCON if name == "Falcon" else Loadout.US)
			if mask:
				us_artwork[name] = mask
		for kit in [Loadout.Block52.kit, Loadout.EAGLE]:
			if us.has(kit.name):
				var stores := _read_mask(us[kit.name], kit)
				if _valid_stations(stores, kit):
					us_artwork[kit.name] = stores
	flanker_artwork = _read_pairs(data.get("flanker_artwork"), Loadout.FLANKER)
	var fulcrum := _read_mask(data.get("fulcrum_artwork"), Loadout.FULCRUM)
	if _valid_stations(fulcrum, Loadout.FULCRUM):
		fulcrum_artwork = fulcrum
	game.settings.values[7] = paint_for(game.effects.trim.airframe, game.effects.livery)
	game.effects.set_livery(game.settings.values[7])


func _valid_stations(mask: int, kit: Dictionary) -> bool:
	for first in kit.headings:
		if first < kit.parts.size():
			var bits: int = mask & kit.groups[first]
			if bits & (bits - 1):
				return false
	return true


func _read_pairs(value: Variant, kit: Dictionary) -> int:
	# Reject a corrupt selection with two stores on the same pair of rails.
	var mask := _read_mask(value, kit)
	return 0 if mask & (mask >> 1) & 0x55 else mask


func _read_mask(mask: Variant, kit: Dictionary) -> int:
	if mask is float and mask == floorf(mask) and mask >= 0 and mask < (1 << kit.parts.size()):
		return int(mask)
	return 0


func loadout() -> Loadout:
	var kit := Loadout.new()
	kit.masks.Strike = artwork
	kit.masks.Tomcat = tomcat_artwork
	kit.masks.Flanker = flanker_artwork
	kit.masks.Fulcrum = fulcrum_artwork
	kit.masks.merge(us_artwork, true)
	return kit


func paint_for(name: String, fallback: int) -> int:
	return paints.get(name, fallback)


func remember_paint(name: String, paint: int) -> bool:
	var next := paints.duplicate()
	# The older settings file contains only the last paint. Preserve the
	# launch aircraft even if the first customisation is on a different jet.
	if not next.has("Falcon"):
		next["Falcon"] = startup_paint
	next[name] = paint
	if not _save(next, artwork, tomcat_artwork, flanker_artwork, fulcrum_artwork, us_artwork):
		return false
	paints = next
	return true


func remember_artwork(mask: int, tomcat := tomcat_artwork, flanker := flanker_artwork, selections := us_artwork) -> bool:
	var us := {}
	# Preserve the legacy selection. Only store a station override when it differs.
	if selections.has("Warthog"):
		us.Warthog = selections.Warthog
	if Warthog.valid(selections.get("WarthogStations")):
		if selections.WarthogStations != Warthog.from_legacy(us.get("Warthog", 63)):
			us.WarthogStations = selections.WarthogStations
	if Loadout.Gripen.valid(selections.get("Gripen")):
		us.Gripen = selections.Gripen
	if Loadout.Typhoon.valid(selections.get("Typhoon")):
		us.Typhoon = selections.Typhoon
	for kit in Loadout.NATIVE:
		if selections.get(kit.name, kit.full) != kit.full:
			us[kit.name] = selections[kit.name]
	for name in Loadout.US_TYPES:
		if selections.get(name, 0):
			us[name] = selections[name]
	# Explicit Clean must not bring back the old station selections.
	for name in ["Falcon52", "EagleEX"]:
		if selections.has(name):
			us[name] = selections[name]
	var fulcrum: int = selections.get("Fulcrum", fulcrum_artwork)
	if (us == us_artwork and mask == artwork and tomcat == tomcat_artwork
			and flanker == flanker_artwork and fulcrum == fulcrum_artwork):
		return true
	if not _save(paints, mask, tomcat, flanker, fulcrum, us):
		return false
	artwork = mask
	tomcat_artwork = tomcat
	flanker_artwork = flanker
	fulcrum_artwork = fulcrum
	us_artwork = us
	return true


func _save(colors: Dictionary, mask: int, tomcat: int, flanker: int, fulcrum: int, us: Dictionary) -> bool:
	var data := colors.duplicate()
	data["artwork"] = mask
	# Keep the original four-bit mask readable without the optional pack.
	if tomcat & 15:
		data["tomcat_artwork"] = tomcat & 15
	if tomcat & 16:
		data["tomcat_sparrows"] = true
	if not us.is_empty():
		data["us_artwork"] = us
	if flanker:
		data["flanker_artwork"] = flanker
	if fulcrum:
		data["fulcrum_artwork"] = fulcrum
	var file := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if not file:
		return false
	var ok := file.store_string(JSON.stringify(data))
	file.close()
	return ok and DirAccess.rename_absolute(path + ".tmp",path) == OK
