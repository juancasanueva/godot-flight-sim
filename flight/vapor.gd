extends MeshInstance3D
## Leave a strip in world space, not in the turning aircraft's local frame.

const LIFE := 4.0
const INTERVAL := 1.0 / 30.0
const BREEZE := Vector3(-1.6, 0.0, 0.55)
var wind := Vector3.ZERO
var humidity := 0.0
var trail_tip := Vector3.ZERO
var advection := Vector3.ZERO
var ribbon := ImmediateMesh.new()
var paint := ShaderMaterial.new()
var elapsed := 0.0
var history: Array[Dictionary] = []

func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	mesh = ribbon
	paint.shader = preload("res://flight/vapor.gdshader")
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func clear() -> void:
	elapsed = 0.0
	advection = Vector3.ZERO
	history.clear()
	ribbon.clear_surfaces()

func condensation(plane: RefCounted) -> float:
	var load_factor := maxf(absf(plane.roll), 1.15 * absf(plane.pitch))
	if plane.aero: # From three g on, and full at seven.
		load_factor = clampf((plane.aero.load - 1.7) / 4.8, 0, 1.2)
	# Damp air brings the veil on earlier, but straight flight stays clear.
	var wet := clampf(humidity, 0.0, 1.0)
	var turn := smoothstep(.27-.14*wet, 1.12-.32*wet, load_factor)
	return turn * smoothstep(95-20*wet, 220-52*wet, plane.speed) * (.78+.22*wet)

func advance(plane: RefCounted, camera: Camera3D, dt: float, night: bool) -> void:
	elapsed += dt
	advection += (BREEZE + wind) * dt
	var strength := condensation(plane)
	while not history.is_empty() and elapsed - history.back().time > LIFE:
		history.pop_back()
	if strength == 0 and history.is_empty():
		advection = Vector3.ZERO
		if ribbon.get_surface_count() > 0:
			ribbon.clear_surfaces()
		return
	# Keep a live endpoint between samples. Measure wind since each emission
	# so a gust carries the whole existing wake, without teleporting it.
	if history.size() < 2 or history[0].time - history[1].time >= INTERVAL - 0.0001:
		history.push_front({})
	history[0] = {"pose": Transform3D(plane.attitude(), plane.position),
		"time": elapsed, "alpha": strength, "offset": advection, "tip": trail_tip}
	# Stop extending the strip once the last visible sample fades.
	if strength == 0 and not history.any(func(s): return s.alpha > 0):
		clear()
		return
	redraw(camera,night)

func redraw(camera: Camera3D, night: bool) -> void:
	ribbon.clear_surfaces()
	if history.size() < 2:
		return
	var color := Color("587199") if night else Color("def2ff")
	for side in [-1.0,1.0]:
		ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, paint)
		var previous := camera.global_basis.x
		for point in history:
			var pose: Transform3D = point.pose
			var age: float = (elapsed - point.time) / LIFE
			var anchor: Vector3 = point.tip
			var tip := pose * Vector3(anchor.x * side, anchor.y, anchor.z)
			tip += advection - point.offset
			var swirl: float = point.time * 8.0 + age * 5.0
			tip += pose.basis * Vector3(side * cos(swirl), sin(swirl), 0.0) * age * 1.42
			tip.y -= 2.4 * age
			var across := pose.basis.z.cross(camera.global_position - tip)
			across = across.normalized() if across.length_squared() > 0.0001 else previous
			if across.dot(previous) < 0:
				across = -across
			previous = across
			var width := 0.12 + age * (3.15 + 0.55 * sin(swirl))
			color.a = point.alpha * 0.54 * (1.0 - age) * (1.0 - age)
			ribbon.surface_set_color(color)
			ribbon.surface_set_uv(Vector2(0,age))
			ribbon.surface_add_vertex(tip - across * width)
			ribbon.surface_set_uv(Vector2(1,age))
			ribbon.surface_add_vertex(tip + across * width)
		ribbon.surface_end()
