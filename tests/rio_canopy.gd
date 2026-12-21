extends SceneTree
## Inspect the actual district tree batches, including the mountain density cap.
const City := preload("res://scenery/rio/terrain/city.gd")
const Geo := preload("res://scenery/rio/geo.gd")
const SIDE := Geo.WIDTH / 4.0
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	var photo := Image.new()
	if photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes("res://scenery/rio/terrain/region.jpg")) != OK:
		quit(1)
		return
	# Bright sand across the coast, not just the beach in one flight path.
	for key in [Vector2i(14, 14), Vector2i(13, 15), Vector2i(7, 16), Vector2i(5, 16), Vector2i(15, 13)]:
		var counts := _count(city, key, photo)
		print("Beach trees ", key, ": ", counts.x)
		_check(counts.x == 0, "Beach trees in %s: %d" % [key, counts.x])
	# Only count green pixels at low elevation here, not nearby forest.
	for key in [Vector2i(14, 11), Vector2i(15, 12)]:
		var counts := _count(city, key, photo)
		print("Urban greenery ", key, ": ", counts.y)
		_check(counts.y > (700 if key.x == 14 else 900), "Sparse urban greenery in %s" % key)
	for key in [Vector2i(11, 14), Vector2i(10, 14)]:
		var counts := _count(city, key, photo)
		print("Mountain trees ", key, ": ", counts.z)
		_check(counts.z > 12500, "Forest still clipped by the ordinary district cap in %s" % key)
	city.free()
	quit(int(failed))


func _count(city: City, key: Vector2i, photo: Image) -> Vector3i:
	var block := city._new_block(key)
	block.build_tile(city._survey[key], city._heights)
	var count := Vector3i.ZERO
	for batch in block.stands if block.stands else []:
		for i in range(0, batch.size(), 16):
			var p := Vector2(batch[i + 3], batch[i + 11])
			var ground: float = batch[i + 7]
			var c := photo.get_pixelv(key * 256 + Vector2i(p * (256.0 / SIDE)))
			# White rooftops look like sand in this mosaic. Only count the shore.
			if c.r8 > 195 and c.g8 > 185 and c.b8 > 150 and _coastal(city, block.origin + p):
				count.x += 1
			if ground < 70 and c.g8 >= c.r8 and c.g8 > c.b8 + 6:
				count.y += 1
			if ground > 200:
				count.z += 1
	return count


func _coastal(city: City, p: Vector2) -> bool:
	for offset in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		for distance in [45, 100, 160, 220]:
			var q: Vector2 = p + offset * distance
			if city.height_at(q.x, q.y) == 0.0:
				return true
	return false


func _check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)
