extends SceneTree
## Exercise the same tile-local masks on embedded MVT and synthetic RGB photos.

const Canopy := preload("res://scenery/world/canopy.gd")
const MVT := preload("res://scenery/world/mvt.gd")
const SIZE := 512.0
const KEY := Vector3i(2632, 6328, 14)
const GREEN := Color8(72, 92, 54)
const SQUARE := [9,0,0,26,100,0,0,100,99,0,15]
const LINE := [9,0,50,10,100,0]
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func field(key: int, data: PackedByteArray) -> PackedByteArray:
	return PackedByteArray([key, data.size()]) + data


func layer(name: String, label: String, geometry: Array = SQUARE, kind: int = 3) -> PackedByteArray:
	var feature := PackedByteArray([18,2,0,0,24,kind]) + field(34, geometry)
	var body := field(10, name.to_ascii_buffer()) + field(18, feature)
	body += field(26, "class".to_ascii_buffer()) + field(34, field(10, label.to_ascii_buffer()))
	return field(26, body + PackedByteArray([40,50,120,2]))


func ground(x: float, z: float) -> float:
	return 100.0 + x + z


func positions(stands: Variant) -> PackedVector2Array:
	var points := PackedVector2Array()
	if stands == null:
		return points
	check(stands.size() == 3, "One batch per species")
	for batch: PackedFloat32Array in stands:
		check(batch.size() % 16 == 0, "MultiMesh transform plus colour")
		for i in range(0, batch.size(), 16):
			var p := Vector2(batch[i+3], batch[i+11])
			check(Rect2(0, 0, SIZE, SIZE).has_point(p), "Tile-local position")
			check(is_equal_approx(batch[i+7], ground(p.x, p.y)), "Root on terrain")
			points.append(p)
	return points


func _initialize() -> void:
	var road := layer("transportation", "motorway", LINE, MVT.LINE)
	var forest := layer("landcover", "wood")
	var park := layer("landuse", "park")
	var names := []
	var capture := func(_kind, _path, props): names.append(props.get("layer", "legacy"))
	check(MVT.new().decode(forest + road + park, SIZE, capture) and names == ["legacy"],
			"Default decoder only emits unmodified base props")
	names.clear()
	var broken := layer("landcover", "wood", [9,0])
	var decoder := MVT.new()
	check(decoder.decode(broken + road, SIZE, capture, true) and names == ["transportation"]
			and not decoder.cover_valid, "Broken optional geometry cannot discard a valid road")

	var photo := Image.create_empty(12, 8, false, Image.FORMAT_RGB8)
	photo.fill(Color8(48, 82, 124))
	photo.fill_rect(Rect2i(0, 0, 6, 8), GREEN)
	var canopy := Canopy.new(SIZE)
	check(canopy.build(null, ground, KEY) == null, "No evidence, no trees")
	var neighborhood = canopy.build(photo, ground, KEY)
	var points := positions(neighborhood)
	check(points.size() > 1024, "Dense trees on the green half of the photo")
	for p in points:
		check(p.x < SIZE / 2, "Ignore blue water in imagery")
	check(neighborhood == canopy.build(photo, ground, KEY), "Cache rebuild reproduces exact buffers")
	check(neighborhood != canopy.build(photo, ground, KEY + Vector3i.RIGHT), "Seed varies by tile")
	check(canopy.build(photo, func(_x, _z): return 0.0, KEY) == null, "Reject sea level")
	var woods := Canopy.new(SIZE)
	check(MVT.new().decode(forest, SIZE, woods.record, true), "Decode woodland")
	var dense := positions(woods.build(null, ground, KEY))
	var parks := Canopy.new(SIZE)
	check(MVT.new().decode(park, SIZE, parks.record, true), "Decode park")
	var sparse := positions(parks.build(null, ground, KEY))
	check(dense.size() > sparse.size() and sparse.size() > 0, "Forests denser than parks without photos")
	check(sparse.size() > 1800 and dense.size() > 3700, "Substantial park and woodland cover")
	photo.fill(Color8(130, 170, 104))
	var lawn := positions(canopy.build(photo, ground, KEY))
	check(lawn.size() > 800 and lawn.size() < sparse.size(), "Open green areas retain gaps")
	var richer := positions(parks.build(photo, ground, KEY))
	check(richer.size() > sparse.size(), "Green imagery enriches mapped parks")
	var retained := {}
	for p in richer:
		retained[p] = true
	for p in sparse:
		check(retained.has(p), "Photo arrival must not relocate existing park trees")
	photo.fill(Color8(95, 100, 89))
	check(positions(canopy.build(photo, ground, KEY)).size() > 1000, "Muted aerial greens")
	photo.fill(Color8(95, 95, 95))
	check(canopy.build(photo, ground, KEY) == null, "No planting on neutral pavement")

	photo.fill(GREEN)
	for exclusion in [layer("building", ""), layer("water", "lake"), layer("aeroway", "runway")]:
		var blocked := Canopy.new(SIZE)
		check(MVT.new().decode(exclusion + forest, SIZE, blocked.record, true), "Decode exclusion")
		check(blocked.build(photo, ground, KEY) == null, "Exclusion overrides both vegetation sources")
	for path in [road, layer("aeroway", "runway", LINE, MVT.LINE)]:
		var corridor := Canopy.new(SIZE)
		check(MVT.new().decode(forest + path, SIZE, corridor.record, true), "Decode linear exclusion")
		points = positions(corridor.build(photo, ground, KEY))
		check(not points.is_empty(), "Keep trees outside the corridor")
		for p in points:
			check(absf(p.y - SIZE / 2) > (6.5 if path == road else 30.0), "Clear road and runway")
	var full := Canopy.new(1932.0)
	check(MVT.new().decode(forest, 1932.0, full.record, true), "Decode full tile")
	var batches = full.build(photo, ground, KEY)
	var count := 0
	for batch in batches:
		count += batch.size() >> 4
	check(count == Canopy.MAX_TREES, "Bound full-tile forest")
	var huge := PackedVector2Array([Vector2(-1e6,-1e6), Vector2(1e6,1e6)])
	for i in 32:
		full.record(MVT.LINE, huge, {"layer": "transportation", "class": "motorway"})
	check(full.build(photo, ground, KEY) == null, "Drop incomplete mask on excessive buffered paths")
	print("Canopy: ", dense.size(), " forest vs ", sparse.size(), " park trees")
	quit(1 if failed else 0)
