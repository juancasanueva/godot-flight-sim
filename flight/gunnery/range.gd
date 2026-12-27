extends Node3D
## Targets live on the sortie clock, never wall time. Only strike() writes hit history.
const Models := preload("res://flight/gunnery/range_models.gd")
# Northbound through the Bay. Stations are offsets from the water below the jet.
const ORIGIN := Vector3(13000, 0, 16600)
const START := ORIGIN + Vector3.UP * 30
const DRONE_Z_SPEED := 35.2
enum { BOARD, SHIP, DRONE, TANK, STRUCTURE, RADAR }
const PATCH := 256.0 # Side of the squares in which things on the ground are looked up.
var field: Texture2D
var targets: Array[Target] = []
var _standard: Array[Target] = []
var _patches := {} # Square -> ids of what stands there, once something is enrolled.
var _noted := {} # Id -> its squares.
var _aloft: Array[int] = [] # Ids of everything else.
var fresh: Array[int] = [] # Ids of what was destroyed since somebody last looked.


class Target extends MeshInstance3D:
	var kind: int
	var station: Vector3
	var crossing: float
	var armor: int
	var hits: Array[float] = []
	var destroyed := INF
	var hull: TriangleMesh
	var lock_center: Vector3
	var friend := false # Shells hit it all the same, but no seeker takes it.
	var sight := INF # Metres from which a seeker picks it out.
	var wanted := false # The order is about this one.
	var fire := MultiMeshInstance3D.new()
	var glow := OmniLight3D.new()

	func pose(t: float) -> Transform3D:
		var age := maxf(t - destroyed, 0)
		var drop := smoothstep(0, 1.4, age)
		var p := station
		var frame := Basis.IDENTITY
		var clock := minf(t, destroyed) - crossing
		if kind == DRONE:
			var a := clock * .22
			p += Vector3(320*sin(a), 10*sin(2*a), 160*cos(a))
			frame = Basis(Vector3.UP, atan2(-320*cos(a), 160*sin(a)))
			frame *= Basis(Vector3.BACK, -.42*sin(a) - 2*drop)
			var fall := minf(age, sqrt((p.y - .4) / 9.81))
			p += Vector3(70.4*cos(a), -9.81*fall, -DRONE_Z_SPEED*sin(a)) * fall
			frame *= Basis(Vector3.RIGHT, -.54*drop)
		elif kind == SHIP:
			var a := .06*clock
			p += Vector3(245*sin(a), 0, 140*cos(a))
			frame = Basis(Vector3.UP, atan2(-245*cos(a), 140*sin(a)))
			frame *= Basis(Vector3.BACK, -.39*drop)
			p.y -= 2*drop
		elif kind == BOARD:
			frame = Basis(Vector3.RIGHT, -1.37*drop)
			p.y -= 3*drop
		return Transform3D(frame, p)

	func seek(t: float) -> void:
		transform = pose(t)
		var damage := hits.bsearch(t, false) / float(armor)
		set_instance_shader_parameter("damage", damage)
		fire.visible = t >= destroyed
		if fire.visible:
			var age := t - destroyed
			fire.set_instance_shader_parameter("age", age)
			glow.light_energy = 42 + 9*sin(17*age) + 5*sin(29*age)


func _place(kind: int, offset: Vector3, crossing: float, armor: int, model: Mesh) -> void:
	var target := Target.new()
	target.station = ORIGIN + offset
	target.kind = kind
	target.crossing = crossing
	target.armor = armor
	target.mesh = model
	_mount(target)


func _mount(target: Target) -> void:
	var model := target.mesh
	var kind := target.kind
	if not target.hull:
		target.hull = model.generate_triangle_mesh()
	target.lock_center = model.get_aabb().get_center()
	targets.append(target)
	add_child(target)
	target.add_child(target.fire)
	target.fire.position.y = [26, 12, 0, 7, 9, 7][kind]
	if kind == SHIP and model.resource_name == "T-22":
		# The tall mast puts the bounding-box center in open air between funnels.
		target.lock_center = Vector3(0, 2, 0)
		target.fire.position.y = 4
	target.fire.extra_cull_margin = 125
	target.fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	target.fire.add_child(target.glow)
	target.glow.position.y = 5
	target.glow.omni_range = 20
	target.glow.light_color = Color("ff7237")


func _build() -> void:
	var board := Models.new().board()
	var drone := Models.new().drone()
	var ship := Models.new().vessel()
	var pack: Node
	if ResourceLoader.exists(Models.TANKS):
		pack = (load(Models.TANKS) as PackedScene).instantiate()
	var first := Models.new().tank(pack.find_child("T-62") if pack else null)
	var second := Models.new().tank(pack.find_child("T-72")) if pack else first
	if pack:
		pack.free()
	_place(BOARD, Vector3(0, 0, -1000), 0, 3, board)
	_place(SHIP, Vector3(0, 0, -2040), 5.5, 8, ship)
	_place(DRONE, Vector3(0, 900, -4300), 9, 2, drone)
	_place(BOARD, Vector3(0, 0, -2800), 0, 3, board)
	_place(TANK, Vector3(0, 0, -3400), 0, 3, first)
	_place(TANK, Vector3(-60, 0, -3460), 0, 3, second)
	_place(DRONE, Vector3(0, 1500, -6900), 16, 2, drone)
	_place(SHIP, Vector3(-10, 0, -4630), 20, 8, ship)
	_place(BOARD, Vector3(0, 0, -5100), 0, 3, board)
	_place(DRONE, Vector3(-620, 850, -5150), 21, 2, drone)
	_place(DRONE, Vector3(675, 1140, -5800), 12, 2, drone)
	_place(DRONE, Vector3(-450, 1380, -8100), 26, 2, drone)
	# The channel bends west around Alameda before opening into the north bay.
	_place(DRONE, Vector3(1000, 1250, -9500), 5, 2, drone)
	_place(DRONE, Vector3(-1500, 1700, -10500), 18, 2, drone)
	_place(DRONE, Vector3(500, 1980, -11500), 10, 2, drone)
	_place(DRONE, Vector3(-2500, 1150, -12500), 24, 2, drone)
	_place(DRONE, Vector3(-1000, 1600, -13500), 3, 2, drone)
	_place(DRONE, Vector3(-3500, 2200, -14500), 14, 2, drone)
	_place(DRONE, Vector3(-1500, 2450, -15500), 22, 2, drone)
	_place(DRONE, Vector3(-500, 1350, -16500), 7, 2, drone)
	_place(DRONE, Vector3(-2000, 1850, -17500), 27, 2, drone)
	_place(DRONE, Vector3(500, 2300, -18500), 16, 2, drone)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://flight/gunnery/range_paint.gdshader")
	var flames := ShaderMaterial.new()
	flames.shader = preload("res://flight/gunnery/range_fire.gdshader")
	flames.set_shader_parameter("field", field)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = QuadMesh.new()
	batch.instance_count = 64
	for i in batch.instance_count:
		batch.set_instance_transform(i, Transform3D.IDENTITY)
	_equip(paint, batch, flames)


func _equip(paint: Material, batch: MultiMesh, flames: Material) -> void:
	for target in targets:
		# Procedural geometry uses surface zero; imported surfaces carry their own livery.
		if not target.mesh.surface_get_material(0):
			target.set_surface_override_material(0, paint)
		target.fire.multimesh = batch
		target.fire.material_override = flames


# Locks, missiles and collision all index the same active roster.
func deploy(group: Array[Target]) -> void:
	_standard = targets
	targets = []
	for target in _standard:
		target.hide()
	for target in group:
		_mount(target)
	var board := _standard[0]
	_equip(board.get_surface_override_material(0), board.fire.multimesh, board.fire.material_override)
	show_time(0)


## One more target while the others stay as they are. Things on the ground are looked up
## by square, so that a whole army costs a shell no more than what it passes.
func enroll(target: Target, grounded: bool) -> int:
	var id := targets.size()
	if _patches.is_empty() and _aloft.is_empty():
		_aloft.assign(range(id))
	if grounded:
		target.lock_center = target.mesh.get_aabb().get_center()
		targets.append(target)
		add_child(target)
		settle(id)
		return id
	_mount(target)
	var board := _standard[0]
	target.fire.multimesh = board.fire.multimesh
	target.fire.material_override = board.fire.material_override
	_aloft.append(id)
	return id


## Notes in which squares a target stands, and all those on its way from where it was before.
func settle(id: int, before := Vector3.INF) -> void:
	var target := targets[id]
	_forget(id)
	var room := target.mesh.get_aabb().size.length() * .5 + 20
	var from := before if before.is_finite() else target.station
	_noted[id] = _squares(from.min(target.station), from.max(target.station), room)
	for square in _noted[id]:
		if not _patches.has(square):
			_patches[square] = []
		_patches[square].append(id)


func _forget(id: int) -> void:
	for square in _noted.get(id, []):
		_patches[square].erase(id)
	_noted.erase(id)


func _squares(low: Vector3, high: Vector3, room: float) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for x in range(floori((low.x - room) / PATCH), floori((high.x + room) / PATCH) + 1):
		for z in range(floori((low.z - room) / PATCH), floori((high.z + room) / PATCH) + 1):
			out.append(Vector2i(x, z))
	return out


## A target that has left: it keeps its id, but nothing can hit it any more.
func dismiss(id: int) -> void:
	_aloft.erase(id)
	_forget(id)
	targets[id].hide()


## Something has joined the standard targets, and it can get crowded.
func crowded() -> bool:
	return not _patches.is_empty() or not _aloft.is_empty()


func _near(a: Vector3, b: Vector3) -> Array:
	var here := Vector2i(floori(a.x / PATCH), floori(a.z / PATCH))
	var there := Vector2i(floori(b.x / PATCH), floori(b.z / PATCH))
	var out: Array = _aloft + _patches.get(here, [])
	if there != here:
		for id in _patches.get(there, []):
			if id not in out:
				out.append(id)
	return out


func reset() -> void:
	_patches.clear()
	_noted.clear()
	_aloft.clear()
	fresh.clear()
	if not _standard.is_empty():
		for target in targets:
			target.free()
		targets = _standard
		_standard = []
		for target in targets:
			target.show()
	if targets.is_empty():
		_build()
	for target in targets:
		target.hits.clear()
		target.destroyed = INF
	show_time(0)


func show_time(t: float) -> void:
	for target in targets:
		target.seek(t)


# The floating boards can mask the pontoons from the low range start.
# Only change their appearance, never the cannon collision or replay history.
func reveal_surface(camera: Vector3, locked: int) -> void:
	var point := camera
	if locked >= 0:
		var selected := targets[locked]
		point = selected.global_transform * selected.lock_center
	for board in targets:
		if board.kind != BOARD:
			continue
		var pose := board.global_transform
		var blocks := locked >= 0 and board.get_aabb().intersects_segment(camera * pose, point * pose) != null
		board.transparency = .96 if blocks else 0.0


func total() -> int:
	return targets.size()


func score(t: float) -> int:
	var result := 0
	for target in targets:
		if t >= target.destroyed:
			result += 1
	return result


func strike(id: int, t: float) -> bool:
	var target := targets[id]
	if target.destroyed < INF:
		return false
	target.hits.append(t)
	if target.hits.size() < target.armor:
		return false
	target.destroyed = t
	fresh.append(id)
	return true


func trace(a: Vector3, b: Vector3, start: float, end: float = start) -> Dictionary:
	var hit := {}
	if a == b and start == end:
		return hit
	var candidates: Variant = _near(a, b) if crowded() else targets.size()
	for i: int in candidates:
		var target := targets[i]
		# Mission flights travel beyond the standard patrol envelope.
		var margin := 270.0 if _standard.is_empty() else INF
		if target.kind == DRONE and end > target.destroyed:
			# A high-altitude wreck can coast well beyond its patrol before splashdown.
			margin += DRONE_Z_SPEED * sqrt((target.station.y + 10) / 9.81)
		if target.station.z < minf(a.z,b.z) - margin or target.station.z > maxf(a.z,b.z) + margin:
			continue
		# Sweep in target space, pairing each endpoint with its own pose.
		# Short chords follow turns and falling wrecks even on a long tick.
		var moving := target.kind == DRONE or target.kind == SHIP or end > target.destroyed
		var steps := maxi(1, ceili((end - start) * 240)) if moving else 1
		var local_b := a * target.pose(start)
		for j in steps:
			var lo := float(j) / steps
			if lo >= hit.get("fraction", INF):
				break
			var hi := float(j + 1) / steps
			var local_a := local_b
			local_b = a.lerp(b, hi) * target.pose(lerpf(start, end, hi))
			var delta := local_b - local_a
			if delta == Vector3.ZERO:
				continue
			var ray := target.hull.intersect_segment(local_a, local_b)
			if ray.is_empty():
				continue
			var along := delta.dot(ray.position - local_a) / delta.length_squared()
			var fraction := lerpf(lo, hi, clampf(along, 0, 1))
			if fraction < hit.get("fraction", INF):
				var frame := target.pose(lerpf(start, end, fraction))
				hit = {"fraction": fraction, "position": a.lerp(b, fraction),
					"normal": frame.basis * ray.normal, "surface": "metal", "target_id": i}
			break
	return hit
