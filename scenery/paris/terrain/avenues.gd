extends SceneTree
## Pack the individually mapped trees of Paris by district, then fill the
## garden groves nobody maps one by one from crowns in the central photograph.
## Input is the CSV described in README.md: latitude, longitude, height,
## genus, species.

const Paris := preload("res://scenery/paris/geo.gd")
const River := preload("res://scenery/paris/terrain/river.gd")
const PACK := "res://scenery/paris/terrain/"
const SIDE := Paris.WIDTH / 4
const Groves := preload("res://scenery/paris/terrain/groves.gd")
const PITCH := 7.0 # Spacing of the crowns read from the photograph, metres.
const RASTER := 4.0
# Usual street height by genus, metres; and the crown: 0 plane, 1 lime, 2 column.
const GENERA := {
	"Platanus": [18.0, 0], "Aesculus": [14.5, 1], "Tilia": [13.0, 1], "Acer": [11.5, 1],
	"Styphnolobium": [13.0, 0], "Sophora": [13.0, 0], "Fraxinus": [13.0, 1], "Quercus": [14.0, 0],
	"Prunus": [6.5, 1], "Celtis": [12.0, 0], "Pyrus": [8.0, 2], "Betula": [11.0, 2],
	"Populus": [20.0, 2], "Pinus": [13.0, 0], "Robinia": [12.0, 0], "Ulmus": [14.0, 0],
	"Corylus": [11.0, 2], "Carpinus": [10.0, 2], "Paulownia": [10.0, 0], "Ailanthus": [14.0, 0],
	"Malus": [6.0, 1], "Magnolia": [7.0, 1], "Taxus": [6.0, 2], "Cedrus": [17.0, 0],
}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("Expected -- <trees.csv>")
		quit(2)
		return
	var river := River.new(load(PACK + "river.res").get_meta("fields"))
	var cells := {}
	var count := 0
	for line in FileAccess.get_file_as_string(args[0]).split("\n", false):
		var row := line.split(",")
		if row.size() < 5 or not row[0].is_valid_float() or not row[1].is_valid_float():
			continue
		var p := Paris.project(row[1].to_float(), row[0].to_float())
		var local := p - Paris.BOUNDS.position
		var key := Vector2i((local / SIDE).floor())
		if not Paris.BOUNDS.has_point(p) or river.depth(p) > -1.5:
			continue
		var kind: Array = GENERA.get(row[3], [10.5, 1])
		var height := row[2].to_float()
		var dice := hash(line)
		if height < 3.0 or height > 38.0:
			height = kind[0] * (0.84 + 0.32 * (dice & 255) / 255.0)
		local -= Vector2(key) * SIDE
		cells.get_or_add(key, []).append([dice, Vector4(local.x, local.y, height, kind[1])])
		count += 1
	print(count, " mapped trees")
	var photo := Image.new()
	photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "central.jpg"))
	var survey: Dictionary = load(PACK + "blocks.res").get_meta("cells").duplicate()
	survey.merge(load(PACK + "south.res").get_meta("cells"))
	for y in Groves.CORE.size.y:
		for x in Groves.CORE.size.x:
			var key := Groves.CORE.position + Vector2i(x, y)
			count += _groves(photo, Vector2i(x, y) * 1024, key, survey[key], river, cells.get_or_add(key, []))
	var trees := {}
	for key in cells:
		# A shuffled list lets the renderer thin distant avenues evenly.
		cells[key].sort_custom(func(a, b): return a[0] < b[0])
		var packed := PackedVector4Array()
		for entry in cells[key]:
			packed.append(entry[1])
		trees[key] = packed
	var pack := Resource.new()
	pack.set_meta("trees", trees)
	print(count, " trees in ", trees.size(), " districts")
	quit(ResourceSaver.save(pack, PACK + "avenues.res", ResourceSaver.FLAG_COMPRESS))


func _groves(photo: Image, corner: Vector2i, key: Vector2i, records: Array, river: River, trees: Array) -> int:
	var size := ceili(SIDE / RASTER)
	var used := PackedByteArray()
	used.resize(size * size)
	for entry in trees:
		_stamp(used, size, Vector2(entry[1].x, entry[1].y), 5.6)
	var roads: PackedVector2Array = records[1]
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		var radius := absf(roads[i].y)
		for j in range(i + 1, end):
			var steps := maxi(1, ceili(roads[j].distance_to(roads[j + 1]) / 3.0))
			for k in steps + 1:
				_stamp(used, size, roads[j].lerp(roads[j + 1], float(k) / steps), radius + 1.8)
		i = end + 1
	for shapes: PackedVector3Array in [records[0], records[4]]:
		i = 0
		while i < shapes.size():
			var count := int(shapes[i].x)
			var ring := PackedVector2Array()
			for j in count:
				ring.append(Vector2(shapes[i + 1 + j].x, shapes[i + 1 + j].y))
			_fill(used, size, ring)
			i += count + 1
	var added := 0
	var origin := Paris.BOUNDS.position + Vector2(key) * SIDE
	var across := int(SIDE / PITCH)
	for index in across * across:
		var dice := hash(Vector3i(key.x, key.y, index))
		var p := (Vector2(index % across, index / across) + Vector2(0.2, 0.2)
				+ Vector2(dice & 255, dice >> 8 & 255) / 425.0) * PITCH
		var at := Vector2i(p / RASTER)
		if used[at.y * size + at.x] or river.depth(origin + p) > -3.0:
			continue
		if not Groves._crown(photo, corner + Vector2i(p * (1024.0 / SIDE)), 4):
			continue
		var height := 10.5 + 5.0 * (dice >> 16 & 255) / 255.0
		trees.append([dice, Vector4(p.x, p.y, height, 0 if dice >> 24 & 7 < 2 else 1)])
		added += 1
	return added


static func _stamp(used: PackedByteArray, size: int, p: Vector2, radius: float) -> void:
	var first := ((p - Vector2.ONE * radius) / RASTER).floor().max(Vector2.ZERO)
	var last := ((p + Vector2.ONE * radius) / RASTER).ceil().min(Vector2.ONE * size)
	for y in range(int(first.y), int(last.y)):
		for x in range(int(first.x), int(last.x)):
			if p.distance_to((Vector2(x, y) + Vector2.ONE * 0.5) * RASTER) < radius:
				used[y * size + x] = 1


static func _fill(used: PackedByteArray, size: int, ring: PackedVector2Array) -> void:
	var box := Rect2(ring[0], Vector2.ZERO)
	for i in ring.size():
		box = box.expand(ring[i])
		var steps := maxi(1, ceili(ring[i - 1].distance_to(ring[i]) / 3.0))
		for k in steps:
			_stamp(used, size, ring[i - 1].lerp(ring[i], float(k) / steps), 3.4)
	if box.size.x < 8.0 or box.size.y < 8.0:
		return
	for y in range(int(box.position.y / RASTER), mini(size, ceili(box.end.y / RASTER))):
		for x in range(int(box.position.x / RASTER), mini(size, ceili(box.end.x / RASTER))):
			if Geometry2D.is_point_in_polygon((Vector2(x, y) + Vector2.ONE * 0.5) * RASTER, ring):
				used[y * size + x] = 1
