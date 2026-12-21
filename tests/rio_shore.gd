extends "res://tests/rio_roads.gd"
## Compare the Galeão and Lagoa waterfronts with the terrain used for rendering.

const Sites := preload("res://scenery/rio/airports/sites.gd")


func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	root.add_child(city)
	_read_relief(city)
	# The dummy renderer does not read back ImageTexture.update().
	if DisplayServer.get_name() == "headless":
		relief = city._heights.image
	_check_lagoon(city)
	for lon_lat in [Vector2(-43.24442, -22.84122), Vector2(-43.24339, -22.84248)]:
		var p := Geo.project(lon_lat.x, lon_lat.y)
		var height := city.height_at(p.x, p.y)
		if height < 1 or height > 8:
			push_error("Unexpected shoreline height %.2f m at %s" % [height, lon_lat])
			failed = true
	var key := Vector2i(11, 8)
	var block := city._new_block(key)
	block.build_tile(city._survey[key], city._heights)
	_check_surface(block.arrays, key)
	var trees := 0
	var floating := 0
	for species in block.stands.size():
		var batch: PackedFloat32Array = block.stands[species]
		var base: float = city._trees._meshes[species * 3].get_aabb().position.y
		for i in range(0, batch.size(), 16):
			var p := Vector3(batch[i + 3], batch[i + 7], batch[i + 11])
			var grid := (block.origin + Vector2(p.x, p.z) - Geo.BOUNDS.position) / step
			if Rect2(757, 522, 10, 14).has_point(grid):
				trees += 1
				if p.y + base * batch[i + 5] > _ground(key, p) + .01:
					floating += 1
	print("Galeão mainland: %d of %d trees floating" % [floating, trees])
	if trees < 140 or floating > 0:
		push_error("Retain the shoreline grove with trunks touching terrain")
		failed = true
	city.free()
	quit(int(failed))


func _check_lagoon(city: City) -> void:
	# Check both road-bearing ridges, the west point and the eastern shore.
	var highest := 0.0
	for pixel in [Vector2i(847, 915), Vector2i(859, 910), Vector2i(866, 911),
			Vector2i(871, 910), Vector2i(879, 912), Vector2i(879, 923), Vector2i(876, 928)]:
		var p := Geo.BOUNDS.position + (Vector2(pixel) + Vector2.ONE * .5) * step
		var h := city.height_at(p.x, p.y)
		highest = maxf(highest, h)
		if h < 2.5 or h > 4.01:
			push_error("Unexpected Lagoa bank height %.2f m at %s" % [h, pixel])
			failed = true
	print("Lagoa: highest sampled waterfront %.2f m" % highest)
	var raw: PackedByteArray = load("res://scenery/rio/terrain/blocks.res").get_meta("terrain")
	var source := Image.create_from_data(relief.get_width(), relief.get_height(), false, Image.FORMAT_RGBA8, raw)
	for y in range(905, 950):
		for x in range(835, 886):
			var original := source.get_pixel(x, y)
			var rendered := relief.get_pixel(x, y)
			if rendered != city._heights.image.get_pixel(x, y):
				push_error("Rendered relief differs from CPU terrain at %s" % Vector2i(x, y))
				failed = true
				return
			if (original.r8 == 0 and original != rendered) or original.b8 != rendered.b8 or original.a8 != rendered.a8:
				push_error("Changed water, grading or light mask at %s" % Vector2i(x, y))
				failed = true
				return
	if relief.get_pixel(874, 938) != source.get_pixel(874, 938):
		push_error("The inland hill behind the lagoon must retain its elevation")
		failed = true
	var key := Vector2i(13, 14)
	var block := city._new_block(key)
	block.build_tile(city._survey[key], city._heights)
	_check_surface(block.arrays, key)
