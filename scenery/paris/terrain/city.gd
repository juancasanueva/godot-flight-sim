extends "res://scenery/nyc/terrain/city.gd"
## Same survey, collision and worker pipeline, with the Paris frame and pack.

const Paris := preload("res://scenery/paris/geo.gd")


func _init() -> void:
	super(Paris, "res://scenery/paris/terrain/", "central.jpg", Rect2i(44, 52, 32, 24))


func _ready() -> void:
	super()
	facades.set_shader_parameter("paris", true)
	_survey.merge(load(_pack + "south.res").get_meta("cells"))


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.french_ortho = true
		stream._material.set_shader_parameter("paris", true)
