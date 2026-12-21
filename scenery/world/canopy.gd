extends RefCounted
## Worker-local vegetation evidence. Each mask entry describes a jittered
## candidate, not an entire pixel: even narrow roads can clear individual trees.

const MVT := preload("res://scenery/world/mvt.gd")
const Detail := preload("res://scenery/terrain/detail.gd")
const MAX_TREES := 12000
const CLEARANCE := 3.5
enum Cover { NONE, PARK, WOOD, BLOCKED }

var tree_limit := MAX_TREES
var _side := 128
var _pitch: float
var _mask := PackedByteArray()
# Bound both the number of candidate visits and the cost of long polygon
# tests. Do not populate a tile if its exclusions could not be completed.
var _visits := 300000
var _edges := 24000000
var _mapped := false


func _init(size: float) -> void:
	while _side > 1 and size / _side < 7.5:
		_side >>= 1
	_pitch = size / _side
	_mask.resize(_side * _side)


func record(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	if _visits < 0 or _edges < 0:
		return
	var label: String = props.get("class", "")
	var cover := Cover.BLOCKED
	var radius := CLEARANCE
	match props["layer"]:
		"landcover", "landuse", "park":
			if label in ["wood", "forest", "orchard"]:
				cover = Cover.WOOD
			elif label in ["park", "garden", "recreation_ground"] or props["layer"] == "park":
				cover = Cover.PARK
			elif label not in ["water", "runway", "airport", "aerodrome"]:
				return
		"transportation":
			if props.get("brunnel") == "tunnel":
				return
			radius += MVT.WIDTH.get(label, 4) * 0.5
		"aeroway":
			radius += 40.0 if label == "runway" else 10.0
		"water", "building":
			pass
		_:
			return
	if kind == MVT.POLYGON:
		var bounds := Rect2(path[0], Vector2.ZERO)
		var area := 0.0
		for i in path.size():
			bounds = bounds.expand(path[i])
			area += path[i-1].cross(path[i])
		if cover != Cover.BLOCKED:
			_mapped = true
			# Keep clearings within a mapped wood free of trees.
			if area < 0:
				cover = Cover.BLOCKED
		_stamp(bounds, path, cover)
		if cover != Cover.BLOCKED:
			return
	# Add crown clearance on the outside of obstacles as well as roads.
	for i in range(0 if kind == MVT.POLYGON else 1, path.size()):
		if _visits < 0 or _edges < 0:
			return
		var bounds := Rect2(path[i-1], Vector2.ZERO).expand(path[i]).grow(radius)
		_stamp(bounds, path, Cover.BLOCKED, i, radius)


func _stamp(bounds: Rect2, path: PackedVector2Array, cover: Cover, edge := -1, radius := 0.0) -> void:
	var start := (bounds.position / _pitch).floor().max(Vector2.ZERO)
	var end := (bounds.end / _pitch).ceil().min(Vector2.ONE * _side)
	if start.x >= end.x or start.y >= end.y:
		return
	var count := int((end.x - start.x) * (end.y - start.y))
	_visits -= count
	if edge < 0:
		_edges -= count * path.size()
	if _visits < 0 or _edges < 0:
		return
	for z in range(int(start.y), int(end.y)):
		for x in range(int(start.x), int(end.x)):
			var index := z * _side + x
			if _mask[index] >= cover:
				continue
			var p := _point(index)
			if edge < 0:
				if Geometry2D.is_point_in_polygon(p, path):
					_mask[index] = cover
			else:
				var near := Geometry2D.get_closest_point_to_segment(p, path[edge-1], path[edge])
				if p.distance_squared_to(near) <= radius * radius:
					_mask[index] = cover


func _point(index: int) -> Vector2:
	var bits := hash(hash(index))
	var jitter := Vector2(bits & 255, (bits >> 8) & 255) / 320.0 + Vector2(0.1, 0.1)
	return (Vector2(index % _side, index / _side) + jitter) * _pitch


func build(image: Image, height_at: Callable, key: Vector3i) -> Variant:
	if _visits < 0 or _edges < 0 or (not image and not _mapped):
		return null
	var stands := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var rng := RandomNumberGenerator.new()
	var seed_value := hash(key)
	var count := 0
	# Like the regional tree batches, an odd stride on a power-of-two grid
	# lets distance LOD thin each species by taking a well-distributed prefix.
	for i in _mask.size():
		var index := i * 10103 % _mask.size()
		var cover := _mask[index]
		if cover == Cover.BLOCKED:
			continue
		var p := _point(index)
		var density := 0.96 if cover == Cover.WOOD else (0.50 if cover == Cover.PARK else 0.0)
		if image:
			var pixel := p / (_side * _pitch) * Vector2(image.get_size())
			var rgb := image.get_pixel(int(pixel.x), int(pixel.y))
			if rgb.b > rgb.g and rgb.b > rgb.r + 0.05:
				continue
			# Small JPEG previews mute the green of narrow park strips.
			# Prefer dark crowns and leave more gaps on sunlit lawns.
			if rgb.g > rgb.r + 0.01 and rgb.g > rgb.b + 0.035:
				var vivid := rgb.g > rgb.r + 0.03 and rgb.g > rgb.b + 0.06
				var crown := 0.60 if vivid else 0.35
				density += crown if rgb.g < 0.52 else 0.24
		# Late imagery may add trees; don't reroll the rest of the stand.
		rng.seed = hash(seed_value + index)
		if rng.randf() >= density:
			continue
		var ground: float = height_at.call(p.x, p.y)
		if ground < 1.5 or not is_finite(ground):
			continue
		var species := rng.randi_range(0, 2)
		var width := rng.randf_range(5.0, 9.0)
		var height := rng.randf_range(7.0, 14.0) * float([0.85, 1.22, 1.43][species])
		var angle := rng.randf() * TAU
		var c := cos(angle) * width
		var s := sin(angle) * width
		var color: Color = Detail.LEAVES[species] * rng.randf_range(0.73, 1.22)
		stands[species].append_array(PackedFloat32Array([
			c, 0, s, p.x, 0, height, 0, ground, -s, 0, c, p.y,
			color.r, color.g, color.b, 1]))
		count += 1
		if count == tree_limit:
			break
	return stands if count else null
