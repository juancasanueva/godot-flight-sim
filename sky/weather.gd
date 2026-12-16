extends Node3D

var sunlight := DirectionalLight3D.new()
var atmosphere := ShaderMaterial.new()
var ocean := ShaderMaterial.new()
var cloud_tops := ShaderMaterial.new()
var ground: ShaderMaterial
var marine := ShaderMaterial.new()
var env := Environment.new()

func _ready() -> void:
	var field := noise_field()
	atmosphere.shader = preload("res://sky/pacific.gdshader")
	atmosphere.set_shader_parameter("field", field)
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env.sky.sky_material = atmosphere
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.84
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_white = 5
	env.glow_enabled = true
	env.glow_intensity = 0.64
	env.glow_bloom = 0.023
	env.fog_enabled = true
	env.fog_density = 0.000046
	env.fog_sky_affect = 0
	env.fog_sun_scatter = 0.13
	env.adjustment_enabled = true
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.0
	env.volumetric_fog_length = 4100.0
	env.volumetric_fog_detail_spread = 1.25
	env.volumetric_fog_anisotropy = 0.32
	env.volumetric_fog_temporal_reprojection_amount = 0.68
	env.ssao_enabled = true
	env.ssao_radius = 1.5
	env.ssao_intensity = 1.8
	var weather := WorldEnvironment.new()
	weather.environment = env
	add_child(weather)

	var bank := FogVolume.new()
	bank.size = Vector3(8100, 340, 3650)
	bank.position = Vector3(-1250, 143, -140)
	marine.shader = preload("res://sky/marine.gdshader")
	marine.set_shader_parameter("field", field)
	bank.material = marine
	add_child(bank)

	add_child(sunlight)
	sunlight.shadow_enabled = true
	sunlight.directional_shadow_max_distance = 2300
	sunlight.directional_shadow_split_1 = 0.022
	sunlight.directional_shadow_split_2 = 0.11
	sunlight.directional_shadow_split_3 = 0.37
	sunlight.directional_shadow_blend_splits = true
	sunlight.shadow_bias = 0.023

	ocean.shader = preload("res://sky/ocean.gdshader")
	ocean.set_shader_parameter("field", field)
	var sea := MeshInstance3D.new()
	var surface := PlaneMesh.new()
	surface.size = Vector2(140000, 140000)
	surface.subdivide_width = 319
	surface.subdivide_depth = 319
	sea.extra_cull_margin = 2.0
	surface.material = ocean
	sea.mesh = surface
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sea)
	# Looking down above cloud base hits terrain, not the sky pass.
	var layer := MeshInstance3D.new()
	layer.mesh = PlaneMesh.new()
	layer.mesh.size = Vector2(130000, 130000)
	layer.position.y = 1350
	layer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cloud_tops.shader = preload("res://sky/cloud_tops.gdshader")
	cloud_tops.set_shader_parameter("field", field)
	layer.material_override = cloud_tops
	add_child(layer)
	set_sun(9.0, true)

func light_ground(material: ShaderMaterial) -> void:
	ground = material
	ground.set_shader_parameter("field", atmosphere.get_shader_parameter("field"))
	ground.set_shader_parameter("sun", atmosphere.get_shader_parameter("sun"))

func set_sun(degrees: float, morning := false, night := false) -> void:
	var direction := Vector3(1, 0, 0.73) if morning else Vector3(-1, 0, 0.25)
	direction = direction.normalized()
	direction.y = tan(deg_to_rad(degrees))
	direction = direction.normalized()
	sunlight.look_at(-direction)
	var warmth := smoothstep(4.0, 40.0, degrees)
	sunlight.light_color = Color("ffb287").lerp(Color("fff7ec"), warmth)
	sunlight.light_energy = lerpf(1.86, 2.9, warmth)
	env.tonemap_exposure = lerpf(0.93, 0.72, warmth)
	env.fog_light_color = Color("aea6b6").lerp(Color("94adc7"), warmth)
	env.adjustment_saturation = lerpf(1.09, 1.02, warmth)
	env.adjustment_contrast = lerpf(1.045, 1.025, warmth)
	env.glow_intensity = 0.78 if night else 0.64
	env.glow_bloom = 0.0 if night else 0.023
	env.fog_sun_scatter = 0.01 if night else 0.13
	if night:
		sunlight.light_color = Color("98baf9")
		sunlight.light_energy = 0.26
		env.fog_light_color = Color("283654")
		env.tonemap_exposure = 0.91
		env.adjustment_contrast = 1.0
	for material in [atmosphere, ocean, cloud_tops, marine, ground]:
		if material:
			material.set_shader_parameter("night", float(night))
	atmosphere.set_shader_parameter("sun", direction)
	ocean.set_shader_parameter("sun", direction)
	cloud_tops.set_shader_parameter("sun", direction)
	if ground:
		ground.set_shader_parameter("sun", direction)

func noise_field() -> ImageTexture:
	# Two adjacent volume slices packed into RG, independent wave noise in B.
	var rng := RandomNumberGenerator.new()
	rng.seed = 3712
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGBA8)
	for y in 256:
		for x in 256:
			image.set_pixel(x, y, Color(rng.randf(), 0, rng.randf()))
	for y in 256:
		for x in 256:
			var c := image.get_pixel(x, y)
			c.g = image.get_pixel((x+37)%256, (y+17)%256).r
			image.set_pixel(x, y, c)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
