extends "res://tests/rio_roads.gd"
## Mainland point facing the Galeão cargo apron, across the channel.

const Sites := preload("res://scenery/rio/airports/sites.gd")


func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	root.add_child(city)
	_read_relief(city)
	# The dummy renderer does not read back ImageTexture.update().
	if DisplayServer.get_name() == "headless":
		relief = city._heights.image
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
