extends RefCounted

# A spatial index avoids creating a physics body per building.
const CELL := 128.0
## Prisms of the scene's own models, and the surveyed city that adds its
## buildings the first time anything comes near them.
var blocks := {}
var city: RefCounted
var _streets := {}

func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))

func _insert(box: AABB, shape: Array) -> void:
	var start := _cell(box.position)
	var end := _cell(box.end)
	for x in range(start.x, end.x+1):
		for z in range(start.y, end.y+1):
			var key := Vector2i(x,z)
			if not blocks.has(key):
				blocks[key] = []
			blocks[key].append([box, shape])

## Every [bounds, prism] that may be touched within one square.
func near(key: Vector2i) -> Array:
	if not city:
		return blocks.get(key, [])
	if not _streets.has(key):
		if _streets.size() > 3000:
			_streets.clear()
		var found: Array = city.prisms(Rect2(Vector2(key) * CELL, Vector2.ONE * CELL).grow(1.5))
		for entry in found:
			entry[0] = entry[0].grow(1.5)
		_streets[key] = blocks.get(key, []) + found
	return _streets[key]


func build(bay: Node3D) -> void:
	city = bay.get("city")
	for child in bay.get_children():
		for prism in child.get_meta("prisms", []):
			var outline: PackedVector2Array = prism[0]
			var box := AABB(Vector3(outline[0].x, prism[1], outline[0].y), Vector3.ZERO)
			for vertex in outline:
				box = box.expand(Vector3(vertex.x, prism[2], vertex.y))
			if prism.size() == 4:
				for vertex in prism[3]:
					box = box.expand(Vector3(vertex.x, prism[2], vertex.y))
			_insert(box.grow(1.5), prism)

## The Golden Gate as models/sf/gate.py builds it: deck, stepped towers with
## their portals and braces, cast pylons, trestles and the arch at Fort Point.
static func _bridge(p: Vector3) -> bool:
	var x := absf(p.x)
	if x > 47 or p.y > 229 or p.z < -1400 or p.z > 1700:
		return false
	if x < 17 and p.y > 62 and p.y < 76:
		return true
	if absf(absf(p.z) - 640) < 27 and p.y < 5 and p.z > 0:
		return true
	if absf(absf(p.z) - 640) < 8 and x < 22:
		if x > 10 or p.y < 12:
			return true
		for strut in [25, 51]:
			if absf(p.y - strut) < 2.5:
				return true
		for portal in [116, 156, 189, 219]:
			if absf(p.y - portal) < 5.5:
				return true
		for panel in [[11, 24], [26, 50], [52, 63]]:
			var rise: float = (p.y - panel[0]) / (panel[1] - panel[0])
			if rise > 0 and rise < 1 and absf(x - 10.6 * absf(1.0 - 2.0 * rise)) < 1.5:
				return true
	if p.y > 62:
		return false
	for pylon in [-1260, -1120, -984, 984, 1116]:
		if absf(p.z - pylon) < 8 and x > 9.5 and x < 20:
			return true
	if x > 10 and x < 14:
		if absf(p.z - 1050) < 57:
			var u := (p.z - 1050) / 57.0
			return p.y > 13 + 38 * (1 - u * u) and p.y < 15 + 44 * (1 - u * u) + 7 * u * u
		return p.z < -1323 and p.z > -1327 or p.z > 1178 and absf(fposmod(p.z - 1180 + 32, 64) - 32) < 2
	return false


func contact(p: Vector3, bridge: Node3D) -> bool:
	if _bridge(bridge.to_local(p)):
		return true
	for entry in near(_cell(p)):
		if not entry[0].has_point(p):
			continue
		var prism: Array = entry[1]
		var outline: PackedVector2Array = prism[0]
		# Sloping walls: intersect the shell at the aircraft's height.
		if prism.size() == 4:
			outline = outline.duplicate()
			var fraction := clampf(inverse_lerp(prism[1], prism[2], p.y), 0.0, 1.0)
			for i in outline.size():
				outline[i] = outline[i].lerp(prism[3][i], fraction)
		if Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), outline):
			return true
	return false
