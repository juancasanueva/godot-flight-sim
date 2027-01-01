extends RefCounted

# Hinge station and outer radius in model metres. Keep the Hornet's
# centreline hook and the Eagles' tail fairings outside the moving rim.
const SLEEVES := {
	"Pacific": Vector2(6.20, .70),
	"Falcon": Vector2(5.94, .57),
	"Barak": Vector2(5.90, .57),
	"Hornet": Vector2(7.72, .46),
	"Eagle": Vector2(7.62, .585),
	"Strike": Vector2(7.56, .59),
	"Tomcat": Vector2(8.46, .59),
	"Flanker": Vector2(8.35, .53),
	"Fulcrum": Vector2(6.26, .58),
	"Flagon": Vector2(7.36, .445),
	"Warthog": Vector2(4.4, .48),
	"Raptor": Vector2(6.47, .45),
	"Lightning": Vector2(5.63, .66),
	"Widow": Vector2(6.75, .42),
	"Kurnass": Vector2(4.12, .51),
	"Typhoon": Vector2(6.48, .39),
	"Mirage": Vector2(6.60, .58),
	"Rafale": Vector2(6.28, .46),
	"Gripen": Vector2(7.10, .46),
	"Fishbed": Vector2(5.80, .535),
	"Felon": Vector2(7.81, .55),
}

var rims: Array[ShaderMaterial] = []
var fixed := false


func bind(jet: Node3D, trim: Node3D, outlet: Vector3) -> void:
	var model: String = trim.airframe if trim.local_body else "Pacific"
	fixed = model == "Warthog"
	if model == "Pacific":
		_fit(jet.get_node("jet"), ["Titanium", "Heat staining", "Ceramic"])
	elif model == "Strike":
		_fit(jet.get_node_or_null("StrikeDetails"), ["engine_l.0"])
	else:
		rims.append_array(trim.paints)
	# The petals move in the frame of the painted skin. Only that of the MiG-21 has an origin of its own.
	var at: Vector3 = jet.get_node(model + "Body").position if trim.local_body else Vector3.ZERO
	for rim in rims:
		rim.set_shader_parameter("flat_nozzle", model in ["Raptor", "Widow"])
		if model == "Widow":
			rim.set_shader_parameter("recessed_nozzle", true)
		rim.set_shader_parameter("nozzle_outlet", outlet - at)
		rim.set_shader_parameter("nozzle_sleeve", SLEEVES[model] - Vector2(at.z, 0))


# These petals are separate metal surfaces, not part of the painted skin.
func _fit(body: MeshInstance3D, names: Array) -> void:
	if not body:
		return
	for i in body.mesh.get_surface_count():
		var source := body.mesh.surface_get_material(i) as StandardMaterial3D
		if source.resource_name not in names:
			continue
		var rim := ShaderMaterial.new()
		rim.shader = preload("res://flight/airframe/nozzle.gdshader")
		rim.set_shader_parameter("livery", source.albedo_texture)
		rim.set_shader_parameter("tint", source.albedo_color)
		rim.set_shader_parameter("metallic", source.metallic)
		rim.set_shader_parameter("roughness", source.roughness)
		body.set_surface_override_material(i, rim)
		rims.append(rim)


func reheat(power: float) -> float:
	return 0.0 if fixed else smoothstep(.7, 1, power)


func pose(power: float, glow: ShaderMaterial) -> void:
	# Contract under dry thrust, then open into reheat. No elapsed time:
	# a paused replay and the hangar can seek to the same aperture.
	var scale := .93 - .17 * smoothstep(0, .7, power) + .24 * reheat(power)
	if fixed:
		scale = 1.0
	for rim in rims:
		rim.set_shader_parameter("nozzle_scale", scale)
	glow.set_shader_parameter("nozzle_scale", scale)
