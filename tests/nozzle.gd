extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	check_jet(preload("res://models/jet.glb").instantiate(), "Pacific")
	for name in Aircraft.PATHS:
		if ResourceLoader.exists(Aircraft.PATHS[name]):
			check_jet(Aircraft.create(name), name)
	print("Engine nozzles: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_jet(jet: Node3D, model: String) -> void:
	root.add_child(jet)
	var effects = preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	if not effects.has_method("pose_nozzles"):
		check(false, model + ": hangar can pose the nozzles")
		jet.free()
		return
	var part := model + "Body"
	if model == "Pacific":
		part = "jet"
	elif model == "Strike":
		part = "StrikeDetails"
	var body := jet.get_node_or_null(part) as MeshInstance3D
	if not body:
		check(false, model + ": missing " + part)
		jet.free()
		return
	var rims: Array[ShaderMaterial] = []
	for i in body.mesh.get_surface_count():
		var source := body.mesh.surface_get_material(i) as StandardMaterial3D
		if model == "Pacific" and source.resource_name not in ["Titanium", "Heat staining", "Ceramic"]:
			continue
		if model == "Strike" and source.resource_name != "engine_l.0":
			continue
		var material := body.get_active_material(i) as ShaderMaterial
		if material:
			rims.append(material)
			check(material.get_shader_parameter("livery") == source.albedo_texture, model + ": original map")
			if model in ["Pacific", "Strike"]:
				check(material.get_shader_parameter("tint") == source.albedo_color, model + ": original tint")
				check(material.get_shader_parameter("metallic") == source.metallic, model + ": original metal")
				check(material.get_shader_parameter("roughness") == source.roughness, model + ": original finish")
	var count: int = {"Pacific": 3, "Flagon": 2, "Fishbed": 3}.get(model, 1)
	check(rims.size() == count, model + ": all nozzle surfaces bound")
	var bounds: Vector3 = effects.glow.get_shader_parameter("bounds")
	for rim in rims:
		var outlet: Vector3 = rim.get_shader_parameter("nozzle_outlet")
		check((outlet + body.position).is_equal_approx(effects.plume.position - Vector3.BACK * bounds.z), model + ": outlet")
		if model in ["Raptor", "Widow"]:
			check(rim.get_shader_parameter("flat_nozzle") and bounds.y < bounds.x,
				model + ": only the height of the flat plume varies")
			check((rim.get_shader_parameter("recessed_nozzle") == true) == (model == "Widow"),
				model + ": only the YF-23 has fixed exhaust troughs")
	var plane := preload("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 900, 0), 0)
	var idle: float = effects.glow.get_shader_parameter("nozzle_scale")
	var dry := 0.0
	for power in [0.0, 0.7, 1.0, 0.7]:
		plane.throttle = power
		effects.update(plane, false, null, 0.0, false)
		var aperture: float = effects.glow.get_shader_parameter("nozzle_scale")
		var reheat := 1.0 if model != "Warthog" and power == 1.0 else 0.0
		check(effects.shimmer.get_shader_parameter("afterburner") == reheat,
			model + ": extended heat distortion tracks reheat, not dry thrust")
		if model == "Warthog":
			check(idle == 1.0 and aperture == idle, "Fixed turbofan outlet")
			check(not effects.glow.get_shader_parameter("luminous") and effects.spill.light_energy == 0
				and effects.shimmer.get_shader_parameter("thrust") > 0, "Heat haze without reheat")
		elif power == 0.0:
			check(aperture == idle, model + ": idle pose")
		elif power == 1.0:
			check(aperture > idle, model + ": full thrust opens the nozzle")
		else:
			check(aperture > 0 and aperture < idle, model + ": dry thrust contracts the nozzle")
			check(dry == 0.0 or dry == aperture, model + ": seek restores aperture")
			dry = aperture
		for rim in rims:
			check(rim.get_shader_parameter("nozzle_scale") == aperture, model + ": plume follows rim")
	jet.free()
