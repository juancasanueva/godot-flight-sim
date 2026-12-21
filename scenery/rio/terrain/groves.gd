extends SceneTree
## Bake Rio's coastal clearances and extra crowns from the shipped survey.
const Geo := preload("res://scenery/rio/geo.gd")
const Canopy := preload("res://scenery/world/canopy.gd")
const Relief := preload("res://scenery/rio/terrain/relief.gd")
const PACK := "res://scenery/rio/terrain/"
const SIDE := Geo.WIDTH / 4.0
const EDGE := Geo.TILES.size.x * 256
enum Zone { INLAND, COAST, WATERLINE }


func _initialize() -> void:
	var photo := Image.new()
	if photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "region.jpg")) != OK \
			or photo.get_size() != Geo.TILES.size * 1024:
		push_error("Expected the original Rio Sentinel-2 mosaic")
		quit(1)
		return
	var survey := load(PACK + "blocks.res")
	var cells: Dictionary = survey.get_meta("cells")
	var coast := _shoreline(survey.get_meta("terrain"))
	var grid := Canopy.new(SIDE)
	var pixels := PackedVector2Array()
	for i in grid._mask.size():
		pixels.append((grid._point(i) * (256.0 / SIDE)).floor())
	var relief := Relief.new(Image.create_from_data(EDGE, EDGE, false, Image.FORMAT_RGBA8,
			survey.get_meta("terrain")), survey.get_meta("peaks"))
	var patches := {}
	for key: Vector2i in cells:
		var mask: PackedByteArray = cells[key][2]
		var clear := PackedInt32Array()
		var plant := PackedInt32Array()
		for i in mask.size():
			if mask[i] == Canopy.Cover.BLOCKED:
				continue
			if _sheer(relief, Geo.BOUNDS.position + Vector2(key) * SIDE + grid._point(i)):
				clear.append(i)
				continue
			var p := key * 256 + Vector2i(pixels[i])
			var c := photo.get_pixelv(p)
			var shore := coast[(p.y >> 2) * EDGE + (p.x >> 2)]
			if shore != Zone.INLAND and _beach(photo, p, c, shore):
				clear.append(i)
			elif mask[i] < Canopy.Cover.WOOD and _foliage(photo, p, c):
				plant.append(i)
		if not clear.is_empty() or not plant.is_empty():
			patches[key] = [clear, plant]
	var data := Resource.new()
	data.set_meta("patches", patches)
	quit(ResourceSaver.save(data, PACK + "groves.res", ResourceSaver.FLAG_COMPRESS))


# Nothing taller than a bromeliad holds on to the granite walls.
func _sheer(relief: Relief, p: Vector2) -> bool:
	const REACH := 7.0
	return Vector2(relief.sample(p.x + REACH, p.y) - relief.sample(p.x - REACH, p.y),
			relief.sample(p.x, p.y + REACH) - relief.sample(p.x, p.y - REACH)).length() > REACH * 2.3


# The high byte of (metres + 16) * 16 is zero underwater. Only dilate
# boundary samples. Two DEM cells cover wet sand, eight include wide beaches.
func _shoreline(terrain: PackedByteArray) -> PackedByteArray:
	var shore := PackedByteArray()
	shore.resize(EDGE * EDGE)
	for i in shore.size():
		if terrain[i * 4] >= 1:
			continue
		shore[i] = Zone.WATERLINE
		var x := i % EDGE
		var y := i / EDGE
		if not ((x > 0 and terrain[(i - 1) * 4]) or (x + 1 < EDGE and terrain[(i + 1) * 4]) \
				or (y > 0 and terrain[(i - EDGE) * 4]) or (y + 1 < EDGE and terrain[(i + EDGE) * 4])):
			continue
		for row in range(maxi(0, y - 8), mini(EDGE, y + 9)):
			for col in range(maxi(0, x - 8), mini(EDGE, x + 9)):
				var j := row * EDGE + col
				var distance := maxi(absi(row - y), absi(col - x))
				shore[j] = maxi(shore[j], Zone.WATERLINE if distance <= 2 else Zone.COAST)
	return shore


func _beach(photo: Image, p: Vector2i, c: Color, shore: int) -> bool:
	# Leave the wet margin bare even in shade; protect green waterfront parks.
	if shore == Zone.WATERLINE and not green(c):
		return true
	if c.r8 > 136 and c.g8 > 119 and c.b8 > 86:
		return true
	if shore == Zone.COAST and green(c):
		return false
	# Allow one photo pixel for crowns and mixed promenade/sand pixels.
	for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		var near := photo.get_pixelv((p + d).clamp(Vector2i.ZERO, photo.get_size() - Vector2i.ONE))
		if near.r8 > 178 and near.g8 > 158 and near.b8 > 120:
			return true
	return false


static func green(c: Color) -> bool:
	return c.g8 >= c.r8 + 2 and c.g8 >= c.b8 + 5 and c.g8 < 155


func _foliage(photo: Image, p: Vector2i, c: Color) -> bool:
	if green(c):
		return true
	if c.g8 > 120 or c.r8 > c.g8 + 6 or c.b8 > c.g8 + 2:
		return false
	var votes := 0
	for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if green(photo.get_pixelv((p + d).clamp(Vector2i.ZERO, photo.get_size() - Vector2i.ONE))):
			votes += 1
	return votes >= 2
