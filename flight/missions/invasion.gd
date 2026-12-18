extends RefCounted
## TOTAL WAR: the planner and the live sortie share the same order of battle.
const Field := preload("res://flight/gunnery/range.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Combat := preload("res://flight/missions/combat.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Motion := preload("res://flight/motion.gd")
const START := Vector3(12600, 1450, 16800)
const TOTAL := 48
const CITY := Vector2(4500, 5000)
var _gun: Cannon
var _plane: Motion


static func groups() -> Array[Dictionary]:
	return [
		_squadron(Vector2(12600, 11800), 1450),
		_squadron(Vector2(-7400, 5000), 1150),
		_squadron(Vector2(3000, -3500), 1750),
		_squadron(Vector2(16400, 2400), 2050),
		# Crissy Field, Golden Gate Park, Ocean Beach and the southern approach.
		_column(Vector2(1813, 1779), -9, 1300),
		_column(Vector2(-2582, 6140), -3, 1400),
		_column(Vector2(-2450, 10500), -96, 1300),
		_column(Vector2(6857, 10981), -108, 1000),
		_pair(Vector2(-6500, 1100), Vector2(-1300, 1100)),
		_pair(Vector2(-6700, 9000), Vector2(-3570, 7300)),
		_pair(Vector2(9500, -3500), Vector2(7550, 1500)),
		_pair(Vector2(14800, 8000), Vector2(10500, 6400)),
	]


static func _squadron(center: Vector2, height: float) -> Dictionary:
	return {"kind": Field.DRONE, "count": 4, "center": center, "height": height, "leg": CITY - center}


static func _column(rear: Vector2, degrees: float, length: float) -> Dictionary:
	var axis := Vector2.RIGHT.rotated(deg_to_rad(degrees))
	return {"kind": Field.TANK, "count": 6, "center": rear + axis * 300, "leg": axis * length}


static func _pair(center: Vector2, destination: Vector2) -> Dictionary:
	return {"kind": Field.SHIP, "count": 2, "center": center, "leg": destination - center}


class Contact extends Field.Target:
	var axis: Vector3
	var distance: float
	var bay: Node3D
	var _frames: Dictionary[float, Transform3D] = {}
	var _last_kill := INF

	func pose(t: float) -> Transform3D:
		# Each live cannon round queries the same sub-tick poses. Keep a few
		# samples, invalidating predictions the instant a round lands a kill.
		if _last_kill != destroyed or _frames.size() >= 16:
			_frames.clear()
			_last_kill = destroyed
		if not _frames.has(t):
			_frames[t] = _sample(t)
		return _frames[t]

	func _sample(t: float) -> Transform3D:
		var elapsed := minf(t, destroyed)
		if kind == Field.DRONE:
			return _patrol(elapsed, t - elapsed)
		var frame := Basis.looking_at(axis)
		var p := station
		if kind == Field.TANK:
			p += axis * minf(distance, elapsed * 8)
			p.y = bay.height_at(p.x, p.z) - mesh.get_aabb().position.y
			# The range mounts the tank broadside with the gun along +X.
			frame *= Basis(Vector3.UP, PI / 2)
		else:
			p += axis * minf(distance, elapsed * 15)
			var drop := smoothstep(0, 1.4, t - elapsed)
			frame *= Basis(Vector3.BACK, -.39 * drop)
			p.y -= 2 * drop
		return Transform3D(frame, p)

	# Straight ingress tangent to a continuous banked orbit. Analytic poses also
	# cover shot traces between ticks and seeks before a recorded destruction.
	func _patrol(elapsed: float, age: float) -> Transform3D:
		const SPEED := 155.0
		const RADIUS := 2300.0
		var straight := distance - RADIUS
		var travel := elapsed * SPEED
		var angle := maxf(0, travel - straight) / RADIUS
		var side := axis.cross(Vector3.UP)
		var p := station + axis * (minf(straight, travel) + RADIUS * sin(angle))
		p += side * RADIUS * (1 - cos(angle))
		var heading := axis * cos(angle) + side * sin(angle)
		var frame := Basis.looking_at(heading)
		var fall := minf(age, sqrt(p.y / 9.81))
		p += (heading * SPEED + Vector3.DOWN * 9.81 * fall) * fall
		frame *= Basis(Vector3.BACK, -.82 * smoothstep(0, .1, angle) - 2 * smoothstep(0, 1.4, age))
		return Transform3D(frame, p)


func _fighter() -> Mesh:
	# Bake the airframe once, not sixteen copies of the flyable rig and stores.
	var parts := Field.Models.new()
	if ResourceLoader.exists(Aircraft.FLANKER):
		var jet := (load(Aircraft.FLANKER) as PackedScene).instantiate()
		var model := ArrayMesh.new()
		for name in ["FlankerBody", "FlankerClosed"]:
			var part := jet.get_node(name) as MeshInstance3D
			parts._append_textured(model, part, part.transform)
		var glass := jet.get_node("FlankerCanopy") as MeshInstance3D
		var canopy := SurfaceTool.new()
		canopy.append_from(glass.mesh, 0, glass.transform)
		canopy.set_material(glass.get_active_material(0))
		canopy.commit(model)
		jet.free()
		return model
	# Optional local model absent: retain a twin-engine, twin-fin silhouette.
	parts.box(0, 0, 0, 2.4, 2, 22, parts.GREY, .08)
	parts.box(0, .9, -5, 1.2, 1, 3.8, parts.BLACK, .3)
	parts.box(0, 0, 1, 15, .35, 8, parts.GREY, .15)
	for side in [-1, 1]:
		parts.box(side * 1.3, -.5, 3, 1.4, 1.5, 13, parts.STEEL)
		parts.box(side * 1.8, 1.6, 8, .2, 3.6, 4, parts.GREY, 1, .4)
		parts.box(side * 3, 0, 9, 4, .2, 3.4, parts.GREY, .3)
	return parts.finish()


func begin(game: Node) -> void:
	_gun = game.cannon
	_plane = game.plane
	_plane.spawn(START, 0)
	_gun.mode = Cannon.Weapon.LONG
	var combat := Combat.new()
	var tanks: Array[Mesh] = []
	var ship: Mesh
	for source in _gun.training.targets:
		if source.kind == Field.TANK:
			tanks.append(combat._land_model(source.mesh))
		elif source.kind == Field.SHIP:
			ship = source.mesh
	var jet := _fighter()
	var roster: Array[Field.Target] = []
	for group in groups():
		var center: Vector2 = group.center
		var leg: Vector2 = group.leg
		for i in group.count:
			var contact := Contact.new()
			contact.kind = group.kind
			contact.station = Vector3(center.x, 0, center.y)
			contact.axis = Vector3(leg.x, 0, leg.y).normalized()
			contact.distance = leg.length()
			var side := contact.axis.cross(Vector3.UP)
			var slot: float = i - (group.count - 1) * .5
			match contact.kind:
				Field.DRONE:
					contact.mesh = jet
					contact.armor = 2
					contact.set_meta("contact_name", Aircraft.LABELS.Flanker)
					contact.station += side * slot * 240
					contact.station.y = group.height + slot * 50
				Field.TANK:
					contact.mesh = tanks[i % tanks.size()]
					contact.armor = 3
					contact.bay = game.bay
					contact.station += contact.axis * slot * 100
				Field.SHIP:
					contact.mesh = ship
					contact.armor = 8
					contact.station += side * slot * 340
			roster.append(contact)
	_gun.training.deploy(roster)


func progress() -> int:
	return _gun.training.score(_gun.rounds.elapsed)


func marker() -> Vector3:
	var best := Vector3.ZERO
	var closest := INF
	var matched := false
	var missile := _gun.missile
	for target in _gun.training.targets:
		if target.destroyed < INF:
			continue
		var compatible := not missile or target.kind in missile.kinds
		if matched and not compatible:
			continue
		var p := target.pose(_gun.rounds.elapsed).origin
		var distance := _plane.position.distance_squared_to(p)
		if (compatible and not matched) or distance < closest:
			matched = compatible
			closest = distance
			best = p
	return best
