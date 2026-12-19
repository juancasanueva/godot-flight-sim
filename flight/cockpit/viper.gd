extends Node3D
## F-16C pilot stations. Authoring origin is the eye, not the aircraft pivot.
const AIRCRAFT := ["Falcon", "Barak"]
const LOOK_DOWN := .05  # Keep the forward sightline just above screen center.
const Instruments := preload("res://flight/cockpit/viper_faces.gd")
var faces := Instruments.new()
var caution: StandardMaterial3D
var indicators: StandardMaterial3D
var coatings: Array[ShaderMaterial] = []

func _init(aircraft: String, panel: Control, avionics: SubViewport) -> void:
	name = aircraft
	var front := _mount(preload("res://models/interior/viper_front.glb"), "Panel")
	_mount(preload("res://models/interior/viper_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/viper_seat.glb"), "Seat")
	for i in front.mesh.get_surface_count():
		var source := front.mesh.surface_get_material(i) as StandardMaterial3D
		match source.resource_name:
			"Combiner":
				var glass := StandardMaterial3D.new()
				glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				glass.albedo_color = Color(.04,.25,.32,.29)
				front.set_surface_override_material(i, glass)
			"MasterCaution":
				caution = source.duplicate()
				front.set_surface_override_material(i, caution)
			"MFD green":
				indicators = source.duplicate()
				front.set_surface_override_material(i, indicators)
			"Cast magnesium", "Powder coat", "Instrument rubber", "Bakelite", "Opal", "Glare shield", "Instrument dial":
				var coating := ShaderMaterial.new()
				coating.shader = preload("res://flight/cockpit/viper_finish.gdshader")
				coating.set_shader_parameter("tint", source.albedo_color)
				coating.set_shader_parameter("finish_map", source.albedo_texture)
				coating.set_shader_parameter("roughness", source.roughness)
				coating.set_shader_parameter("metallic", source.metallic)
				coatings.append(coating)
				front.set_surface_override_material(i, coating)

	# Reuse the fleet's radar and survey chart; no second traffic simulation.
	_face("Radar", Vector3(-.235,-.396,-.738), Vector2(.143,.143), avionics, Rect2(15,142,134,108))
	_face("Map", Vector3(.235,-.396,-.738), Vector2(.143,.143), avionics, Rect2(875,142,134,108))
	var atlas := SubViewport.new()
	atlas.size = Vector2i(1024, 608)
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	front.add_child(atlas)
	faces.panel = panel
	atlas.add_child(faces)
	_face("Data", Vector3(.211,-.186,-.743), Vector2(.126,.044), atlas, Rect2(512,448,448,156))
	_face("Airspeed", Vector3(-.06,-.46,-.738), Vector2.ONE*.102, atlas, Rect2(512,0,224,224))
	_face("Altitude", Vector3(.06,-.46,-.738), Vector2.ONE*.102, atlas, Rect2(736,0,224,224))
	_face("Attitude", Vector3(0,-.58,-.738), Vector2.ONE*.088, atlas, Rect2(512,224,224,224))
	_face("Compass", Vector3(0,-.701,-.738), Vector2.ONE*.086, atlas, Rect2(736,224,224,224))
	# Keep the symbology in front of the raked glass and behind its rim.
	var hud := _face("CombinerHUD", Vector3(0,0,-.78), Vector2(.229,.244), atlas, Rect2(0,0,512,512))
	hud.rotation.x = -atan(110.0/248.0)
	hud.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	hud.material_override.render_priority = 2

func _mount(scene: PackedScene, station: String) -> MeshInstance3D:
	var root := scene.instantiate()
	var part := root.get_child(0) as MeshInstance3D
	root.remove_child(part)
	root.free()
	part.name = station
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part

func _face(id: String, at: Vector3, dimensions: Vector2, atlas: SubViewport, region: Rect2) -> MeshInstance3D:
	var texture := StandardMaterial3D.new()
	texture.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	texture.albedo_texture = atlas.get_texture()
	texture.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	texture.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	var offset := region.position / Vector2(atlas.size)
	var scale_uv := region.size / Vector2(atlas.size)
	texture.uv1_offset = Vector3(offset.x, offset.y, 0)
	texture.uv1_scale = Vector3(scale_uv.x, scale_uv.y, 1)
	var quad := QuadMesh.new()
	quad.size = dimensions
	var part := MeshInstance3D.new()
	part.name = id
	part.mesh = quad
	part.position = at
	part.material_override = texture
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part

func refresh(local_sun: Vector3) -> void:
	for coating in coatings:
		coating.set_shader_parameter("sun_local", local_sun)
	var panel := faces.panel
	caution.emission_energy_multiplier = 3.0 if panel.powered and (panel.low or panel.sink_warning) else .08
	indicators.emission_energy_multiplier = 1.4 if panel.powered else 0.0
	faces.queue_redraw()
