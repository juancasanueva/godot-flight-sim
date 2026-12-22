extends Node3D
## Night dress of the Eiffel Tower: two rotating searchlights, and a glitter
## of flash bulbs for the first minute of every three.

const BULBS := 2600
const TURN := 24.0 # Seconds for one sweep of the beacon.
const SHOW := 60.0
const PERIOD := 180.0
const REACH := 5200.0

var _glitter := ShaderMaterial.new()
var _glow := ShaderMaterial.new()
var _beacon := Node3D.new()
var _bulbs := MultiMeshInstance3D.new()
var _night := false


func setup(section: Array) -> void:
	name = "NightDress"
	_glitter.shader = preload("res://scenery/paris/life/sparkle.gdshader")
	_glow.shader = preload("res://scenery/paris/life/beam.gdshader")
	var bulbs := MultiMesh.new()
	bulbs.transform_format = MultiMesh.TRANSFORM_3D
	bulbs.use_custom_data = true
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	bulbs.mesh = quad
	bulbs.instance_count = BULBS
	var rng := RandomNumberGenerator.new()
	rng.seed = 1889
	for i in BULBS:
		bulbs.set_instance_transform(i, Transform3D(Basis.IDENTITY, _bulb(section, rng)))
		bulbs.set_instance_custom_data(i, Color(rng.randf(), 0, 0))
	_bulbs.multimesh = bulbs
	_bulbs.material_override = _glitter
	_bulbs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bulbs)
	_beacon.position.y = 309.0
	add_child(_beacon)
	for side in 2:
		var ray := MeshInstance3D.new()
		ray.mesh = _cone()
		ray.material_override = _glow
		ray.rotation.y = side * PI
		ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_beacon.add_child(ray)
	set_night(false)


# Along the edges of the four legs, then up the single shaft.
static func _bulb(section: Array, rng: RandomNumberGenerator) -> Vector3:
	var h := 276.0 * pow(rng.randf(), 1.35) + 4.0
	var i := 2
	while i < section.size() - 2 and section[i] < h:
		i += 2
	var w: float = remap(h, section[i - 2], section[i], section[i - 1], section[i + 1]) + 0.8
	var leg := lerpf(19.0, 9.0, h / 116.0) if h < 116.0 else 2.0 * w
	var x := w - rng.randf() * leg
	var p := Vector2(x, w) if rng.randf() < 0.6 else Vector2(w - (0.0 if rng.randf() < 0.5 else leg), w)
	if rng.randf() < 0.5:
		p = Vector2(p.y, p.x)
	return Vector3(p.x * (1 if rng.randf() < 0.5 else -1), h, p.y * (1 if rng.randf() < 0.5 else -1))


static func _cone() -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	const SIDES := 20
	const RINGS := 6
	for i in RINGS + 1:
		var t := float(i) / RINGS
		var radius := 1.0 + 74.0 * t
		for j in SIDES + 1:
			var a := TAU * j / SIDES
			surface.set_uv(Vector2(t, float(j) / SIDES))
			surface.set_normal(Vector3(0, cos(a), sin(a)))
			surface.add_vertex(Vector3(REACH * t, 60.0 * t + radius * cos(a), radius * sin(a)))
	for i in RINGS:
		for j in SIDES:
			var k := i * (SIDES + 1) + j
			for index in [k, k + 1, k + SIDES + 1, k + 1, k + SIDES + 2, k + SIDES + 1]:
				surface.add_index(index)
	return surface.commit()


func set_night(on: bool) -> void:
	_night = on
	visible = on
	_glow.set_shader_parameter("strength", 1.0 if on else 0.0)


func seek(seconds: float) -> void:
	_beacon.rotation.y = -fposmod(seconds / TURN, 1.0) * TAU
	var t := fposmod(seconds, PERIOD)
	_bulbs.visible = t < SHOW
	_glitter.set_shader_parameter("seconds", t)
	_glitter.set_shader_parameter("strength", smoothstep(0.0, 1.5, t) * (1.0 - smoothstep(SHOW - 1.5, SHOW, t)))
