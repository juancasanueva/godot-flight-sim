extends Node3D
## A small, isolated lighting set. All repeated steelwork shares box geometry.

var doors: Array[Node3D] = []
var galleries := {}
var gallery_fade := {-1: 0.0, 1: 0.0}
var pools: Array[SpotLight3D] = []
var fixtures: Array[StandardMaterial3D] = []
var env := Environment.new()
var edge := DirectionalLight3D.new()
var service := preload("res://flight/director/service.gd").new()
var key := DirectionalLight3D.new()
var cube := BoxMesh.new()
var paints := {}
var floor_mat := ShaderMaterial.new()

func place_shadows(nose: Vector3, main: Vector3, spacing: float) -> void:
	floor_mat.set_shader_parameter("nose_contact", Vector2(spacing * 0.5, nose.z))
	floor_mat.set_shader_parameter("main_contact", Vector2(absf(main.x), main.z))

func paint(hex: String, glow := 0.0) -> StandardMaterial3D:
	if not paints.has(hex):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(hex)
		m.metallic = 0.32
		m.roughness = 0.51
		if glow > 0:
			m.emission_enabled = true
			m.emission = m.albedo_color
			m.emission_energy_multiplier = glow
		paints[hex] = m
	return paints[hex]

func bar(p: Vector3, size: Vector3, m: Material, base: Node3D = self) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = cube
	piece.material_override = m
	piece.scale = size
	piece.position = p
	base.add_child(piece)
	return piece

func _ready() -> void:
	var world := WorldEnvironment.new()
	world.environment = env
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_horizon_color = Color("ffc590")
	sky.sky_top_color = Color("6c91c2")
	sky.ground_horizon_color = Color("ffcb95")
	sky.ground_bottom_color = Color("263340")
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("a4c6de")
	env.ambient_light_energy = .27
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = .79
	env.ssao_intensity = 2.4
	env.ssr_enabled = true
	env.glow_enabled = true
	env.glow_intensity = .73
	env.fog_enabled = true
	env.fog_density = .004
	env.fog_light_color = Color("222c39")
	add_child(world)
	add_child(key)
	key.rotation_degrees = Vector3(-48,145,0)
	key.light_color = Color("fff0d6")
	key.light_energy = 1.65
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 55
	key.shadow_bias = .012
	key.shadow_normal_bias = .45
	key.light_angular_distance = 2.4
	edge.rotation_degrees = Vector3(-21,-37,0)
	edge.light_color = Color("b8daff")
	edge.light_energy = .68
	add_child(edge)

	var steel := paint("17222e")
	var dark := paint("0a1018")
	var wall := paint("273743")
	var amber := paint("ff9c39",2.4)
	var white := paint("dceffd",4.0)
	floor_mat.shader = preload("res://flight/director/concrete.gdshader")
	bar(Vector3(0,-2.1,0),Vector3(76,.2,86),floor_mat)
	# Keep the fill lights outside the building; only the aircraft and equipment cast
	# a key shadow onto the apron.
	bar(Vector3(0,13,0),Vector3(42,.2,48),dark)
	# Small pools of light, alternating warm and cool across the display.
	for s in [-1,1]:
		var spot := SpotLight3D.new()
		spot.position = Vector3(s*5,9,-s*4)
		add_child(spot)
		spot.look_at(Vector3(s*2,-2,-s*2))
		spot.spot_range = 23
		spot.spot_angle = 33
		spot.spot_attenuation = 1.35
		spot.light_color = Color("91cfff") if s>0 else Color("ffce91")
		spot.light_energy = 34
		pools.append(spot)
		for j in [-1,1]:
			var lamp := OmniLight3D.new()
			lamp.light_color = Color("ff9c52") if j>0 else Color("80d7ff")
			lamp.light_energy = 12
			lamp.omni_range = 10
			lamp.position = Vector3(s*17.8,1,j*12)
			add_child(lamp)
		bar(Vector3(s*20,5,0),Vector3(.3,16,48),steel)
		bar(Vector3(0,11.5 if s<0 else 5.0,s*24),Vector3(41,3 if s<0 else 16,.25),dark)
		var gallery := Node3D.new()
		add_child(gallery)
		galleries[s] = gallery
		for j in range(-5,6):
			var z := j*4.0
			bar(Vector3(s*19.7,4.2,z),Vector3(.55,14, .44),dark,gallery)
			bar(Vector3(s*19.36,5.6,z),Vector3(.12,8,.13),white if j%3==0 else wall,gallery)
			bar(Vector3(s*19.6,8.35,z+2),Vector3(.2,2.4,3.54),paint("81adcb",.85))
			bar(Vector3(s*19.3,-1,z),Vector3(.68,2,.77),wall,gallery)
			bar(Vector3(s*19.3,-.6,z),Vector3(.69,.17,.79),amber,gallery)
			bar(Vector3(s*15.3,9,z),Vector3(1,12,.46),dark,gallery).rotation.z = s*.84
		# Service gallery with a double handrail and wheeled tool cabinets.
		bar(Vector3(s*18.5,2.1,0),Vector3(2,.21,45),dark,gallery)
		for h in [2.77,3.2]:
			bar(Vector3(s*17.56,h,0),Vector3(.048,.05,45),paint("ce8042"),gallery)
		for j in range(-11,12):
			bar(Vector3(s*17.56,2.65,j*2),Vector3(.046,1.14,.046),wall,gallery)
		for i in 18:
			bar(Vector3(s*(i+1),4.4,23.72),Vector3(.075,13,.28),steel)
		for j in [-1,1]:
			bar(Vector3(s*15,4,j*23.35),Vector3(10,12,.44),wall)
			bar(Vector3(s*15,1.42,j*23.06),Vector3(10,.12,.12),amber)
			var mark := Label3D.new()
			mark.text = "07"
			mark.font_size = 192
			mark.pixel_size = .037
			mark.outline_size = 0
			mark.modulate = Color("bccbd2")
			mark.position = Vector3(s*15,5.24,j*22.94)
			mark.rotation.y = PI if j>0 else 0.0
			add_child(mark)
		var door := Node3D.new()
		doors.append(door)
		add_child(door)
		bar(Vector3(s*5,4,-22.92),Vector3(9.98,12,.33),steel,door)
		for i in 11:
			bar(Vector3(s*5,i-1,-22.68),Vector3(9.98,.061,.14),dark,door)
		bar(Vector3(s*.078,3,-22.66),Vector3(.096,10,.12),amber,door)
		bar(Vector3(s*5,7.5,-22.64),Vector3(9,.94,.13),white,door)
		for j in range(-3,4):
			bar(Vector3(s*5.7,10,j*6),Vector3(.52,.12,4.9),white)
			bar(Vector3(s*10.4,-1.98,j*5),Vector3(.13,.04,1.8),amber)
	for j in range(-3,4):
		bar(Vector3(0,11,j*6),Vector3(40,.81,.47),dark)
		var strip := paint(["e8efff","e9efff","eaefff"][absi(j)%3],4.6)
		if strip not in fixtures:
			fixtures.append(strip)
		bar(Vector3(0,10.48,j*6),Vector3(8,.15,.25),strip)
	# Shadow the aircraft and service equipment, not the enclosing set.
	for mesh in find_children("*","MeshInstance3D",true,false):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(service)

func clear_orbit(camera_x: float) -> void:
	# The diagonal braces reach farther in than the rails at the highest orbit.
	# Fade instances, not their paints: the opposite gallery shares the materials.
	for side in galleries:
		var fade := smoothstep(12.0, 14.0, side * camera_x)
		if fade == gallery_fade[side]:
			continue
		gallery_fade[side] = fade
		var gallery: Node3D = galleries[side]
		gallery.visible = fade < 1.0
		if gallery.visible:
			for piece: MeshInstance3D in gallery.get_children():
				piece.transparency = fade

func reveal(t: float) -> void:
	var opening := 9.7*smoothstep(1.7,5.1,t)
	doors[0].position.x = -opening
	doors[1].position.x = opening
	key.light_energy = (.06 + .94*smoothstep(.35,2.4,t))*[1.0,2.45,.31][lighting]
	for i in pools.size():
		pools[i].light_energy = [55,32,49][lighting]*smoothstep(.33+i*.55,.8+i*.55,t)
	for i in fixtures.size():
		fixtures[i].emission_energy_multiplier = 5*smoothstep(.32+i*.4,.47+i*.4,t)

const LIGHTING := ["Studio", "Sunset", "Blue hour"]
var lighting := 0

func cycle_lighting() -> void:
	lighting = (lighting+1) % LIGHTING.size()
	key.light_color = [Color("fff0d6"),Color("ffaf65"),Color("8caaff")][lighting]
	key.rotation_degrees = [Vector3(-48,145,0),Vector3(-12,163,0),Vector3(-33,112,0)][lighting]
	edge.light_color = [Color("b8daff"),Color("ffd3ad"),Color("70bcff")][lighting]
	var sky := env.sky.sky_material as ProceduralSkyMaterial
	sky.sky_horizon_color = [Color("ffc590"),Color("ff893a"),Color("243765")][lighting]
	sky.sky_top_color = [Color("6c91c2"),Color("874b65"),Color("070e21")][lighting]
	sky.ground_horizon_color = sky.sky_horizon_color
	env.ambient_light_energy = [.27,.19,.09][lighting]
	reveal(1.7)
