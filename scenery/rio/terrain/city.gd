extends "res://scenery/nyc/terrain/city.gd"
## One Sentinel-2 scene covers the whole region. Place the optional fine
## inset outside the playable rectangle so the shader samples it only once.

const Rio := preload("res://scenery/rio/geo.gd")


func _init() -> void:
	super(Rio, "res://scenery/rio/terrain/", "region.jpg", Rect2i(-1, -1, 1, 1))
	_block_type = preload("res://scenery/rio/terrain/block.gd")
	_relief_margin = 1200.0


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.sentinel_2016 = true
