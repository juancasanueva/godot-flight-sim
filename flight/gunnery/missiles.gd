extends Node3D
## Range-only arcade shots. Both live and replay sample the same target animation.
const Field := preload("res://flight/gunnery/range.gd")
const Rounds := preload("res://flight/gunnery/rounds.gd")
const Pack := preload("res://flight/airframe/us_pack.gd")
const SMOKE_LIFE := 1.65

class Profile:
	var code: String
	var name: String
	var label: String:
		get: return "%s   %d KM" % [name, roundi(reach / 1000)]
	var reach: float
	var ring_scale: float
	var kinds: Array
	var speed := 3000.0
	## Follows the beam of a radar. The shape alone does not tell: missiles against ships borrow it.
	var homes: bool:
		get: return code == "AGM88" and Field.RADAR in kinds

	func _init(model: String, title: String, km: int, scale: float, targets: Array) -> void:
		code = model
		name = title
		reach = km * 1000.0
		ring_scale = scale
		kinds = targets

class Shot:
	var target: Field.Target
	var code: String # The model of the missile.
	var shooter: Node3D # The jet that fired it, unless it is the player's; null from the ground.
	var start: float
	var end: float
	var origin: Vector3
	var bend: Vector3
	var model := Node3D.new()
	var resolved := false
	var burst := INF
	var lured := INF # When a decoy took the seeker, and where it burns.
	var bait: Vector3

	func destination(t: float) -> Vector3:
		if t >= lured:
			return _aim(lured).lerp(bait, smoothstep(lured, end, t))
		return _aim(t)

	func lure(t: float, decoy: Vector3) -> void:
		lured = t
		bait = decoy

	func _aim(t: float) -> Vector3:
		var pose := target.pose(t)
		# Ship and pontoon origins are at water level, below the marked hull.
		return pose.origin if target.kind == Field.DRONE else pose * target.lock_center

	func point(t: float) -> Vector3:
		# Ease off the wing, then bend toward the selected target.
		var u := clampf(inverse_lerp(start, end, t), 0, 1)
		var goal := destination(t)
		return origin.lerp(bend, u).lerp(bend.lerp(goal, u), u)

var shots: Array[Shot] = []
var allied := false # Not the player's own: the sight does not count these hits.
var plume := ImmediateMesh.new()
var sound := AudioStreamPlayer.new()

func _ready() -> void:
	var trail := MeshInstance3D.new()
	var material := ShaderMaterial.new()
	material.shader = preload("res://flight/gunnery/plume.gdshader")
	trail.mesh = plume
	trail.material_override = material
	trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(trail)
	add_child(sound)

func reset() -> void:
	for shot in shots:
		shot.model.hide()
		shot.model.queue_free()
	shots.clear()
	plume.clear_surfaces()
	sound.stop()

func pending(target: Field.Target) -> bool:
	for shot in shots:
		if shot.target == target and not shot.resolved:
			return true
	return false

# The shot on its way to this target, unless a decoy already has it.
func inbound(target: Field.Target) -> Shot:
	for shot in shots:
		if shot.target == target and not shot.resolved and shot.lured == INF:
			return shot
	return null

# Whether this shot went after another one of its kind that was still on its way to the same target.
func follows(shot: Shot) -> bool:
	return shots.any(func(other: Shot) -> bool:
		return other.code == shot.code and other.target == shot.target and other.start < shot.start and other.end > shot.start)

# The player may send as many as there are; the others never waste a second one on a target.
func launch(target: Field.Target, t: float, jet: Transform3D, profile: Profile) -> bool:
	if target.kind not in profile.kinds or target.destroyed <= t or allied and pending(target):
		return false
	var shot := Shot.new()
	shot.target = target
	shot.code = profile.code
	shot.start = t
	var side := -1 if shots.size() % 2 == 0 else 1
	shot.origin = jet * Vector3(3.2 * side, -.95, -.8)
	var distance := shot.origin.distance_to(shot.destination(t))
	shot.end = t + 1.1 + distance / profile.speed
	shot.bend = shot.origin + jet.basis * Vector3(side * 20, -6, -minf(distance * .4, 540))
	if target.kind != Field.DRONE:
		# Keep the arcade arc and exhaust visible above the water on a low pass.
		shot.bend.y = maxf(shot.bend.y, shot.origin.y + 45)
	if Pack.available():
		shot.model.add_child(Pack.item(profile.code))
	shot.model.hide()
	add_child(shot.model)
	shots.append(shot)
	if not sound.stream:
		sound.stream = _whoosh()
	sound.play()
	return true

func advance(rounds: Rounds, field: Field) -> void:
	for shot in shots:
		if shot.resolved or rounds.elapsed < shot.end:
			continue
		shot.resolved = true
		var now := rounds.elapsed
		shot.burst = now
		if shot.target.destroyed < INF: # Another one was faster: it goes off at the wreck.
			continue
		var id := field.targets.find(shot.target)
		if shot.lured < INF:
			continue
		for i in shot.target.armor:
			if field.strike(id, now):
				break
		rounds.hits.append({"surface": "explosion", "time": now, "target_id": id,
			"position": shot.destination(now), "normal": Vector3.UP,
			"velocity": shot.point(shot.end) - shot.point(shot.end - .01)})
		if allied:
			rounds.hits[-1].enemy = true
	while not shots.is_empty() and rounds.elapsed - shots[0].end > Rounds.RETAIN:
		shots.pop_front().model.queue_free()

func present(t: float, camera: Camera3D) -> void:
	if plume.get_surface_count():
		plume.clear_surfaces()
	for shot in shots:
		var flying := t > shot.start and t < shot.end
		shot.model.visible = flying
		if t <= shot.start or t >= shot.end + SMOKE_LIFE:
			continue
		var age := t - shot.burst
		if age >= 0 and age < .85:
			var p := shot.destination(shot.burst)
			var radius := maxf(38, camera.position.distance_to(p) * .027)
			_billboard(p, camera, radius, age, 3)
		var head := minf(t, shot.end)
		var tip := shot.point(head)
		var direction := shot.point(head - .01).direction_to(tip)
		if flying and not direction.is_zero_approx():
			shot.model.look_at_from_position(tip, tip + direction, camera.basis.y)
			_motor(tip - direction * 1.65, direction, camera, t - shot.start)
		_trail(shot, t, head, camera)

func _edge(p: Vector3, across: Vector3, v: float, age: float, layer: float) -> void:
	for edge in 2:
		plume.surface_set_uv(Vector2(edge, v))
		plume.surface_set_uv2(Vector2(age, layer))
		plume.surface_add_vertex(p + (2 * edge - 1) * across)

func _motor(p: Vector3, direction: Vector3, camera: Camera3D, age: float) -> void:
	# A narrow exhaust jet and a camera-facing bloom, also visible from directly aft.
	var scale := maxf(1, camera.position.distance_to(p) * .006)
	var side := direction.cross(camera.position - p).normalized()
	plume.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	_edge(p, side * .28 * scale, 0, age, 1)
	_edge(p - direction * 6 * scale, side * .65 * scale, 1, age, 1)
	plume.surface_end()
	_billboard(p, camera, scale, age, 2)

func _billboard(p: Vector3, camera: Camera3D, radius: float, age: float, layer: float) -> void:
	plume.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	_edge(p - camera.basis.y * radius, camera.basis.x * radius, 0, age, layer)
	_edge(p + camera.basis.y * radius, camera.basis.x * radius, 1, age, layer)
	plume.surface_end()

func _trail(shot: Shot, t: float, head: float, camera: Camera3D) -> void:
	var tail := maxf(shot.start, t - SMOKE_LIFE)
	plume.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 49:
		var sample_time := lerpf(tail, head, i / 48.0)
		var p := shot.point(sample_time)
		var age := (t - sample_time) / SMOKE_LIFE
		var drift := Vector3(4, 6, 0) * age * age
		var axis := shot.point(sample_time + .005) - shot.point(sample_time - .005)
		var across := axis.cross(camera.position - p).normalized()
		var width := .32 + 6 * age + .00095 * camera.position.distance_to(p)
		_edge(p + drift, across * width, (sample_time - shot.start) * 32, age, 0)
	plume.surface_end()

func _whoosh() -> AudioStreamWAV:
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 22050
	var data := PackedByteArray()
	data.resize(clip.mix_rate * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 72
	var rumble := 0.0
	for i in clip.mix_rate:
		var t := float(i) / clip.mix_rate
		var hiss := rng.randf_range(-1, 1)
		rumble += (hiss - rumble) * lerpf(.22, .025, t)
		var pulse := rumble * 1.6 + hiss * .24 * exp(-6 * t) + .28 * sin(490 * t - 180 * t*t)
		var envelope := smoothstep(0, .012, t) * (1 - smoothstep(.04, 1, t))
		data.encode_s16(2*i, int(25000 * tanh(pulse) * envelope))
	clip.data = data
	return clip
