extends RefCounted
## Sweep one simulation step against scenery. Keep fractions in segment space
## so moving targets can compete with the closest static hit.

const Deck := preload("res://flight/deck.gd")
const Field := preload("res://scenery/airport/field.gd")
const Obstacles := preload("res://flight/obstacles.gd")
const CARRIER := AABB(Vector3(-46,0,-165), Vector3(92,72,330))
# Bilinear slopes on the fine grid are bounded by hypot(22.69, 17.94) / 3.77
# (the coarse maps and south seam are gentler). The 150 m smoothstep adds
# at most 1.5 * (787 + 16) / 150 to that gradient in the blend strip.
const MAX_SLOPE := 16.0
static var _gate: TriangleMesh
static var _gate_bounds: AABB
static var _gate_to_bridge: Transform3D


static func prepare(bridge: Node3D) -> void:
	# Keep the real cable, truss and tower openings. Build the tree once at load.
	if not _gate:
		var part := bridge.get_node("gate") as MeshInstance3D
		_gate = part.mesh.generate_triangle_mesh()
		_gate_bounds = part.get_aabb()
		_gate_to_bridge = part.transform


static func trace(game: Node, a: Vector3, b: Vector3) -> Dictionary:
	var hit := {}
	if a == b:
		return hit
	var bounds := AABB(a, Vector3.ZERO).expand(b).grow(.005)
	# Streamed mountains can exceed the highest local relief sample.
	_terrain(hit, game.bay, a, b)
	_buildings(hit, game.obstacles, a, b, bounds)
	_waterfront(hit, game.coast, a, b, bounds)
	if not game.get("regional_city"):
		_bridge(hit, game.bridge, a, b)
	if not game.get("regional_city") and CARRIER.intersects_segment(a - Deck.CENTER, b - Deck.CENTER) != null:
		var local_a := a - Deck.CENTER
		var local_b := b - Deck.CENTER
		_prism(hit, local_a, local_b, [game.deck._outline, 0, Deck.DECK], "metal")
		_box(hit, local_a, local_b, game.deck.island, Basis.IDENTITY, "metal")
	if bounds.position.y <= Field.PAVEMENT and bounds.end.y >= Field.PAVEMENT and a.y != b.y:
		var t := inverse_lerp(a.y, b.y, Field.PAVEMENT)
		var point := a.lerp(b, t)
		if (game.runway.strip_index(point) if game.get("regional_city") else Field.strip_index(point)) >= 0:
			_record(hit, t, Vector3.UP, "concrete")
	if not hit.is_empty():
		hit.position = a.lerp(b, hit.fraction)
		if hit.normal.dot(b - a) > 0:
			hit.normal = -hit.normal
	return hit


static func _record(hit: Dictionary, t: float, normal: Vector3, surface: String) -> void:
	if t >= 0 and t <= 1 and t < hit.get("fraction", INF):
		hit.fraction = t
		hit.normal = normal
		hit.surface = surface


static func _terrain(hit: Dictionary, bay: Node3D, a: Vector3, b: Vector3) -> void:
	var start: float = a.y - bay.height_at(a.x, a.z)
	var end: float = b.y - bay.height_at(b.x, b.z)
	var span := Vector2(b.x - a.x, b.z - a.z).length()
	var change := absf(b.y - a.y) + MAX_SLOPE * span
	var t := _crossing(bay, a, b, 0, 1, start, end, change)
	if t == INF:
		return
	var p := a.lerp(b, t)
	if bay.height_at(p.x, p.z) <= 0:
		_record(hit, t, Vector3.UP, "water")
	else:
		var dx: float = bay.height_at(p.x - 1, p.z) - bay.height_at(p.x + 1, p.z)
		var dz: float = bay.height_at(p.x, p.z - 1) - bay.height_at(p.x, p.z + 1)
		_record(hit, t, Vector3(dx,2,dz).normalized(), "ground")


static func _crossing(bay: Node3D, a: Vector3, b: Vector3, lo: float, hi: float,
		left: float, right: float, change: float) -> float:
	if left <= 0:
		return lo
	# To touch terrain, clearance must drop to zero and recover by the other
	# endpoint. Only skip an interval if that exceeds its total change budget.
	if left + right > change:
		return INF
	# A confirmed hit only needs millimetre localization. Two clear endpoints
	# are not a miss: refine until the bound proves separation, counting any
	# unresolved contact within a micron as a graze.
	if right <= 0 and change <= .001:
		return hi
	if change <= .000001:
		return lo if left < right else hi
	var mid := (lo + hi) * .5
	# Keep the fraction and sample coordinates in scalar precision while
	# subdividing; Vector3.lerp would round nearby points to the same sample.
	var gap: float = lerpf(a.y, b.y, mid) - bay.height_at(lerpf(a.x, b.x, mid), lerpf(a.z, b.z, mid))
	var first := _crossing(bay, a, b, lo, mid, left, gap, change * .5)
	if first != INF:
		return first
	return _crossing(bay, a, b, mid, hi, gap, right, change * .5)


static func _buildings(hit: Dictionary, index: Obstacles, a: Vector3, b: Vector3, bounds: AABB) -> void:
	var start := index._cell(bounds.position)
	var end := index._cell(bounds.end)
	for x in range(start.x, end.x + 1):
		for z in range(start.y, end.y + 1):
			var entries = index.blocks.get(Vector2i(x,z))
			if entries == null:
				continue
			for entry in entries:
				if bounds.intersects(entry[0]):
					_prism(hit, a, b, entry[1], "concrete")


static func _prism(hit: Dictionary, a: Vector3, b: Vector3, shape: Array, surface: String) -> void:
	var foot: PackedVector2Array = shape[0]
	var roof: PackedVector2Array = shape[3] if shape.size() == 4 else foot
	if a.y != b.y:
		for cap in [1, 2]:
			var t := inverse_lerp(a.y, b.y, shape[cap])
			if t >= 0 and t <= 1:
				var p := a.lerp(b, t)
				if Geometry2D.is_point_in_polygon(Vector2(p.x,p.z), foot if cap == 1 else roof):
					_record(hit, t, Vector3.UP, surface)
	# Match the diagonal used by city.gd's extruded quads, including tapered spires.
	var low := Vector3(foot[-1].x, shape[1], foot[-1].y)
	var high := Vector3(roof[-1].x, shape[2], roof[-1].y)
	for i in foot.size():
		var next_low := Vector3(foot[i].x, shape[1], foot[i].y)
		var next_high := Vector3(roof[i].x, shape[2], roof[i].y)
		_triangle(hit, a, b, low, next_low, high, surface)
		_triangle(hit, a, b, next_low, next_high, high, surface)
		low = next_low
		high = next_high


static func _triangle(hit: Dictionary, a: Vector3, b: Vector3, u: Vector3, v: Vector3,
		w: Vector3, surface: String) -> void:
	var p = Geometry3D.segment_intersects_triangle(a, b, u, v, w)
	if p != null:
		_record(hit, a.distance_to(p) / a.distance_to(b), (v-u).cross(w-u).normalized(), surface)


static func _bridge(hit: Dictionary, bridge: Node3D, a: Vector3, b: Vector3) -> void:
	prepare(bridge)
	var pose := bridge.transform * _gate_to_bridge
	var local_a := a * pose
	var local_b := b * pose
	if _gate_bounds.intersects_segment(local_a, local_b) == null:
		return
	var contact := _gate.intersect_segment(local_a, local_b)
	if not contact.is_empty():
		var t := local_a.distance_to(contact.position) / local_a.distance_to(local_b)
		_record(hit, t, pose.basis * contact.normal, "metal")


static func _waterfront(hit: Dictionary, coast: Node3D, a: Vector3, b: Vector3, bounds: AABB) -> void:
	for group in coast.obstacles:
		if not bounds.intersects(group[0]):
			continue
		var previous: float = hit.get("fraction", INF)
		for solid in group[1]:
			var inverse: Transform3D = solid[0]
			# Remove the aircraft collision margin from the actual oriented solid.
			_box(hit, inverse * a, inverse * b, solid[1].grow(-1.5), inverse.basis.transposed(), "concrete")
		# Match the group bounds to their named landmark only for a confirmed impact.
		if hit.get("fraction", INF) < previous and coast.get_child_count() > 0:
			for part: MeshInstance3D in coast.get_child(0).get_children():
				if (part.transform * part.get_aabb()).grow(2) == group[0]:
					if part.name.ends_with("Span") or part.name == "PortCranes":
						hit.surface = "metal"
					break


static func _box(hit: Dictionary, a: Vector3, b: Vector3, box: AABB, basis: Basis, surface: String) -> void:
	var p = box.intersects_segment(a,b)
	if p == null or a == b:
		return
	var offset: Vector3 = p - box.get_center()
	var axis := (offset.abs() - box.size * .5).max_axis_index()
	var normal := Vector3.ZERO
	normal[axis] = -1 if offset[axis] < 0 else 1
	_record(hit, a.distance_to(p) / a.distance_to(b), basis * normal, surface)
