extends Node3D
## The dashboard follows the airframe, never the free-look rotation.

var panel := preload("res://flight/cockpit/panel.gd").new()
var atlas := SubViewport.new()
var canopy := MeshInstance3D.new()
var glass := ShaderMaterial.new()
var clock := 0.0
var lean := Vector3.ZERO

func _ready() -> void:
	atlas.size = Vector2i(1024, 268)
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	add_child(atlas)
	atlas.add_child(panel)
	var interior := preload("res://models/interior/binnacle.glb").instantiate()
	add_child(interior)
	var binnacle: MeshInstance3D = interior.get_node("Binnacle")
	binnacle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var displays := StandardMaterial3D.new()
	displays.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	displays.cull_mode = BaseMaterial3D.CULL_DISABLED
	displays.albedo_texture = atlas.get_texture()
	displays.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	displays.alpha_scissor_threshold = 0.4
	for i in binnacle.mesh.get_surface_count():
		if binnacle.mesh.surface_get_material(i).resource_name == "Instruments":
			binnacle.set_surface_override_material(i, displays)

	glass.shader = preload("res://flight/cockpit/canopy.gdshader")
	glass.set_shader_parameter("instruments", atlas.get_texture())
	glass.render_priority = 12
	canopy.mesh = SphereMesh.new()
	canopy.scale = Vector3(1.46, 1.49, 2.45)
	canopy.material_override = glass
	canopy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(canopy)

func update_flight(plane: RefCounted, clearance: float, night: bool, camera: Camera3D,
		dt: float, sun_dir: Vector3) -> void:
	panel.update_flight(plane, clearance, night)
	global_transform = Transform3D(plane.attitude(), plane.position)
	clock += dt
	var target := Vector3(-0.02 * plane.roll, -0.01 * absf(plane.pitch), 0.0)
	lean = lean.lerp(target, 1.0 - exp(-dt * 4.5))
	var bob := Vector3(sin(clock * 2.3), sin(clock * 3.2), cos(clock * 1.5))
	var eye := lean + bob * 0.0025
	camera.global_position = global_transform * eye
	glass.set_shader_parameter("eye", eye)
	glass.set_shader_parameter("sun", Vector3.ZERO if night else sun_dir)
