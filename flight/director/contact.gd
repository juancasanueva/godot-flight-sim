extends Node
## Works out once, for the aircraft on show, how much of each part of the hall's light still reaches
## the floor around it. Two cameras measure its underside and its back; a drawing follows rays past them.
signal changed

const SPAN := 36.0 # Metres of floor, around the middle of the hall.
const HEIGHTS := 1024
const SIDE := 768
const STRIPS := 8 # The rays are spread over some frames.
const GAUGES := 3 << 16 # Layers of the two cards that read the depth; no other camera may see them.
const FLOOR := -2.0
const TOP := 6.0

var sheet: Texture2D
var _looks: Array[SubViewport] = []
var _rays: SubViewport
var _soft: SubViewport
var _strip: ColorRect
var _step := -1
var _drawn := -1


## `world` is the hall's own, `seen` the layers of what throws the shadow.
func prepare(world: World3D, seen: int, lamps: PackedVector3Array, views: Texture2D) -> void:
	for up in [true, false]:
		var gauge_layer := 1 << (16 if up else 17)
		var look := SubViewport.new()
		look.size = Vector2i(HEIGHTS, HEIGHTS)
		look.world_3d = world
		look.use_hdr_2d = true
		look.positional_shadow_atlas_size = 0
		look.render_target_update_mode = SubViewport.UPDATE_DISABLED
		var lens := Camera3D.new()
		lens.projection = Camera3D.PROJECTION_ORTHOGONAL
		lens.size = SPAN
		lens.near = .001
		lens.far = TOP - FLOOR
		lens.position.y = FLOOR if up else TOP
		lens.rotation.x = PI / 2 if up else -PI / 2
		lens.cull_mask = seen | gauge_layer
		lens.environment = Environment.new()
		lens.environment.background_mode = Environment.BG_COLOR
		lens.environment.background_color = Color.BLACK
		look.add_child(lens)
		var card := MeshInstance3D.new()
		card.mesh = QuadMesh.new()
		card.layers = gauge_layer
		card.extra_cull_margin = 16000
		card.position.z = -1
		card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var gauge := ShaderMaterial.new()
		gauge.shader = preload("res://flight/director/hall/height.gdshader")
		gauge.set_shader_parameter("up", up)
		card.material_override = gauge
		lens.add_child(card)
		add_child(look)
		_looks.append(look)
	_rays = SubViewport.new()
	_soft = SubViewport.new()
	_strip = ColorRect.new()
	var follow := _drawing(_rays, preload("res://flight/director/hall/rays.gdshader"), _strip)
	follow.set_shader_parameter("under", _looks[0].get_texture())
	follow.set_shader_parameter("over", _looks[1].get_texture())
	follow.set_shader_parameter("lamps", lamps)
	follow.set_shader_parameter("lamp_count", lamps.size())
	follow.set_shader_parameter("views", views)
	_rays.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	var blur := _drawing(_soft, preload("res://flight/director/hall/soften.gdshader"), ColorRect.new())
	blur.set_shader_parameter("sharp", _rays.get_texture())
	sheet = _soft.get_texture()


func _drawing(where: SubViewport, how: Shader, card: ColorRect) -> ShaderMaterial:
	where.size = Vector2i(SIDE, SIDE)
	where.disable_3d = true
	where.transparent_bg = true
	where.render_target_update_mode = SubViewport.UPDATE_DISABLED
	card.size = Vector2(SIDE, SIDE)
	var made := ShaderMaterial.new()
	made.shader = how
	card.material = made
	where.add_child(card)
	add_child(where)
	return made


## Starts over, for an aircraft that stands ready.
func refresh() -> void:
	_step = 0


func advance() -> void:
	# Each step waits until the one before it was drawn.
	var now := Engine.get_frames_drawn() if DisplayServer.get_name() != "headless" else Engine.get_process_frames()
	if _step < 0 or _drawn == now:
		return
	_drawn = now
	if _step == 0:
		for look in _looks:
			look.render_target_update_mode = SubViewport.UPDATE_ONCE
	elif _step <= STRIPS:
		_strip.position.y = floorf(SIDE * (_step - 1.0) / STRIPS)
		_strip.size.y = ceilf(float(SIDE) / STRIPS)
		_rays.render_target_update_mode = SubViewport.UPDATE_ONCE
	elif _step == STRIPS + 1:
		_soft.render_target_update_mode = SubViewport.UPDATE_ONCE
	else:
		_step = -2
		changed.emit()
	_step += 1
