extends SceneTree
## Inspect final tree transforms on every Rio tile using the full-resolution photo.
const Rio := preload("res://scenery/rio/terrain/city.gd")
const Sites := preload("res://scenery/rio/airports/sites.gd")
const Geo := preload("res://scenery/rio/geo.gd")
const DefaultCity := preload("res://scenery/nyc/terrain/city.gd")
const Canopy := preload("res://scenery/world/canopy.gd")
const PACK := "res://scenery/rio/terrain/"
var photo := Image.new()
var bright := 0
var beach_cells := {}
var mountains := 0
var low_parks := 0
var total := 0
var max_trees := 0
var excluded := 0
var changed := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var city := Rio.new()
	city.fields = Sites.fields()
	var source := load(PACK + "blocks.res")
	var original: Dictionary = source.get_meta("cells")
	var before := hash(original)
	root.add_child(city)
	var status := photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "region.jpg"))
	if status != OK or hash(original) != before:
		quit(1)
		return
	for key: Vector2i in city._survey:
		var records: Array = city._survey[key]
		var mask: PackedByteArray = original[key][2]
		# Use districts with dense building geometry to separate city parks from open land.
		var urban: bool = records[0].size() >= 500
		for index in mask.size():
			if mask[index] == Canopy.Cover.BLOCKED:
				excluded += 1
				if records[2][index] != Canopy.Cover.BLOCKED:
					changed += 1
		var block := city._new_block(key)
		block.build_tile([PackedVector3Array(), PackedVector2Array(), records[2], records[3]], city._heights)
		if block.stands:
			var start := total
			for species in block.stands:
				_inspect(key, species, mask, city._heights.image, urban)
			max_trees = maxi(max_trees, total - start)
	var control := _control(city)
	print("cells=", city._survey.size(), " excluded=", excluded, " changed=", changed)
	print("trees=", total, " max=", max_trees, " low_parks=", low_parks, " mountains=", mountains)
	print("bright=", bright, " beach_cells=", beach_cells.size())
	var city_count := city._survey.size()
	city.free()
	# Compare against the original survey counts for the same mapped parks and high terrain.
	var ok := control and changed == 0 and bright == 0 and max_trees > 12000
	ok = ok and city_count == 576 and mountains > 295245 and low_parks > 66002
	quit(int(not ok))


func _control(city: Rio) -> bool:
	# Use Rio's saturated forest fixture, not another city's geography.
	var ordinary := DefaultCity.new(Geo, PACK, "region.jpg")
	var key := Vector2i(1, 1)
	var mask := PackedByteArray()
	mask.resize(128 * 128)
	mask.fill(Canopy.Cover.WOOD)
	var preview := Image.create_empty(8, 8, false, Image.FORMAT_RGB8)
	preview.fill(Color.FOREST_GREEN)
	var block := ordinary._new_block(key)
	block.build_tile([PackedVector3Array(), PackedVector2Array(), mask, preview.save_jpg_to_buffer()], city._heights)
	var count := 0
	for species in block.stands:
		count += species.size() / 16
	print("control=", count, " hash=", hash(block.stands), " origin=", block.origin)
	ordinary.free()
	return count == 12000


func _inspect(key: Vector2i, trees: PackedFloat32Array, mask: PackedByteArray, heights: Image, urban: bool) -> void:
	for offset in range(0, trees.size(), 16):
		total += 1
		var h := trees[offset + 7]
		var local := Vector2(trees[offset + 3], trees[offset + 11]) / (Geo.WIDTH / 4.0)
		var grid := Vector2i(local * 128)
		var cover := mask[grid.y * 128 + grid.x]
		if cover == Canopy.Cover.BLOCKED:
			changed += 1
		if h >= 300.0:
			mountains += 1
		if urban and h <= 40.0 and cover == Canopy.Cover.PARK:
			low_parks += 1
		# Bright sand/shoreline proxy in the original RGB mosaic, not the low-res preview.
		if h >= 25.0:
			continue
		var p := key * 256 + Vector2i(local * 256)
		var c := photo.get_pixelv(p)
		if c.r8 < 148 or c.g8 < 141 or c.b8 < 99:
			continue
		if _near_water(p / 4, heights):
			bright += 1
			beach_cells[key] = true


func _near_water(cell: Vector2i, heights: Image) -> bool:
	# Approximately 250 metres inland, in all directions.
	var bounds := Rect2i(Vector2i.ZERO, heights.get_size())
	for x in range(-7, 8):
		for y in range(-7, 8):
			var q := cell + Vector2i(x, y)
			if x * x + y * y <= 49 and bounds.has_point(q) and heights.get_pixelv(q).r8 == 0:
				return true
	return false
