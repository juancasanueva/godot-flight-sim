extends Node3D
## The dashboard follows the airframe, never the free-look rotation.

var panel := preload("res://flight/cockpit/panel.gd").new()
var atlas := SubViewport.new()
var canopy := MeshInstance3D.new()
var glass := ShaderMaterial.new()
var clock := 0.0
var lean := Vector3.ZERO
var finishes: Array[ShaderMaterial] = []
var lights := Node3D.new()
var boost := Node3D.new()
const Dashboard := preload("res://flight/cockpit/dashboard.gd")
const Viper := preload("res://flight/cockpit/viper.gd")
var dashboard: Node3D
var standard := Node3D.new()
var optics := preload("res://flight/cockpit/optics.gd").new()
var switches := preload("res://flight/cockpit/switches.gd").new()

func _ready() -> void:
	atlas.size = Vector2i(1024, 268)
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	add_child(atlas)
	atlas.add_child(panel)
	var interior := preload("res://models/interior/binnacle.glb").instantiate()
	add_child(standard)
	standard.add_child(interior)
	var binnacle: MeshInstance3D = interior.get_node("Binnacle")
	binnacle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var displays := ShaderMaterial.new()
	displays.shader = preload("res://flight/cockpit/dials.gdshader")
	displays.set_shader_parameter("instruments", atlas.get_texture())
	finishes.append(displays)
	for i in binnacle.mesh.get_surface_count():
		var source := binnacle.mesh.surface_get_material(i) as StandardMaterial3D
		if source.resource_name == "Instruments":
			binnacle.set_surface_override_material(i, displays)
		elif source.resource_name not in ["Caution", "Signal", "Ice blue"]:
			var finish := ShaderMaterial.new()
			finish.shader = preload("res://flight/cockpit/console.gdshader")
			finish.set_shader_parameter("tint", source.albedo_color)
			finish.set_shader_parameter("metallic", source.metallic)
			finish.set_shader_parameter("roughness", source.roughness)
			finish.set_shader_parameter("woven", source.resource_name == "Carbon")
			finishes.append(finish)
			binnacle.set_surface_override_material(i, finish)

	# Two status toggles straddle the central dial; neither takes input.
	lights.name = "Lights"
	boost.name = "Boost"
	_toggle(lights, -0.093, Color("8adff7"))
	_toggle(boost, 0.093, Color("ffa638"))

	glass.shader = preload("res://flight/cockpit/canopy.gdshader")
	glass.set_shader_parameter("instruments", atlas.get_texture())
	glass.render_priority = 12
	canopy.mesh = SphereMesh.new()
	canopy.scale = Vector3(1.46, 1.49, 2.45)
	canopy.material_override = glass
	canopy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(canopy)
	add_child(switches)
	add_child(optics)
	select_aircraft("Falcon")
	visibility_changed.connect(_visibility_changed)

func _visibility_changed() -> void:
	if not is_visible_in_tree():
		suspend()
		switches.active = false

func suspend() -> void:
	optics.suspend()
	switches.suspend()

func view_depression(aircraft: String) -> float:
	return Viper.LOOK_DOWN if visible and not switches.active and aircraft in Viper.AIRCRAFT else 0.0

func fly(game: Node, dt: float) -> void:
	var night: bool = game.weather.night_amount > .5
	switches.advance(dt)
	switches.visible = standard.visible or switches.active
	panel.deck_status = game.deck.status()
	panel.sync_systems(game, switches.powered, switches.radar, switches.km)
	update_flight(game.plane, game.clearance, night, game.camera, dt, game.weather.direction)
	var brightness := switches.illumination if switches.battery else 0.0
	lights.rotation.x = -.68 if night and brightness > 0 else .68
	optics.sync(game.camera, dt, night, brightness, switches.goggles)

func select_aircraft(aircraft: String) -> void:
	if dashboard:
		if dashboard.name == aircraft:
			return
		dashboard.free()
	standard.visible = aircraft not in Viper.AIRCRAFT
	lights.visible = standard.visible
	boost.visible = standard.visible
	glass.set_shader_parameter("falcon", not standard.visible)
	switches.visible = standard.visible or switches.active
	if standard.visible:
		dashboard = Dashboard.new()
		dashboard.fit(aircraft, finishes[0])
	else:
		dashboard = Viper.new(aircraft, panel, atlas)
	add_child(dashboard)
	optics.fit(self, standard.visible)
	panel.digital = aircraft in ["Eagle", "Flanker", "Raptor", "Felon", "Lightning", "Widow", "Gripen", "Typhoon"]

func _toggle(lever: Node3D, x: float, tint: Color) -> void:
	var mount := Node3D.new()
	mount.position = Vector3(x, -0.30, -0.636)
	standard.add_child(mount)
	lever.position = mount.position
	add_child(lever)
	_cylinder(mount, 0.009, 0.015, 0.0, Color("bc8e52"), 0.76)
	_cylinder(mount, 0.007, 0.003, 0.008, Color("131820"), 0.05)
	_cylinder(lever, 0.0025, 0.025, 0.012, Color("e7ebea"), 0.7)
	_cylinder(lever, 0.005, 0.013, 0.025, tint, 0.1)

func _cylinder(parent: Node3D, radius: float, height: float, z: float, color: Color, metal: float) -> void:
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = height
	shape.radial_segments = 12
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.metallic = metal
	mat.roughness = 0.28
	mat.emission_enabled = true
	mat.emission = color
	mat.emission_energy_multiplier = 0.21
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = mat
	part.rotation.x = PI * 0.5
	part.position.z = z
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(part)

func update_flight(plane: RefCounted, clearance: float, night: bool, camera: Camera3D,
		dt: float, sun_dir: Vector3) -> void:
	panel.update_flight(plane, clearance, night)
	global_transform = Transform3D(plane.attitude(), plane.position)
	lights.rotation.x = -0.68 if night else 0.68
	boost.rotation.x = -0.68 if plane.throttle >= 0.8 else 0.68
	var local_sun := Vector3.ZERO if night else global_basis.inverse() * sun_dir
	if dashboard is Viper:
		dashboard.refresh(local_sun)
	for finish in finishes:
		finish.set_shader_parameter("sun_local", local_sun)
	clock += dt
	var target := Vector3(-0.02 * plane.roll, -0.01 * absf(plane.pitch), 0.0)
	if plane.rate_flight:
		# The pilot moves slightly against the load, not the bank angle.
		# Keep the HUD and cockpit fixed to the airframe.
		var load_vector: Vector3 = plane.seat_acceleration
		target = -(load_vector * Vector3(.001, .00022, .00032)).limit_length(.018)
	lean = lean.lerp(target, 1.0 - exp(-dt * 4.5))
	var bob := Vector3(sin(clock * 2.3), sin(clock * 3.2), cos(clock * 1.5))
	var eye := lean + bob * 0.0025
	camera.global_position = global_transform * eye
	glass.set_shader_parameter("eye", eye)
	glass.set_shader_parameter("sun", Vector3.ZERO if night else sun_dir)
	glass.set_shader_parameter("dust", 0.15 if night else 1.0)
