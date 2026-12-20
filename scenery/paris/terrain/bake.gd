extends "res://scenery/nyc/terrain/bake.gd"
## Keep the gameplay water plane at zero, even on an inland river.

const Paris := preload("res://scenery/paris/geo.gd")
const Airports := preload("res://scenery/paris/airports/sites.gd")
const Reserves := preload("res://scenery/paris/landmarks/reserves.gd")


func _init() -> void:
	geo = Paris
	fields = Airports.fields()
	output = "res://scenery/paris/terrain/"


func _prepare() -> void:
	zones.append_array(Airports.approach_zones())


func _survey() -> Survey:
	var cutouts := [Reserves.NOTRE_DAME_FRONT, Reserves.SACRE_COEUR_BELFRY]
	var cell := Survey.new(Paris, Reserves.SITES + cutouts, Reserves.BRIDGES)
	# Fountains and hilltop ponds are not connected to the Seine. Cutting
	# them to river level would excavate Montmartre and the Louvre courtyard.
	cell.rivers_only = true
	return cell


func _grade(elevation: Image) -> void:
	var size := elevation.get_size()
	# Shift inland levels to the river datum, tapering to the unmodified
	# Terrarium datum over the last kilometre before the streaming boundary.
	for y in size.y:
		for x in size.x:
			var c := elevation.get_pixel(x, y)
			var h := c.r8 * 256 + c.g8
			if h < 256:
				continue
			var edge := mini(mini(x, y), mini(size.x - x - 1, size.y - y - 1))
			h = maxi(296, h - roundi(28 * 16 * smoothstep(0, 40, edge)))
			elevation.set_pixel(x, y, Color8(h >> 8, h & 255, 0, c.a8))
	# A pair of distance sweeps limits the slope away from each water
	# sample across tile boundaries. Keep the quays at most 4 m high.
	for direction in [1, -1]:
		for j in size.y:
			var y := j if direction == 1 else size.y - 1 - j
			for i in size.x:
				var x := i if direction == 1 else size.x - 1 - i
				var c := elevation.get_pixel(x, y)
				var h := c.r8 * 256 + c.g8
				if h <= 320:
					continue
				var a := elevation.get_pixel(x - direction if i else x, y)
				var b := elevation.get_pixel(x, y - direction if j else y)
				var cap := maxi(320, mini(a.r8 * 256 + a.g8, b.r8 * 256 + b.g8) + 80)
				if cap < h:
					elevation.set_pixel(x, y, Color8(cap >> 8, cap & 255, 0, c.a8))
	Airports.grade_approaches(elevation)


func _store(data: Dictionary, elevation: Image) -> int:
	# Two district packs stay below the individual file limit.
	var south := Resource.new()
	var cells_south := {}
	for key in data.keys():
		if key.y >= grid.y / 2:
			cells_south[key] = data[key]
			data.erase(key)
	south.set_meta("cells", cells_south)
	return super(data, elevation) | ResourceSaver.save(south, output + "south.res", ResourceSaver.FLAG_COMPRESS)
