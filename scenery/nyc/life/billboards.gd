extends RefCounted
## Screens on the façades that face Times Square. The survey knows the walls;
## each one that looks onto the square carries a mosaic of panels.

const Geo := preload("res://scenery/nyc/geo.gd")
const Survey := preload("res://scenery/nyc/city/survey.gd")
const SOUTH := Vector2(-73.98690, 40.75540) # 42nd Street
const NORTH := Vector2(-73.98455, 40.75990) # 48th Street
const REACH := 74.0 # From the middle of the square to the wall.
const HIGHEST := 74.0
const GAP := 1.3
const OVERHEAD := 45.0 # Raised parts that start higher carry no panels.


static func build(bay: Node3D, dress: RefCounted) -> MeshInstance3D:
	var survey = bay.get("_survey")
	if not survey:
		return null
	var a := Geo.project(SOUTH.x, SOUTH.y)
	var b := Geo.project(NORTH.x, NORTH.y)
	var side := Geo.WIDTH / 4.0
	var frame := Rect2(a, Vector2.ZERO).expand(b).grow(REACH + 40.0)
	var walls := []
	var rings: Array[PackedVector2Array] = []
	var first := Vector2i(((frame.position - Geo.BOUNDS.position) / side).floor())
	var last := Vector2i(((frame.end - Geo.BOUNDS.position) / side).floor())
	for y in range(first.y, last.y + 1):
		for x in range(first.x, last.x + 1):
			var origin: Vector2 = Geo.BOUNDS.position + Vector2(x, y) * side
			var records: Array = survey[Vector2i(x, y)]
			for shapes: PackedVector3Array in [records[0], records[4]]:
				_read(shapes, origin, frame, walls, rings)
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var marks := PackedVector2Array()
	var rng := RandomNumberGenerator.new()
	for wall: Array in walls:
		var p: Vector2 = wall[0]
		var q: Vector2 = wall[1]
		var out := Vector2(q.y - p.y, p.x - q.x).normalized()
		var middle := p.lerp(q, 0.5)
		var axis := Geometry2D.get_closest_point_to_segment(middle, a, b)
		if middle.distance_to(axis) > REACH or out.dot(middle.direction_to(axis)) < 0.35:
			continue
		var open := true
		for ring in rings:
			open = open and not Geometry2D.is_point_in_polygon(middle + out * 5.0, ring)
		if not open:
			continue
		rng.seed = hash(Vector2i(middle.round()))
		_mosaic(p, q, out, wall[2], maxf(6.0, wall[3] + 1.5), bay.height_at(middle.x, middle.y), rng, points, normals, uv, marks)
	if points.is_empty():
		return null
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = marks
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var boards := MeshInstance3D.new()
	boards.name = "Billboards"
	boards.mesh = mesh
	boards.material_override = dress.screen(0.0, false)
	boards.visibility_range_end = 7000
	boards.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return boards


static func _read(shapes: PackedVector3Array, origin: Vector2, frame: Rect2, walls: Array, rings: Array[PackedVector2Array]) -> void:
	var i := 0
	while i < shapes.size():
		var count := int(shapes[i].x)
		var corner := origin + Vector2(shapes[i + 1].x, shapes[i + 1].y)
		if frame.has_point(corner) and shapes[i].z < OVERHEAD:
			var ring := PackedVector2Array()
			for k in count:
				ring.append(origin + Vector2(shapes[i + 1 + k].x, shapes[i + 1 + k].y))
			if shapes[i].y > 8.0 and shapes[i].z < 6.0:
				rings.append(ring)
			for k in count:
				if int(shapes[i + 1 + k].z) & 7 == Survey.Edge.FREE and ring[k - 1].distance_to(ring[k]) > 5.5:
					walls.append([ring[k - 1], ring[k], shapes[i].y, shapes[i].z])
		i += count + 1


static func _mosaic(p: Vector2, q: Vector2, out: Vector2, height: float, foot: float, ground: float, rng: RandomNumberGenerator,
		points: PackedVector3Array, normals: PackedVector3Array, uv: PackedVector2Array, marks: PackedVector2Array) -> void:
	var length := p.distance_to(q)
	var way := p.direction_to(q)
	var top := minf(height - 1.5, rng.randf_range(0.55, 1.0) * HIGHEST)
	var columns := clampi(roundi(length / rng.randf_range(10.0, 19.0)), 1, 5)
	var width := length / columns
	for column in columns:
		var level := foot
		while level < top - 4.0:
			var tall := minf(rng.randf_range(5.0, 19.0), top - level)
			if rng.randf() < 0.86:
				var x0 := column * width + GAP * 0.5
				var x1 := (column + 1) * width - GAP * 0.5
				var normal := Vector3(out.x, 0, out.y)
				var seed_value := rng.randf()
				for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
					var at := p + way * lerpf(x0, x1, corner.x) + out * 0.55
					points.append(Vector3(at.x, ground + level + corner.y * tall, at.y))
					normals.append(normal)
					uv.append(Vector2(corner.x, corner.y))
					marks.append(Vector2(seed_value, (x1 - x0) / tall))
			level += tall + GAP
