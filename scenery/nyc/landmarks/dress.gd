extends RefCounted
## Turn the Blender materials of the New York kits into game materials. The
## name carries the recipe: "NY wall|storey|bay|w|h|mirror|pane|spandrel|
## office", "NY glow|colour|energy" for what lights up at night, "NY screen|n"
## for a billboard. Anything else keeps its colour and is floodlit softly.

const Facade := preload("res://scenery/nyc/landmarks/facade.gdshader")
const Screen := preload("res://scenery/nyc/landmarks/screen.gdshader")

var walls: Array[ShaderMaterial] = []
var screens: Array[ShaderMaterial] = []
var _lamps: Array[StandardMaterial3D] = []
var _made := {}
var _night := -1.0


func apply(model: MeshInstance3D) -> void:
	for i in model.mesh.get_surface_count():
		model.set_surface_override_material(i, _material(model.mesh.surface_get_material(i)))


func _material(source: StandardMaterial3D) -> Material:
	var part := source.resource_name
	var key := part + source.albedo_color.to_html()
	if not _made.has(key):
		_made[key] = _make(source, part.split("|"))
	return _made[key]


func _make(source: StandardMaterial3D, spec: PackedStringArray) -> Material:
	match spec[0]:
		"NY wall":
			var wall := ShaderMaterial.new()
			wall.shader = Facade
			wall.set_shader_parameter("frame", source.albedo_color)
			wall.set_shader_parameter("pitch", Vector2(spec[2].to_float(), spec[1].to_float()))
			wall.set_shader_parameter("glazed", Vector2(spec[3].to_float(), spec[4].to_float()))
			wall.set_shader_parameter("mirror", spec[5].to_float())
			wall.set_shader_parameter("pane", Color(spec[6]))
			wall.set_shader_parameter("spandrel", Color(spec[7]))
			wall.set_shader_parameter("office", spec[8].to_float())
			walls.append(wall)
			return wall
		"NY screen":
			return screen(spec[1].to_float())
	if source.emission_enabled:
		return source # Obstruction lights burn day and night.
	var material: StandardMaterial3D = source.duplicate()
	if spec[0] == "NY glow":
		material.emission = Color(spec[1])
		material.emission_energy_multiplier = spec[2].to_float()
	else:
		material.emission = source.albedo_color * Color("ffd9a6")
		material.emission_energy_multiplier = _wash(spec[0])
	_lamps.append(material)
	return material


func screen(channel: float, planar := true) -> ShaderMaterial:
	var panel := ShaderMaterial.new()
	panel.shader = Screen
	panel.set_shader_parameter("planar", planar)
	panel.set_shader_parameter("channel", channel)
	screens.append(panel)
	return panel


static func _wash(part: String) -> float:
	for word in ["gilding", "white", "crystal", "oculus", "fabric"]:
		if word in part:
			return 0.45
	for word in ["limestone", "marble", "terracotta", "cathedral", "cream", "bright steel", "fairground"]:
		if word in part:
			return 0.26
	for word in ["lawn", "seats", "clay", "chalk", "court", "falling", "fountain", "spray"]:
		if word in part:
			return 0.40 # Lit by the stadium masts or from under water.
	if "international" in part:
		return 0.16 # The Golden Gate towers under their floodlights.
	if "copper" in part:
		return 0.20
	return 0.05


## Copy the light of the hour from the city's own facades.
func follow(facades: ShaderMaterial, clock: float) -> void:
	for panel in screens:
		panel.set_shader_parameter("clock", clock)
	if not facades:
		return
	var haze = facades.get_shader_parameter("distance_haze")
	var night = facades.get_shader_parameter("night")
	var hour = facades.get_shader_parameter("hour")
	for wall in walls:
		wall.set_shader_parameter("distance_haze", haze)
		wall.set_shader_parameter("hour", hour if hour != null else 12.0)
	for panel in screens:
		panel.set_shader_parameter("distance_haze", haze)
	if night != null:
		set_night(night)


func set_night(night: float) -> void:
	if night == _night:
		return
	_night = night
	for wall in walls:
		wall.set_shader_parameter("night", night)
	for panel in screens:
		panel.set_shader_parameter("night", night)
	for lamp in _lamps:
		lamp.emission_enabled = night > 0.02
