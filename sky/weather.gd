extends Node3D

signal sea_state_changed

var sunlight := DirectionalLight3D.new()
var atmosphere := ShaderMaterial.new()
var sea := MeshInstance3D.new()
var ocean := ShaderMaterial.new()
var cloud_tops := ShaderMaterial.new()
var _cloud_layer := MeshInstance3D.new()
var ground: ShaderMaterial
var peninsula: ShaderMaterial
var marine := ShaderMaterial.new()
var env := Environment.new()
var shafts := ShaderMaterial.new()
var rain := MultiMeshInstance3D.new()
var drops := ShaderMaterial.new()
var showers := MeshInstance3D.new()
var curtain := ShaderMaterial.new()
var bolt := preload("res://sky/lightning.gd").new()
# San Francisco on standard time unless a destination calls locate().
var latitude := deg_to_rad(37.8199)
var longitude := -122.4783
var meridian := -120.0
const BAY_CLOCK := 2.4783
var day_of_year := 264
var hour := 7.0
var night_amount := 0.0
var condition := 0
var cycling := false
var storm := 0.0
var until_strike := 0.0
var age := 0.0
var direction := Vector3.RIGHT
var warmth := 0.0
var drift := 0.0
var volume: Image
const BASE_DENSITY := 0.000046
const REACH := .9 # How much farther the view goes before it ends in the haze, from high up.
var fair_air_density := BASE_DENSITY
var survey := Rect2(-1e6, -1e6, 2e6, 2e6) # The mapped area.
var haze_factor := 1.0
var local_front := 1.0
var front_cycle := Vector2.ZERO
var lightning_energy := 0.0
var cloud_amount := 0.0
var haze := Color.WHITE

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
	env.fog_density = fair_air_density
	# The sky already integrates cloud extinction. A second fog tint would
	# leave a bright seam at the edge of the depth-clipped cloud pass.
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
	bank.size = Vector3(13600, 480, 7400)
	bank.position = Vector3(-700, 200, -320)
	marine.shader = preload("res://sky/marine.gdshader")
	marine.set_shader_parameter("field", field)
	bank.material = marine
	add_child(bank)

	var rays := FogVolume.new()
	rays.size = Vector3(70000,1800,60000)
	rays.position = Vector3(5000,690,0)
	shafts.shader = preload("res://sky/shafts.gdshader")
	shafts.set_shader_parameter("field", field)
	rays.material = shafts
	add_child(rays)
	add_child(bolt)
	build_rain()

	add_child(sunlight)
	sunlight.shadow_enabled = true
	set_shadow_ranges(1)
	sunlight.directional_shadow_blend_splits = true
	sunlight.shadow_bias = 0.023

	ocean.shader = preload("res://sky/ocean.gdshader")
	ocean.set_shader_parameter("field", field)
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
	_cloud_layer.mesh = QuadMesh.new()
	_cloud_layer.mesh.size = Vector2(2,2)
	_cloud_layer.extra_cull_margin = 90000
	_cloud_layer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cloud_tops.shader = preload("res://sky/cloud_tops.gdshader")
	cloud_tops.set_shader_parameter("field", field)
	_cloud_layer.material_override = cloud_tops
	add_child(_cloud_layer)
	set_hour(hour)

func set_shadow_ranges(quality: int) -> void:
	# Fractions alone stretch the near cascades as the horizon moves out.
	# Budget in meters so the wing and runway shadows stay sharp on Ultra.
	var reach: float = [1250.0, 2300.0, 3200.0][quality]
	sunlight.directional_shadow_max_distance = reach
	sunlight.directional_shadow_split_1 = [27.5, 44.0, 42.0][quality] / reach
	sunlight.directional_shadow_split_2 = [137.5, 190.0, 180.0][quality] / reach
	sunlight.directional_shadow_split_3 = [462.5, 720.0, 820.0][quality] / reach

func light_ground(material: ShaderMaterial, south: ShaderMaterial = null) -> void:
	ground = material
	ground.set_shader_parameter("field", atmosphere.get_shader_parameter("field"))
	ground.set_shader_parameter("sun", atmosphere.get_shader_parameter("sun"))
	ground.set_shader_parameter("night", night_amount)
	peninsula = south
	if peninsula:
		peninsula.set_shader_parameter("field", atmosphere.get_shader_parameter("field"))
		peninsula.set_shader_parameter("sun", direction)
	ocean.set_shader_parameter("shore_photo", ground.get_shader_parameter("bay"))
	_sync_haze()
	_update_front()

func build_rain() -> void:
	# Depth-limited precipitation in front of opaque geometry, behind the
	# transparent cloud tops, canopy and nearby rain streaks.
	curtain.shader = preload("res://sky/atmosphere/showers.gdshader")
	curtain.set_shader_parameter("field", atmosphere.get_shader_parameter("field"))
	curtain.render_priority = -10
	showers.mesh = QuadMesh.new()
	showers.mesh.size = Vector2(2,2)
	showers.material_override = curtain
	showers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	showers.extra_cull_margin = 90000
	showers.visible = false
	add_child(showers)

	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = QuadMesh.new()
	batch.instance_count = 4400
	var rng := RandomNumberGenerator.new()
	rng.seed = 713
	for i in batch.instance_count:
		var offset := Vector3(rng.randf(),rng.randf(),rng.randf())*40.0
		batch.set_instance_transform(i,Transform3D(Basis.IDENTITY, offset))
	rain.multimesh = batch
	rain.extra_cull_margin = 30
	drops.shader = preload("res://sky/rain.gdshader")
	rain.material_override = drops
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rain.visible = false
	add_child(rain)

func set_sun(degrees: float, morning := false, night := false) -> void:
	orient(degrees, atan2(0.73,1.0) if morning else atan2(0.25,-1.0),float(night))

func set_day(value: int) -> void:
	day_of_year = clampi(value,1,365)
	if is_node_ready():
		set_hour(hour)

func locate(degrees_north: float, degrees_east: float, zone_meridian: float) -> void:
	latitude = deg_to_rad(degrees_north)
	longitude = degrees_east
	meridian = zone_meridian

# Local clock time with the same sun angle as an hour chosen for the Bay.
func solar_clock(value: float) -> float:
	return value + (meridian - longitude - BAY_CLOCK) / 15.0

func set_hour(value: float) -> void:
	hour = fposmod(value,24.0)
	# Convert standard time to approximate local solar time (equation of time in minutes).
	var season := TAU*(day_of_year-81)/365.0
	var correction := 9.87*sin(2*season) - 7.53*cos(season) - 1.5*sin(season)
	var angle := deg_to_rad((hour-12)*15 + longitude-meridian + correction/4)
	var dec := asin(sin(deg_to_rad(23.44))*sin(season))
	var equatorial := cos(dec)*cos(angle)
	var east := -cos(dec)*sin(angle)
	var up := cos(latitude)*equatorial + sin(latitude)*sin(dec)
	var south := sin(latitude)*equatorial - cos(latitude)*sin(dec)
	# Continue with a dim reflected arc below the horizon, not a lunar ephemeris.
	orient(rad_to_deg(asin(absf(up))),atan2(south,east),1.0-smoothstep(-0.12,0.09,up))

func orient(degrees: float, azimuth: float, night: float) -> void:
	direction = Vector3(cos(azimuth),tan(deg_to_rad(degrees)),sin(azimuth)).normalized()
	sunlight.look_at(-direction)
	warmth = smoothstep(4.0,40.0,degrees)
	night_amount = night
	for material in [atmosphere, ocean, cloud_tops, marine, ground, drops, curtain]:
		if material:
			material.set_shader_parameter("night", night)
	for material in [atmosphere, ocean, cloud_tops, shafts, ground, peninsula, marine, curtain]:
		if material:
			material.set_shader_parameter("sun", direction)
	update_lighting()

func update_lighting(flash := 0.0) -> void:
	var night := night_amount
	var light := Color("ffb287").lerp(Color("fff7ec"),warmth).lerp(Color("98baf9"),night)
	sunlight.light_color = light.lerp(Color("bbceff"),storm*0.53+flash*0.43)
	atmosphere.set_shader_parameter("sun_tint",sunlight.light_color)
	lightning_energy = flash*1.1
	env.tonemap_exposure = lerpf(lerpf(0.93,0.72,warmth),0.91,night)
	haze = Color("aea6b6").lerp(Color("94adc7"),warmth).lerp(Color("697a90"),storm)
	haze = haze.lerp(Color("283654"),night).lerp(Color("a0afdc"),flash*0.47)
	_apply_visibility()
	env.adjustment_saturation = lerpf(1.09,1.02,warmth) - storm*0.14
	env.adjustment_contrast = lerpf(lerpf(1.045,1.025,warmth),1.0,night)
	env.glow_intensity = lerpf(0.64,0.78,night)
	env.glow_bloom = 0.023*(1-night)
	# Match surfaces tinted by light shafts, which are off in thunderstorms.
	env.volumetric_fog_sky_affect = 0.6 if condition != 2 else 1.0
	shafts.set_shader_parameter("strength", (1-night)*(1-storm)*smoothstep(0,0.11,direction.y))
	shafts.set_shader_parameter("storm", storm)
	marine.set_shader_parameter("inflow", 1.0 - 0.62*warmth*(1.0-night)*(1.0-storm))
	curtain.set_shader_parameter("bow", (1.0-night)*smoothstep(0.0,0.09,direction.y) if condition == 1 else 0.0)
	for material in [atmosphere, ocean, cloud_tops, curtain]:
		material.set_shader_parameter("storm", storm)
		material.set_shader_parameter("flash", flash)

func set_weather(index: int) -> void:
	var previous := condition
	condition = clampi(index,0,2)
	storm = [0.0,0.55,1.0][condition]
	_update_front()
	rain.visible = condition != 0
	showers.visible = rain.visible
	drops.set_shader_parameter("storm", storm)
	drops.set_shader_parameter("intensity", storm*0.72)
	bolt.clear()
	until_strike = 1.0
	age = 10.0
	update_lighting()
	if condition != previous:
		sea_state_changed.emit()

func _set_drift(seconds: float) -> void:
	drift = seconds
	if storm > 0:
		_update_front()
	for material in [atmosphere, cloud_tops, marine, curtain, shafts, drops]:
		material.set_shader_parameter("drift", drift)
	for material in [ground, peninsula, ocean]:
		if material:
			material.set_shader_parameter("cloud_time", drift)

# Compute the slow evolution only once per frame, outside the ray march.
# Fair weather retains the original moving, broken cloud cover.
func _update_front() -> void:
	front_cycle = Vector2.ZERO
	if storm > 0:
		# Surges alternate with intervals of steady advection.
		var phase := sin(drift*0.022)
		var surge := smoothstep(0.25,0.9,absf(phase))
		front_cycle = Vector2(0.26*phase, 0.17*(1.0-cos(drift*0.031)))*surge
	for material in [atmosphere, cloud_tops, shafts, curtain, ocean, ground, peninsula]:
		if material:
			material.set_shader_parameter("front_cycle", front_cycle)

func _strike_light() -> float:
	for material in [atmosphere, cloud_tops, curtain]:
		material.set_shader_parameter("strike",bolt.global_position*0.001)
	return exp(-18*age) + 0.61*exp(-23*absf(age-0.18))

# The caller suspends live processing while scrubbing. Recreate the optical
# pulse, but never reschedule thunder or consume a live random strike.
func seek_weather(seconds: float, time_hour: float, mode: int, fog: bool,
		strike_age := 10.0, strike_at := Vector3.ZERO) -> void:
	_set_drift(seconds)
	if condition != mode:
		set_weather(mode)
	env.volumetric_fog_enabled = fog
	set_hour(time_hour)
	var camera := get_viewport().get_camera_3d()
	if camera:
		visibility_at(camera.global_position)
		_place_rain(camera)
	bolt.clear()
	age = strike_age
	if condition == 2 and age < 0.62:
		bolt.draw_at(strike_at, camera)
		var flash := _strike_light()
		bolt.illuminate(flash,0)
		update_lighting(flash)

func _place_rain(camera: Camera3D) -> void:
	# Keep the draw bounds near the camera without moving the world lattice.
	rain.global_position = camera.global_position.snapped(Vector3.ONE*40.0) - Vector3.ONE*20.0

func _process(dt: float) -> void:
	_set_drift(drift + dt)
	if cycling:
		set_hour(hour + dt*0.1)
	if not rain.visible:
		return
	var camera := get_viewport().get_camera_3d()
	if not camera:
		return
	_place_rain(camera)
	if condition == 2:
		until_strike -= dt
		age += dt
		if until_strike <= 0:
			bolt.strike(camera, shower_at)
			age = 0
			until_strike = bolt.rng.randf_range(5.5,11.0)
		var flash := _strike_light() if age < 0.62 else 0.0
		bolt.illuminate(flash,dt)
		if age < 0.62+dt:
			update_lighting(flash)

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
	volume = image
	return ImageTexture.create_from_image(image)

# Sample the four packed RG texels used by cover.gdshaderinc. This runs at
# the camera and aircraft; never read back the GPU texture.
func _noise(p: Vector3) -> float:
	var i := Vector3i(p.floor())
	var f := p - p.floor()
	f = f*f*(Vector3.ONE*3 - f*2)
	var x := (i.x + 37*i.y) & 255
	var z := (i.z + 17*i.y) & 255
	var u := (x+1) & 255
	var v := (z+1) & 255
	var a := volume.get_pixel(x,z).lerp(volume.get_pixel(u,z),f.x)
	var b := volume.get_pixel(x,v).lerp(volume.get_pixel(u,v),f.x)
	var rg := a.lerp(b,f.z)
	return lerpf(rg.r,rg.g,f.y)

# A curved leading edge in the low deck's moving frame. Mirror front_strength
# in cover.gdshaderinc so the boundary crosses flight and scenery together.
func front_at(world: Vector3) -> float:
	var p := world*0.001
	var curve := sin(0.47*p.z)
	var axis := p.x + drift*0.013 + 0.42*p.z + 1.2*curve
	var ridge := cos(axis*0.32)
	var edge := ridge + front_cycle.x*(1-0.4*curve)
	return smoothstep(-0.4,0.42,edge)*(1-front_cycle.y*(1-smoothstep(0.5,0.91,ridge)))

# Keep the broad band driving handling and runway wetness independent of
# the fine structure used to render distant showers.
func rain_at(world: Vector3) -> float:
	var p := world*0.001 + Vector3.RIGHT*drift*0.013
	return storm*(0.78 + 0.22*sin(p.x*2.7 + p.z*1.3 + sin(p.z*2.2)))

func precipitation_at(world: Vector3) -> float:
	# Broad moisture persists on pavement and in humid air between cells.
	return rain_at(world)*lerpf(0.15,1.0,front_at(world))

func local_rain_at(world: Vector3) -> float:
	if storm == 0 or world.y >= 1590:
		return 0
	# Trace the slanted column back to its source at cloud base. Mirror
	# showers.gdshader: weak parts of a bank need not rain at the surface.
	var source := world + Vector3(0.16,0,-0.06)*(1350-world.y)
	var cell := shower_at(source)/storm
	var core := smoothstep(0.15,0.31,cell)*(0.22+0.78*cell)
	return storm*core*(1.0-smoothstep(1180,1590,world.y))

# Embedded cells sweep west with the low deck. Mirror rain_band in cover.gdshaderinc.
func shower_at(world: Vector3) -> float:
	if storm == 0:
		return 0
	var p := world*0.001 + Vector3.RIGHT*drift*0.013
	var band := sin(p.x*2.7 + p.z*1.3 + sin(p.z*2.2))
	var core := _noise(Vector3(p.x*0.42,2.6,p.z*0.29)) + band*0.105
	return storm*lerpf(0.15,1.0,front_at(world))*(0.17 + 0.06*band + 0.77*smoothstep(0.39,0.69,core))

func visibility_at(eye: Vector3) -> void:
	# Both shaders place vertices relative to the camera. Move their CPU
	# culling bounds too, without adding the camera offset a second time.
	sea.position = Vector3(eye.x, 0, eye.z)
	_cloud_layer.position = eye
	# Below cloud base the sky owns every cloud pixel. Do not schedule
	# a full-resolution depth pass only to discard the whole screen.
	_cloud_layer.visible = eye.y > 1350.0
	local_front = front_at(eye)
	var height := maxf(0,eye.y)
	haze_factor = 0.19 + 0.58*exp(-height/2400) + 0.23*exp(-height/380)
	cloud_amount = cloud_at(eye)
	var aloft := smoothstep(5800, 16000, height)
	RenderingServer.global_shader_parameter_set("horizon_reach", 1 + REACH * aloft)
	cloud_tops.set_shader_parameter("aloft", aloft)
	var far := survey.end * .001
	cloud_tops.set_shader_parameter("survey", Vector4(survey.position.x * .001, survey.position.y * .001, far.x, far.y))
	_apply_visibility()

func _apply_visibility() -> void:
	var aerosol := storm*lerpf(0.25,1.0,local_front)
	sunlight.light_energy = lerpf(lerpf(1.86,2.9,warmth),0.26,night_amount)*(1-0.8*aerosol) + lightning_energy
	env.fog_sun_scatter = lerpf(0.13,0.01,night_amount)*(1-aerosol)
	var base := fair_air_density if condition == 0 else BASE_DENSITY
	env.fog_density = (base + aerosol*0.000122)*haze_factor + cloud_amount*0.004
	# Match the directional fog visible at the flight camera's 60 km far plane.
	var opacity := 1.0 - exp(-60000.0 * env.fog_density)
	atmosphere.set_shader_parameter("sun_scatter",sunlight.light_energy * env.fog_sun_scatter * opacity)
	var mist := Color("b9cada").lerp(Color("344366"),night_amount)
	env.fog_light_color = haze.lerp(mist, cloud_amount*0.75)
	_sync_haze()

func _sync_haze() -> void:
	# Entering or leaving a tower changes the fog even with a fixed sun.
	var tint := env.fog_light_color if condition == 2 else haze
	for material in [atmosphere, ocean, cloud_tops, curtain, ground, peninsula]:
		if material:
			material.set_shader_parameter("distance_haze", tint)

func cloud_at(world: Vector3) -> float:
	var density := _cloud(world)
	if condition == 2 and world.y > 1350 and world.y < 6800:
		density = maxf(density, _tower(world))
	return smoothstep(0.01,0.65,density)

# Mirror tower_density in clouds.gdshaderinc. The strongest showers feed
# a continuous updraft; the upper wind fans the ice cap out to the west.
func _tower(world: Vector3) -> float:
	var cap := smoothstep(4700,5800,world.y)
	var frame := world*0.001 + Vector3.RIGHT*drift*0.013
	var curl := (_noise(frame*1.35)-0.5)*smoothstep(1.55,3.8,frame.y)
	var source := world + Vector3.RIGHT*cap*850.0 + Vector3(1100,0,-720)*curl
	var cell := shower_at(source)
	if cell < 0.2:
		return 0
	var p := source*0.001 + Vector3.RIGHT*drift*0.013
	var q := p*Vector3(0.81,1.05,0.81)
	var lobes := 0.62*_noise(q) + 0.26*_noise(q*2.7) + 0.12*_noise(q*7.9)
	var profile := smoothstep(1.35,1.75,p.y)*(1-smoothstep(6.25,6.8,p.y))
	var threshold := 0.65 - cap*0.17 + smoothstep(5.5,6.8,p.y)*0.43
	return (cell - threshold + (lobes-0.5)*0.56)*profile*5

# Mirror the density profiles in clouds.gdshaderinc, including gaps and wind shear.
func _cloud(world: Vector3) -> float:
	var p := world*0.001
	if p.y > 4.1 and p.y < 5.25:
		var h := (p.y-4.1)/1.15
		var profile := smoothstep(0,0.28,h)*(1-smoothstep(0.62,1,h))
		var q := (p + Vector3(0.027,0,0.011)*drift)*Vector3(0.34,1.8,0.73)
		var f := _noise(q)*0.58 + _noise(q*2.35)*0.29 + _noise(q*6.9)*0.13
		f += (_noise(q*16)-0.5)*0.07
		var cover := -0.07 + 0.125*front_at(world) if condition == 2 else storm*0.135
		return (f-0.536 + cover - 0.17*(1-profile))*profile*7
	if p.y <= 1.35 or p.y >= 2.9:
		return 0
	p.x += drift*0.013
	var h := (p.y-1.35)/1.55
	var profile := smoothstep(0,0.15,h)*(1-smoothstep(0.35,1,h))
	var coverage := _noise(Vector3(p.x*0.19,3.8,p.z*0.19))
	var q := p*Vector3(0.55,0.93,0.55)
	var f := _noise(q)*0.49 + _noise(q*2.15)*0.27 + _noise(q*4.5)*0.14
	var rim := q + Vector3(0.47,0.25,-0.41)*(f-0.45)
	f += _noise(rim*10)*0.075 + _noise(rim*23)*0.045 + _noise(rim*49)*0.02 - 0.02
	f += 0.12*(front_at(world)-0.75)
	return (f-0.537 + 0.26*shower_at(world) + (coverage-0.5)*0.38 - 0.29*(1-profile))*profile*12
