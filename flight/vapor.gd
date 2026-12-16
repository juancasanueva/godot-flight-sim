extends MeshInstance3D
## Leave a strip in world space, not in the turning aircraft's local frame.

const LIFE := 0.64
const INTERVAL := 1.0 / 60.0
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
	history.clear()
	ribbon.clear_surfaces()

func advance(plane: RefCounted, camera: Camera3D, dt: float, night: bool) -> void:
	elapsed += dt
	var strength := smoothstep(0.27, 1.12, absf(plane.roll)) * smoothstep(95, 220, plane.speed)
	while not history.is_empty() and elapsed - history.back().time > LIFE:
		history.pop_back()
	if strength == 0 and history.is_empty():
		if ribbon.get_surface_count() > 0:
			ribbon.clear_surfaces()
		return
	if history.is_empty() or elapsed - history.front().time >= INTERVAL - 0.0001:
		history.push_front({"pose": Transform3D(plane.attitude(), plane.position),
			"time": elapsed, "alpha": strength})
	# Stop extending the strip once the last visible sample fades.
	if strength == 0 and not history.any(func(s): return s.alpha > 0):
		clear()
		return
	ribbon.clear_surfaces()
	if history.size() < 2:
		return
	for side in [-1.0,1.0]:
		ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, paint)
		for point in history:
			var pose: Transform3D = point.pose
			var age: float = (elapsed - point.time) / LIFE
			var tip := pose * Vector3(4.78 * side, 0.0, 2.0)
			tip.y += age * (0.32 * sin(point.time * 17.0) - 0.68)
			var across := pose.basis.z.cross(camera.global_position - tip).normalized()
			if across.dot(pose.basis.x) < 0:
				across = -across
			var width := 0.06 + age * 0.73
			var color := Color("587199") if night else Color("def2ff")
			color.a = point.alpha * 0.56 * (1.0 - age) * (1.0 - age)
			ribbon.surface_set_color(color)
			ribbon.surface_set_uv(Vector2(0,age))
			ribbon.surface_add_vertex(tip - across * width)
			ribbon.surface_set_uv(Vector2(1,age))
			ribbon.surface_add_vertex(tip + across * width)
		ribbon.surface_end()
