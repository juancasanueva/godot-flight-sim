extends SceneTree

const Bay := preload("res://scenery/bay.gd")
const Sites := preload("res://scenery/airport/sites.gd")
var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		if failures < 5:
			push_error(label)
		failures += 1


func level(bay: Bay, point: Vector2) -> void:
	var elevation := bay.height_at(point.x, point.y)
	check(absf(elevation - 4.0) < 0.01, "Expected 4 m at %s, got %f" % [point, elevation])


func _initialize() -> void:
	var bay := Bay.new()
	var region := Bay.Region.new()
	bay._peninsula()
	check(bay._extensions.size() == 2, "Two local approach meshes")
	for site in Sites.FIELDS:
		for strip in site.strips:
			var a: Vector2 = strip[0]
			var b: Vector2 = strip[1]
			var normal := a.direction_to(b).orthogonal()
			for i in 41:
				var p := a.lerp(b, i / 40.0)
				for offset in [-strip[2] * 0.5, 0.0, strip[2] * 0.5, strip[5] * 0.5, strip[5]]:
					level(bay, p + normal * offset)
		var heading: Vector2 = site.strips[0][0].direction_to(site.strips[0][1])
		level(bay, site.ramp)
		_check_clearance(region, site.ramp, bay)
		for x in [-1, 1]:
			var first: Array = site.strips[0]
			var ramp: Vector2 = site.ramp + heading * x * site.size.x * 0.32
			var taxi := heading.orthogonal() * float(first[5])
			var link := Geometry2D.get_closest_point_to_segment(ramp, first[0] + taxi, first[1] + taxi)
			for i in 12:
				level(bay, ramp.lerp(link, i / 11.0))
			for y in [-1, 1]:
				level(bay, site.ramp + heading * x * (site.size.x * 0.5 + 35.0)
						+ heading.orthogonal() * y * (site.size.y * 0.5 + 35.0))
	_check_south(bay)
	region.free()
	bay.free()
	print("Airfield ground failures: ", failures)
	quit(int(failures > 0))


func _check_south(bay: Bay) -> void:
	for area in Bay.Airfields.EXTENSIONS:
		for x in range(area.position.x, area.end.x):
			var outer := Bay.Airfields.FIRST + Vector2(x, area.end.y - 1) * Bay.PIXEL
			check(bay.height_at(outer.x,outer.y) == 0, "End of local extension slopes below sea level")
	for mode in [0, 1]:
		bay.set_world_mode(mode)
		for site in Sites.FIELDS.slice(2):
			var strip: Array = site.strips[0]
			var b: Vector2 = strip[1]
			level(bay, b)
			var direction: Vector2 = strip[0].direction_to(b)
			var approach := b + direction * ((34950.0 - b.y) / direction.y)
			check(bay.height_at(approach.x, approach.y) > 0, "Southern approach at " + site.code)
			if bay.stream:
				check(bay.stream.covered(Vector3(approach.x, 100, approach.y)), "Uncovered approach")
				_check_cached(bay, b)
		check(bay.height_at(5000, 34950) == 0, "Do not extend unrelated coastline")


func _check_cached(bay: Bay, threshold: Vector2) -> void:
	var stream := bay.stream
	var focus := Vector3(threshold.x, 0, threshold.y)
	var key := stream.key_at(focus, stream.DEM)
	var detail := stream.key_at(focus, stream.DETAIL)
	stream._plan(detail, detail, 1)
	check(stream._wanted.has(key) and not stream._wanted.has(detail), "No streamed clutter on threshold")
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	image.fill(Color8(128, 120, 0))
	stream._build(key, image.save_png_to_buffer())
	WorkerThreadPool.wait_for_task_completion(stream._task)
	stream._task = -1
	stream._publish()
	check(stream.has_terrain(focus), "Cached DEM should replace fallback")
	level(bay, threshold)
	check(bay.height_at(threshold.x, threshold.y + 2000) == 120.0, "Preserve distant DEM")


func _check_clearance(region: Bay.Region, ramp: Vector2, bay: Bay) -> void:
	var cell := Vector2i(((ramp + Bay.ORIGIN) / region.Trees.STEP).floor())
	var blocks = region._blocks.build(cell, bay.height_at)
	if blocks and blocks.arrays:
		for p: Vector3 in blocks.arrays[Mesh.ARRAY_VERTEX]:
			check((Vector2(p.x, p.z) + blocks.origin).distance_to(ramp) > 90.0, "Regional building on ramp")
	var roads = region._roads.build(cell, bay.height_at)
	if roads:
		for p: Vector3 in roads.points:
			check(Vector2(p.x, p.z).distance_to(ramp) > 90.0, "Regional road on ramp")
		for sample: Color in roads.rows:
			check(Vector2(sample.r, sample.b).distance_to(ramp) > 90.0, "Traffic on ramp")
	var trees = region.trees.build(cell, bay.height_at)
	if trees:
		for batch: PackedFloat32Array in trees:
			for i in range(0, batch.size(), 16):
				check(Vector2(batch[i+3], batch[i+11]).distance_to(ramp) > 90.0, "Tree on ramp")
