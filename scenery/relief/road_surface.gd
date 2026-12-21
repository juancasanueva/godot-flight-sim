extends ShaderMaterial
## Each streamed fleet owns a material. Signal connections expire with that
## material, so the Bay need not retain the route textures of evicted cells.


func drape(bay: Node3D) -> void:
	for parameter in ["relief", "gate", "fine_start", "fine_size", "feather", "span", "gate_uv",
			"city_bounds", "lod_limits", "aircraft_limits", "micro"]:
		set_shader_parameter(parameter, bay.ground.get_shader_parameter(parameter))
	set_shader_parameter("south", bay.peninsula.get_shader_parameter("south"))
	_focus(bay._aircraft, bay._aircraft_scale)
	bay.road_focus.connect(_focus)


func _focus(aircraft: Vector3, scale: float) -> void:
	set_shader_parameter("aircraft_focus", aircraft)
	set_shader_parameter("aircraft_scale", scale)
