extends SceneTree
## Courtyards, shared walls, roofs and planting of the shipped Paris survey.

const Geo := preload("res://scenery/paris/geo.gd")
const City := preload("res://scenery/paris/terrain/city.gd")
const District := preload("res://scenery/paris/terrain/block.gd")
const Survey := preload("res://scenery/paris/terrain/survey.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func cell_at(lon: float, lat: float) -> Vector2i:
	return Vector2i((Geo.project(lon, lat) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))


func area(ring: PackedVector2Array) -> float:
	var total := 0.0
	for i in ring.size():
		total += ring[i - 1].cross(ring[i])
	return total * 0.5


func joined_courtyard() -> void:
	var ring := PackedVector2Array([Vector2(0, 0), Vector2(30, 0), Vector2(30, 20), Vector2(0, 20)])
	var well := PackedVector2Array([Vector2(10, 5), Vector2(10, 15), Vector2(20, 15), Vector2(20, 5)])
	var block := Survey.bridge(ring, well)
	check(block.size() == 10, "Both rings and the two cut corners are kept")
	check(absf(area(block) - 500.0) < 0.5, "The courtyard is open: %.2f" % area(block))
	check(not Geometry2D.is_point_in_polygon(Vector2(15, 10), block), "Nobody lands on air")
	check(Geometry2D.is_point_in_polygon(Vector2(4, 10), block), "The wing stays solid")
	check(not Geometry2D.triangulate_polygon(block).is_empty(), "One polygon roofs the whole block")


func inset_roof() -> void:
	var ring := PackedVector2Array([Vector2(0, 0), Vector2(20, 0), Vector2(20, 12), Vector2(0, 12)])
	var free := PackedByteArray([0, 0, 0, 0])
	var inner := District._inset(ring, free, 2.0)
	check(absf(area(inner) - 16.0 * 8.0) < 0.01, "Four free walls step in by the run")
	# The wall ending at corner 0 belongs to the neighbour as well.
	var shared := PackedByteArray([1, 0, 0, 0])
	inner = District._inset(ring, shared, 2.0)
	check(inner[0].x == 0.0 and inner[3].x == 0.0, "A party wall stays on the boundary")
	check(District._inset(ring, free, 7.0).is_empty(), "A slope never crosses the ridge")


func _run() -> void:
	joined_courtyard()
	inset_roof()
	var city := City.new()
	root.add_child(city)
	var skipped := 0
	var drawn := 0
	for site in [[2.3364, 48.8611], [2.3316, 48.8719], [2.2945, 48.8738], [2.3431, 48.8867],
			[2.3750, 48.8530], [2.2380, 48.8910], [2.4400, 48.8600], [2.2450, 48.9400]]:
		var key := cell_at(site[0], site[1])
		var records: Array = city._survey[key]
		var shapes: PackedVector3Array = records[0]
		var i := 0
		while i < shapes.size():
			drawn += 1
			i += int(shapes[i].x) + 1
		var district := city._new_block(key) as District
		district.build_tile(records, city._heights)
		skipped += district.skipped
		var points: PackedVector3Array = district.arrays[Mesh.ARRAY_VERTEX]
		check(points.size() < District.WALLS + 80000, "Vertex budget in %s" % key)
		var box := AABB(points[0], Vector3.ZERO)
		for p in points:
			box = box.expand(p)
		check(box.is_finite() and box.size.x < 2400 and box.size.z < 2400 and box.size.y < 420,
				"Walls and roofs stay inside %s: %s" % [key, box])
	print(skipped, " of ", drawn, " footprints have no walls")
	check(drawn > 5000 and skipped * 500 < drawn, "Solid buildings are drawn")

	var opera := city._new_block(cell_at(2.3316, 48.8719)) as District
	opera.build_tile(city._survey[opera.cell], city._heights)
	check(opera.stacks.size() / 16 > 400, "Chimneys stand on the shared walls")
	var louvre: PackedVector3Array = city._survey[cell_at(2.3364, 48.8611)][0]
	var longest := 0
	var head := 0
	while head < louvre.size():
		longest = maxi(longest, int(louvre[head].x))
		head += int(louvre[head].x) + 1
	check(longest > 500, "The Louvre palace survives the corner limit: %d" % longest)
	var court := Geo.world(2.33866, 48.86034, 0)
	court.y = city.height_at(court.x, court.z)
	check(not city.contact(court + Vector3.UP * 3), "The Cour Carrée is open to the sky")

	var trees := 0
	for key in city._avenues:
		trees += city._avenues[key].size()
	check(trees > 400000, "Mapped trees and garden crowns: %d" % trees)
	var afloat := 0
	for key: Vector2i in city._avenues:
		var corner := Geo.BOUNDS.position + Vector2(key) * (Geo.WIDTH / 4)
		for tree: Vector4 in city._avenues[key]:
			afloat += int(city.river.depth(corner + Vector2(tree.x, tree.y)) > 0.0)
	check(afloat == 0, "%d trees stand in the Seine" % afloat)
	var cover: Texture2D = city.ground.get_shader_parameter("cover")
	check(cover and cover.get_size() == Vector2(4096, 4096), "One cover texel for each tree site")
	city.free()
	quit(int(failed))
