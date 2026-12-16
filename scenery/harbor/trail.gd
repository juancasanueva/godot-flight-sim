extends MeshInstance3D
## Store stern poses in world space. Only the short bow wave turns with the hull.

const SAMPLES := 49
var history: Array[Transform3D] = []
var ribbon := ImmediateMesh.new()
var size: Vector3
var timer := 0.0

func setup(hull: MeshInstance3D, material: ShaderMaterial, route: RefCounted) -> void:
	name = "Trail"
	size = hull.mesh.get_aabb().size
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	top_level = true
	mesh = ribbon
	material_override = material
	hull.add_child(self)
	# Pre-roll the same circuit on launch. Stagger the one-second updates
	# so a single frame never needs to rebuild the whole fleet's ribbons.
	timer = fmod(hull.get_index()*0.618, 1.0)
	for i in SAMPLES:
		history.append(_stern(route.sample(i+timer)))
	_draw()

func _stern(pose: Transform3D) -> Transform3D:
	pose.origin += pose.basis.z * size.z * 0.4
	return pose

func record(route: RefCounted, dt: float) -> void:
	timer += dt
	if timer < 0:
		# Stepping backward across a sample boundary restores the older
		# stern ribbon from the same analytic route used on first load.
		timer = fposmod(timer,1.0)
		for i in SAMPLES:
			history[i] = _stern(route.sample(i+timer))
		_draw()
		return
	if timer < 1:
		return
	var count := mini(floori(timer), SAMPLES)
	timer = fmod(timer,1.0)
	for i in range(count-1,-1,-1):
		history.push_front(_stern(route.sample(i+timer)))
		history.pop_back()
	_draw()

func _draw() -> void:
	ribbon.clear_surfaces()
	# Subdivide across the strip so a long swell cannot cut through it.
	var strips := ceili(size.x / 7.0)
	for j in strips:
		ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in history.size():
			var age := float(i)/(SAMPLES-1)
			var point := history[i]
			var width := size.x * (0.67 + 1.8*age)
			for edge in 2:
				var u := float(j+edge)/strips
				ribbon.surface_set_uv(Vector2(u, age))
				ribbon.surface_add_vertex(point.origin + point.basis.x * (2*u-1)*width)
		ribbon.surface_end()
