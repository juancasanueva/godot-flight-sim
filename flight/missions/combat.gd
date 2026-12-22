extends RefCounted
## Mission targets share the range's lock, damage and replay clocks.
const Field := preload("res://flight/gunnery/range.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const AIR_START := Vector3(13000, 1200, 16600)
const AIR_OFFSETS := [Vector3(0, 0, -3200), Vector3(-360, 140, -4600), Vector3(480, -90, -5900)]
const GROUND_START := Vector3(18000, 185, -1500)
# Open streets and yards of Berkeley, in sight of the start.
const ARMOR := [Vector2(17920, -4940), Vector2(17760, -5590), Vector2(18000, -6410), Vector2(17820, -7390)]

var _gun: Cannon


class Raider extends Field.Target:
	var phase: float
	var velocity := Vector3.FORWARD * 116
	var times: Array[float] = [0.0]
	var frames: Array[Transform3D] = []

	func fly(now: float, dt: float, pursuer: Vector3, incoming: bool) -> void:
		var frame := frames.back() as Transform3D
		var offset := frame.origin - pursuer
		var weave := sin(now * .36 + phase)
		var desired_x := 50 * weave + .18 * (station.x - frame.origin.x)
		# Break away from the attacker's side, then ease back into the patrol lane.
		if incoming or offset.length() < 2400:
			desired_x = 108 if offset.x >= 0 else -108
		var acceleration := clampf((desired_x - velocity.x) * .85, -36, 36)
		velocity.x += acceleration * dt
		velocity.y = 22 * cos(now * .45 + phase)
		frame.origin += velocity * dt
		var bank := -atan(acceleration / 9.81)
		frame.basis = Basis.looking_at(velocity) * Basis(Vector3.BACK, bank)
		times.append(now + dt)
		frames.append(frame)

	# Traces can sample between ticks. Replaying a shot must not consult today's pursuer.
	func pose(t: float) -> Transform3D:
		var sample := clampf(t, 0, minf(destroyed, times.back()))
		var i := times.bsearch(sample)
		var frame := frames[i]
		if i > 0:
			var weight := inverse_lerp(times[i - 1], times[i], sample)
			frame = frames[i - 1].interpolate_with(frame, weight)
		if t > destroyed:
			var fall := minf(t - destroyed, sqrt(frame.origin.y / 9.81))
			frame.origin += Vector3(velocity.x, -9.81 * fall, velocity.z) * fall
			frame.basis *= Basis(Vector3.BACK, -2 * smoothstep(0, 1.4, fall))
		return frame


func begin(game: Node, id: int) -> void:
	_gun = game.cannon
	var group: Array[Field.Target] = []
	if id == 0:
		game.plane.spawn(AIR_START, 0)
		_gun.mode = Cannon.Weapon.LONG
		for source in _gun.training.targets:
			if source.kind != Field.DRONE:
				continue
			var drone := Raider.new()
			drone.kind = source.kind
			drone.mesh = source.mesh
			drone.armor = source.armor
			drone.station = AIR_START + AIR_OFFSETS[group.size()]
			drone.phase = group.size() * TAU / 3
			drone.frames.append(Transform3D(Basis.IDENTITY, drone.station))
			group.append(drone)
			if group.size() == AIR_OFFSETS.size():
				break
	else:
		game.plane.spawn(GROUND_START, 0)
		_gun.mode = Cannon.Weapon.MAVERICK
		var models: Array[Mesh] = []
		for source in _gun.training.targets:
			if source.kind == Field.TANK:
				models.append(_land_model(source.mesh))
		for p: Vector2 in ARMOR:
			var tank := Field.Target.new()
			tank.kind = Field.TANK
			tank.armor = 3
			tank.mesh = models[group.size() % models.size()]
			var y: float = game.bay.height_at(p.x, p.y) - tank.mesh.get_aabb().position.y
			tank.station = Vector3(p.x, y, p.y)
			group.append(tank)
	_gun.training.deploy(group)


# Surface zero on the imported tank is the range pontoon. Keep the vehicle livery.
func _land_model(source: Mesh) -> Mesh:
	if source.get_surface_count() == 1:
		return source
	var vehicle := ArrayMesh.new()
	for i in range(1, source.get_surface_count()):
		var surface := SurfaceTool.new()
		surface.append_from(source, i, Transform3D.IDENTITY)
		surface.set_material(source.surface_get_material(i))
		surface.commit(vehicle)
	return vehicle


func advance(game: Node, dt: float) -> void:
	if game.cinema.replay or game.cinema.scrubbing:
		return
	for target in _gun.training.targets:
		if target is Raider and target.destroyed == INF:
			target.fly(_gun.rounds.elapsed, dt, game.plane.position, _gun.missiles.pending(target))


func progress() -> int:
	return _gun.training.score(_gun.rounds.elapsed)


func goal() -> int:
	return _gun.training.total()


func marker() -> Vector3:
	for target in _gun.training.targets:
		if target.destroyed == INF:
			return target.pose(_gun.rounds.elapsed).origin
	return Vector3.ZERO
