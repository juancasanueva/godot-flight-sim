extends SceneTree
## Recover crowns lost when the survey was reduced to 128 px district previews.

const Canopy := preload("res://scenery/world/canopy.gd")
const Paris := preload("res://scenery/paris/geo.gd")
const PACK := "res://scenery/paris/terrain/"
const CORE := Rect2i(11, 13, 8, 6)
const SIDE := Paris.WIDTH / 4


static func _green(c: Color) -> bool:
	# Shaded leaves can be close to grey, and sunlit crowns often skew olive.
	return (c.g8 >= c.r8 + 3 and c.g8 >= c.b8 + 4) or (c.g8 >= c.r8 - 2 and c.g8 >= c.b8 + 10)


static func _crown(photo: Image, p: Vector2i, step: int) -> bool:
	var c := photo.get_pixelv(p)
	if c.g8 > 155 or c.b8 > c.g8 + 3 or c.r8 > c.g8 + 6:
		return false
	var green := _green(c)
	if green and c.g8 < 105:
		return true
	# Require surrounding foliage for shadow gaps, and local contrast
	# for lighter greens so uniform fields and lawns retain open space.
	var votes := 0
	var darkest := c.g8
	for offset in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		var near := photo.get_pixelv((p + offset * step).clamp(Vector2i.ZERO, photo.get_size() - Vector2i.ONE))
		if _green(near):
			votes += 1
			darkest = mini(darkest, near.g8)
	return (green and votes >= 1 and darkest <= c.g8 - 10) or (votes >= 2 and darkest < 110)


func _initialize() -> void:
	var region := Image.new()
	var core := Image.new()
	if region.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "region.jpg")) != OK \
			or core.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "central.jpg")) != OK:
		quit(1)
		return
	if region.get_size() != Vector2i(8192, 8192) or core.get_size() != CORE.size * 1024:
		push_error("Paris canopy requires the original regional and central mosaics")
		quit(1)
		return
	var candidates := Canopy.new(SIDE)
	var points := PackedVector2Array()
	for i in candidates._mask.size():
		points.append(candidates._point(i) / SIDE)
	var additions := {}
	for file in ["blocks.res", "south.res"]:
		var cells: Dictionary = load(PACK + file).get_meta("cells")
		for cell: Vector2i in cells:
			var inset := CORE.has_point(cell)
			var photo := core if inset else region
			var scale := 1024 if inset else 256
			var origin := (cell - CORE.position if inset else cell) * scale
			var mask: PackedByteArray = cells[cell][2]
			var crowns := PackedInt32Array()
			for i in mask.size():
				if mask[i] >= Canopy.Cover.WOOD:
					continue
				var px := origin + Vector2i(points[i] * scale)
				if _crown(photo, px, 4 if inset else 1):
					crowns.append(i)
			if not crowns.is_empty():
				additions[cell] = crowns
	var data := Resource.new()
	data.set_meta("crowns", additions)
	quit(ResourceSaver.save(data, PACK + "groves.res", ResourceSaver.FLAG_COMPRESS))
