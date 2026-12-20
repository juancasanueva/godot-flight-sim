extends MeshInstance3D
## Reconstruct exhaust ice from the flight recorder, not the current heading.
## The mesh is a sibling of the aircraft so cockpit views keep it in sight.

const Stands := preload("res://scenery/airport/apron/stands.gd")
const Vapor := preload("res://flight/vapor.gd")
const ICE_BASE := 2800.0
const ICE_FULL := 3320.0
const NACELLE := Vector3(-5.94, 1.91, -.67)
const CRUISE := 235.0
const STREAM := 74.0
const LANES := [
	[Vector3(4000, 8850, 14000), -1.78, 9000.0],
	[Vector3(-8100, 10400, 5500), .54, -31000.0],
	[Vector3(6000, 9600, -6900), 2.64, 49000.0],
]

var elapsed := 0.0
var airways := MeshInstance3D.new()
var airliners: Array[Node3D] = []
var paint := ShaderMaterial.new()


func setup(livery: ShaderMaterial) -> void:
	add_child(airways)
	paint.shader = preload("res://flight/contrails.gdshader")
	for layer in [self, airways]:
		layer.mesh = ImmediateMesh.new()
		layer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in LANES.size():
		var jet := Stands.AIRLINER.instantiate()
		var skin: MeshInstance3D = jet.get_child(0)
		skin.material_override = livery
		skin.set_instance_shader_parameter("airline", Stands.PAINT[i])
		skin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		skin.visibility_range_end = 37000
		jet.rotation.y = LANES[i][1]
		add_child(jet)
		airliners.append(jet)


func clear() -> void:
	mesh.clear_surfaces()


func present(cinema: RefCounted, effects: Node3D, camera: Camera3D, night: float) -> void:
	var duration: float = maxf(0, cinema.history.size() - 1) / cinema.tick_rate
	var source := duration
	if cinema.replay:
		source = cinema.edit.original_time(cinema.play_time) if cinema.edit else cinema.play_time
	# Keep overflights on physics time across a retry or aircraft swap. Scrub
	# relative to the live endpoint without advancing the simulation clock.
	var now := elapsed - (duration - source)
	var color := Color(.96, .98, 1).lerp(Color(.09, .12, .19), night)
	_overflights(camera.global_position, now, color)
	clear()
	if source <= 0.0:
		return
	var end: float = source * cinema.tick_rate
	var stride := maxi(1, roundi(cinema.tick_rate * .1))
	var poses: Array[Transform3D] = [effects.get_parent().transform]
	var ages := PackedFloat32Array([0.0])
	var high := poses[0].origin.y > ICE_BASE
	var tick := maxi(0, ceili(end) - stride)
	while true:
		var i: int = (cinema.cursor + tick) % cinema.history.size()
		var p: Vector4 = cinema.history[i]
		var a: Vector4 = cinema.attitudes[i]
		var basis := Basis.from_euler(Vector3(a.x, a.y, a.z))
		poses.append(Transform3D(basis, Vector3(p.x, p.y, p.z)))
		ages.append((end - tick) / cinema.tick_rate)
		high = high or p.y > ICE_BASE
		if tick == 0:
			break
		tick = maxi(0, tick - stride)
	if not high:
		return
	var plume: MeshInstance3D = effects.plume
	var outlet := plume.position + Vector3.FORWARD * plume.get_aabb().size.z * .5
	_emit(mesh, camera.global_position, poses, ages, outlet, effects.trim.twin, now, color, cinema.SECONDS)


func _overflights(eye: Vector3, now: float, color: Color) -> void:
	airways.mesh.clear_surfaces()
	for i in airliners.size():
		var jet := airliners[i]
		# Loop beyond the visible span; include the full wake in the margin.
		var distance := fposmod(now * CRUISE + LANES[i][2] + 51000.0, 120000.0) - 51000.0
		jet.position = LANES[i][0] - jet.basis.z * distance
		if jet.position.distance_to(eye) > 36000.0 + STREAM * CRUISE:
			continue
		# Sample at fixed emission instants so the wake does not travel
		# down the airway with the plane as it twists and settles.
		var poses: Array[Transform3D] = [jet.transform]
		var ages := PackedFloat32Array([0.0])
		var phase := fposmod(now, .5)
		for step in int(STREAM * 2) + 1:
			var age := minf(STREAM, phase + step * .5)
			poses.append(Transform3D(jet.basis, jet.position + jet.basis.z * age * CRUISE))
			ages.append(age)
		_emit(airways.mesh, eye, poses, ages, NACELLE, true, now, color, STREAM)


func _emit(ribbon: ImmediateMesh, eye: Vector3, poses: Array[Transform3D], ages: PackedFloat32Array,
		outlet: Vector3, twin: bool, now: float, color: Color, life: float) -> void:
	for engine in (2 if twin else 1):
		var previous := Vector3.UP
		ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, paint)
		for i in poses.size():
			var age := ages[i]
			var fraction := age / life
			var pose := poses[i]
			var stamp := now - age
			var curl := sin(stamp * 1.8) + .5 * sin(stamp * 4.3)
			var point := pose * outlet + Vapor.BREEZE * age
			point.y += (curl * .17 - .54) * age
			var across := pose.basis.z.cross(eye - point).normalized()
			if across.is_zero_approx():
				across = previous
			if across.dot(previous) < 0:
				across = -across
			previous = across
			var width := 1.5 + pow(age, .78) * (2.1 + .26 * curl)
			# Preserve the narrow core of distant, subpixel jets.
			var distance := eye.distance_to(point)
			width = maxf(width, distance * .0012)
			var density := smoothstep(ICE_BASE, ICE_FULL, pose.origin.y)
			density *= smoothstep(.02, .38, age) * (1.0 - smoothstep(.18, 1.0, fraction))
			density *= 1.0 - smoothstep(21000, 36000, distance)
			color.a = .84 * density
			ribbon.surface_set_color(color)
			ribbon.surface_set_uv(Vector2(0, stamp))
			ribbon.surface_add_vertex(point - across * width)
			ribbon.surface_set_uv(Vector2(1, stamp))
			ribbon.surface_add_vertex(point + across * width)
		ribbon.surface_end()
		outlet.x = -outlet.x
