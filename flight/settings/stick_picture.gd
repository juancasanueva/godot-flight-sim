extends SubViewport
## The controller as a model under studio lights. It leans, turns and presses with the real one,
## shows its parts in use, and comes round to the side of the part being changed.

const Hud := preload("res://flight/hud.gd")
const MODELS := {"Stick": "res://models/controls/stick.glb", "Gamepad": "res://models/controls/gamepad.glb"}
const PRESSED := Color("94e2e0")
const GLOW := preload("res://flight/settings/glow.gdshader")
## Where the camera stands: turn around the model, height angle, distance, and what it looks at.
const VIEWS := {"Stick": [.62, .40, 8.5, Vector3(0, 1.36, 0)], "Gamepad": [0.0, .92, 5.0, Vector3(0, .5, .15)]}
## Parts on the far side, with the turn that shows them.
const TURNS := {"Side": -.85, "Trigger": 1.35, "Pinky": 1.75, "HatSide": .9, "Wheel": .9, "ShoulderLeft": .25, "ShoulderRight": -.25}
const LEAN := .23
var camera := Camera3D.new()
var model: Node3D
var kind := ""
var _rest := {}
var _gold := _glow(Hud.GOLD)
var _teal := _glow(PRESSED)
var _turn := 0.0
var _shown := {} # Movement of each part, eased.

func _init() -> void:
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_2X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0d1925")
	env.sky = Sky.new()
	env.sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.sky.sky_material = _studio()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_energy = .55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.15
	env.ssao_enabled = true
	env.ssao_radius = .35
	env.ssao_intensity = 2.5
	world.environment = env
	add_child(world)
	_light(Vector3(-4, 7, 5), Color("fff8f0"), 1.7, true)
	_light(Vector3(6, 3, -4), Color("9cccff"), 2.6, false)
	_light(Vector3(-6, 2, -5), Color("ffeeda"), 1.1, false)
	camera.fov = 24
	add_child(camera)

func _light(from: Vector3, tint: Color, energy: float, shadow: bool) -> void:
	var lamp := DirectionalLight3D.new()
	lamp.light_color = tint
	lamp.light_energy = energy
	lamp.shadow_enabled = shadow
	lamp.light_angular_distance = 2.5
	lamp.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	lamp.directional_shadow_max_distance = 16
	lamp.look_at_from_position(from, Vector3.ZERO)
	add_child(lamp)

static func _glow(tint: Color) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = GLOW
	material.set_shader_parameter("tint", tint)
	return material

## Soft boxes above and at the sides, for the plastic to reflect.
static func _studio() -> PanoramaSkyMaterial:
	var image := Image.create(128, 64, false, Image.FORMAT_RGBF)
	for y in 64:
		for x in 128:
			var shade := lerpf(.42, .05, smoothstep(0, 40, y))
			image.set_pixel(x, y, Color(shade * .9, shade, shade * 1.1))
	for box in [[Rect2i(10, 12, 22, 18), 3.2], [Rect2i(58, 6, 30, 8), 2.4], [Rect2i(100, 18, 8, 24), 1.8]]:
		image.fill_rect(box[0], Color(1, .98, .94) * box[1])
	var sky := PanoramaSkyMaterial.new()
	sky.panorama = ImageTexture.create_from_image(image)
	return sky

func show_kind(which: String) -> void:
	if which == kind:
		return
	kind = which
	if model:
		model.queue_free()
	model = load(MODELS[which]).instantiate()
	add_child(model)
	_rest.clear()
	_shown.clear()
	for part in model.find_children("*", "MeshInstance3D", true, false):
		_rest[String(part.name)] = part
		part.set_meta("rest", part.transform)
		_grain(part)
	_turn = VIEWS[which][0]

## The fine texture of moulded plastic, which needs no coordinates on the model.
static func _grain(part: MeshInstance3D) -> void:
	for i in part.mesh.get_surface_count():
		var material := part.mesh.surface_get_material(i) as StandardMaterial3D
		if material.resource_name not in ["Moulded shell", "Control plate", "Soft rubber"] or material.normal_enabled:
			continue
		var noise := FastNoiseLite.new()
		noise.frequency = .16
		var texture := NoiseTexture2D.new()
		texture.width = 256
		texture.height = 256
		texture.seamless = true
		texture.as_normal_map = true
		texture.bump_strength = 2.0
		texture.noise = noise
		material.normal_enabled = true
		material.normal_scale = .22
		material.normal_texture = texture
		material.uv1_triplanar = true
		material.uv1_scale = Vector3.ONE * 2.4

func has_part(part: String) -> bool:
	return _rest.has(part)

## Pose the model. `down` holds how each part moves: x and y of a hat or stick, z of a button.
func pose(axes: Dictionary, down: Dictionary, chosen: String, dt: float) -> void:
	var pace := 1.0 - exp(-dt * 18)
	var view: Array = VIEWS[kind]
	_turn = lerp_angle(_turn, TURNS.get(chosen, view[0]), 1.0 - exp(-dt * 5))
	var aim: Vector3 = view[3]
	camera.look_at_from_position(aim + Basis(Vector3.UP, -_turn) * Vector3(0, sin(view[1]), cos(view[1])) * view[2], aim)
	var moves := down.duplicate()
	if kind == "Stick":
		moves.Grip = Vector3(axes.get(0, 0.0), axes.get(1, 0.0), 0)
		moves.Wheel = Vector3(axes.get(2, 0.0), 0, 0)
	else:
		moves.StickLeft = Vector3(axes.get(0, 0.0), axes.get(1, 0.0), moves.get("StickLeft", Vector3.ZERO).z)
		moves.StickRight = Vector3(axes.get(2, 0.0), axes.get(3, 0.0), moves.get("StickRight", Vector3.ZERO).z)
		moves.TriggerLeft = Vector3(0, 0, maxf(0, axes.get(4, 0.0)))
		moves.TriggerRight = Vector3(0, 0, maxf(0, axes.get(5, 0.0)))
	for part in _rest:
		var target: Vector3 = moves.get(part, Vector3.ZERO)
		var now: Vector3 = _shown.get(part, Vector3.ZERO).lerp(target, pace)
		_shown[part] = now
		var node: MeshInstance3D = _rest[part]
		var rest: Transform3D = node.get_meta("rest")
		node.transform = rest * _movement(part, now)
		node.material_overlay = _teal if down.has(part) and down[part] != Vector3.ZERO else (_gold if part == chosen else null)

## Every part turns about its own origin, with y out of the housing and -z toward its "up".
func _movement(part: String, move: Vector3) -> Transform3D:
	if part == "Wheel":
		return Transform3D(Basis(Vector3.RIGHT, move.x * 1.4))
	if part.begins_with("Trigger"):
		return Transform3D(Basis(Vector3.RIGHT, move.z * .2))
	var lean := Basis(Vector3.RIGHT, move.y * LEAN) * Basis(Vector3.BACK, -move.x * LEAN)
	return Transform3D(lean, Vector3.DOWN * move.z * .024)

## Place of a part in the picture, from 0 to 1.
func place(part: String) -> Vector2:
	var node: MeshInstance3D = _rest[part]
	return camera.unproject_position(node.global_transform * node.mesh.get_aabb().get_center()) / Vector2(size)
