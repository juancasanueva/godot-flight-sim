extends Node3D
## Presentation follows the rendered subject (including replay) and camera,
## without taking ownership of flight integration or the simulation clock.

const Wind := preload("res://flight/wind.gd")
var game: Node3D
var wind := Vector3.ZERO
var wetness := 0.0
var quality := 1
const CLOUD_LIMITS := [18,30,44]
var cloud_samples := 30
var lens := ColorRect.new()
var optics := ShaderMaterial.new()
var spray := MultiMeshInstance3D.new()
var mist := ShaderMaterial.new()
var travel := 0.0
var previous := Vector3.ZERO
var contact_strip := -1
var strips: Array[ShaderMaterial] = []

func setup(scene: Node3D) -> void:
	game = scene
	var eye := CameraAttributesPractical.new()
	eye.auto_exposure_enabled = true
	eye.auto_exposure_scale = 0.135
	eye.auto_exposure_speed = 1.65
	eye.auto_exposure_min_sensitivity = 75
	eye.auto_exposure_max_sensitivity = 145
	game.camera.attributes = eye
	for mat in game.airport.pavement:
		if not mat.get_shader_parameter("taxi"):
			strips.append(mat)
	var env: Environment = game.weather.env
	env.ssao_detail = 0.87
	env.ssao_light_affect = 0.35
	env.ssao_radius = 1.9
	env.ssao_intensity = 2.2
	optics.shader = preload("res://sky/immersion/lens.gdshader")
	lens.material = optics
	lens.z_index = -100
	lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(lens)
	lens.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = QuadMesh.new()
	batch.instance_count = 132
	for i in batch.instance_count:
		batch.set_instance_transform(i, Transform3D.IDENTITY)
	spray.multimesh = batch
	mist.shader = preload("res://sky/immersion/spray.gdshader")
	mist.set_shader_parameter("field", game.weather.atmosphere.get_shader_parameter("field"))
	spray.material_override = mist
	spray.extra_cull_margin = 30
	spray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	spray.visible = false
	add_child(spray)
	set_quality(quality)

func set_quality(index: int) -> void:
	quality = clampi(index,0,2)
	var sky = game.weather
	set_cloud_samples(CLOUD_LIMITS[quality])
	sky.env.ssao_enabled = quality > 0
	sky.set_shadow_ranges(quality)
	sky.rain.multimesh.visible_instance_count = [2200,3600,4400][quality]
	optics.set_shader_parameter("taps", 6 if quality == 2 else 4)
	lens.visible = quality > 0

func set_cloud_samples(count: int) -> void:
	cloud_samples = clampi(count, [12,16,22][quality], CLOUD_LIMITS[quality])
	for mat in [game.weather.atmosphere, game.weather.cloud_tops]:
		mat.set_shader_parameter("samples", cloud_samples)

func update(dt: float) -> void:
	var sky = game.weather
	var p: Vector3 = game.jet.global_position
	var speed: float = game.cinema.proxy.speed if game.cinema.replay else game.plane.speed
	sky.survey = game.flight_bounds if not game.bay.stream else Rect2(-1e6, -1e6, 2e6, 2e6)
	sky.visibility_at(game.camera.global_position)
	var rain: float = sky.local_rain_at(game.camera.global_position)
	wind = Wind.new(sky,p).velocity
	# In the cockpit the water on the glass is in focus, not the distant streaks.
	sky.drops.set_shader_parameter("intensity", rain * (0.32 if game.panel.is_visible_in_tree() else 0.88))
	if rain > 0:
		var streak: Vector3 = wind + game.jet.global_basis.z * speed
		sky.drops.set_shader_parameter("streak", streak+Vector3.DOWN*21)
	# Integrate distance, not speed*TIME: acceleration must never teleport drops.
	travel += dt*(0.053 + speed*0.0034)
	game.panel.glass.set_shader_parameter("travel", travel)
	game.panel.glass.set_shader_parameter("airspeed", speed)
	game.panel.glass.set_shader_parameter("rain", sky.local_rain_at(p))
	_reflection(sky.ocean, p)
	_runway(p,speed)
	_camera(dt,speed)

func _reflection(ocean: ShaderMaterial, p: Vector3) -> void:
	# The displayed jet already includes replay, bank and wing sweep.
	if quality == 0 or not game.jet.visible or p.y > 180.0:
		ocean.set_shader_parameter("aircraft_tip", Vector3.ZERO)
		return
	ocean.set_shader_parameter("aircraft_origin", p)
	ocean.set_shader_parameter("aircraft_right", game.jet.global_basis.x)
	ocean.set_shader_parameter("aircraft_aft", game.jet.global_basis.z)
	ocean.set_shader_parameter("aircraft_tip", game.effects.trim.starboard.position)

func _runway(p: Vector3, speed: float) -> void:
	var airport = game.airport
	var sky = game.weather
	var sample_at: Vector3 = p if game.regional_city else airport.world(airport.STRIPS[0][0],0)
	for site in game.regional_fields:
		if Vector2(p.x,p.z).distance_squared_to(site.ramp) < 5000.0*5000.0:
			sample_at = p
			break
	var surface := snappedf(sky.rain_at(sample_at),0.025)
	if surface != wetness:
		wetness = surface
		for mat in airport.pavement:
			mat.set_shader_parameter("wetness",wetness)
	var lamps: bool = wetness > 0 or sky.night_amount > 0.5
	if airport.lights.visible != lamps:
		airport.set_lamps(lamps)
	var height: float = p.y - game.runway.FLOOR
	var strip: int = airport.active_strip_index(p) if height < 14 else -1
	if strip != contact_strip:
		if contact_strip >= 0:
			strips[contact_strip].set_shader_parameter("contact",Vector3.ZERO)
		contact_strip = strip
	if strip >= 0:
		strips[strip].set_shader_parameter("contact", p)
	spray.visible = strip >= 0 and absf(height) < 0.6 and wetness > 0 and speed > 8
	if spray.visible:
		spray.global_transform = game.jet.global_transform
		mist.set_shader_parameter("speed",speed)
		mist.set_shader_parameter("strength",wetness*smoothstep(8,55,speed))
		mist.set_shader_parameter("night",sky.night_amount)

func _camera(dt: float, speed: float) -> void:
	var camera: Camera3D = game.camera
	var forward := -camera.global_basis.z
	var delta := camera.global_basis.inverse()*(forward-previous)
	previous = forward
	if not lens.visible:
		return
	var moving: bool = (game.state == game.FLYING or game.cinema.replay) and not game.cinema.photo and not game.panel.is_sharp()
	var blur := Vector2.ZERO
	var rush := 0.0
	if moving and dt > 0 and delta.length_squared() < 0.01:
		blur = Vector2(delta.x,-delta.y).limit_length(1.2*dt)*(0.004/dt)
		rush = smoothstep(45,305,speed)*forward.dot(-game.jet.global_basis.z)*0.024
	optics.set_shader_parameter("pan",blur)
	optics.set_shader_parameter("rush",rush)
	var sky = game.weather
	var sun: Vector3 = sky.direction
	var glint: float = (1-sky.night_amount)*(1-sky.storm)*smoothstep(0.01,0.07,sun.y)
	if forward.dot(sun) > 0.15 and glint > 0:
		var pixel := camera.unproject_position(camera.global_position + sun*1000)
		optics.set_shader_parameter("source",pixel / get_viewport().get_visible_rect().size)
	else:
		glint = 0
	optics.set_shader_parameter("glint",glint)
