extends Node3D
## Targets live on the sortie clock, never wall time. Only strike() writes hit history.
const Models := preload("res://flight/gunnery/range_models.gd")
enum { BOARD, SHIP, DRONE, TANK }
var field: Texture2D
var targets: Array[Target] = []


class Target extends MeshInstance3D:
	var kind: int
	var station: Vector3
	var crossing: float
	var armor: int
	var hits: Array[float] = []
	var destroyed := INF
	var hull: TriangleMesh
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
			p += Vector3(70.4*cos(a), -9.81*fall, -35.2*sin(a)) * fall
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


func _place(kind: int, x: float, z: float, crossing: float, armor: int, model: Mesh) -> void:
	var target := Target.new()
	target.station = Vector3(x, 38 if kind == DRONE else 0, z)
	target.kind = kind
	target.crossing = crossing
	target.armor = armor
	target.mesh = model
	target.hull = model.generate_triangle_mesh()
	targets.append(target)
	add_child(target)
	target.add_child(target.fire)
	target.fire.position.y = [26, 12, 0, 7][kind]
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
	var tank := Models.new().tank()
	_place(BOARD, -7800, 9600, 0, 3, board)
	_place(SHIP, -7800, 8560, 5.5, 8, ship)
	_place(DRONE, -7800, 8240, 9, 2, drone)
	_place(BOARD, -7800, 7800, 0, 3, board)
	_place(TANK, -7800, 7200, 0, 3, tank)
	_place(TANK, -7860, 7140, 0, 3, tank)
	_place(DRONE, -7800, 6440, 16, 2, drone)
	_place(SHIP, -7810, 5970, 20, 8, ship)
	_place(BOARD, -7800, 5500, 0, 3, board)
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
	for target in targets:
		target.material_override = paint
		target.fire.multimesh = batch
		target.fire.material_override = flames


func reset() -> void:
	if targets.is_empty():
		_build()
	for target in targets:
		target.hits.clear()
		target.destroyed = INF
	show_time(0)


func show_time(t: float) -> void:
	for target in targets:
		target.seek(t)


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
	return true


func trace(a: Vector3, b: Vector3, start: float, end: float = start) -> Dictionary:
	var hit := {}
	if a == b and start == end:
		return hit
	for i in targets.size():
		var target := targets[i]
		# Reject distant stations before computing their exact replay poses.
		if target.station.z < minf(a.z,b.z)-270 or target.station.z > maxf(a.z,b.z)+270:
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
