extends "res://scenery/nyc/terrain/city.gd"
## Same survey, collision and worker pipeline, with the Paris frame and pack.

const Paris := preload("res://scenery/paris/geo.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover


func _init() -> void:
	super(Paris, "res://scenery/paris/terrain/", "central.jpg", Rect2i(44, 52, 32, 24))


func _ready() -> void:
	super()
	facades.set_shader_parameter("paris", true)
	# Don't change the cached district resources when returning to Paris.
	_survey = _survey.duplicate()
	_survey.merge(load(_pack + "south.res").get_meta("cells"))
	var crowns: Dictionary = load(_pack + "groves.res").get_meta("crowns")
	for cell in crowns:
		var records: Array = _survey[cell].duplicate()
		var mask: PackedByteArray = records[2].duplicate()
		for i in crowns[cell]:
			if mask[i] != Cover.BLOCKED:
				mask[i] = Cover.WOOD
		records[2] = mask
		_survey[cell] = records


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.french_ortho = true
		stream._material.set_shader_parameter("paris", true)
