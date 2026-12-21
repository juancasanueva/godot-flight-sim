extends "res://scenery/nyc/harbor.gd"
## Reuse the two-way shipping circuits, hulls, wakes and night lights.
const Cape := preload("res://scenery/cape/geo.gd")


func _shore(bay: Node3D) -> void:
	ocean.set_shader_parameter("regional_map", Cape.BOUNDS.size)
	ocean.set_shader_parameter("relief", bay.elevation)
	ocean.set_shader_parameter("shore_photo", bay.map_texture)
	ocean.set_shader_parameter("span", Cape.BOUNDS.size.x)
	ocean.set_shader_parameter("gate_uv", -Cape.BOUNDS.position / Cape.BOUNDS.size.x)


func _lanes() -> Array[Route]:
	# Separate the port approaches from the yacht circuit off Sea Point.
	var lanes: Array[Route] = [
		Channel.new(Cape.project(18.334,-33.840),Cape.project(18.449,-33.886),220,7800,7.5),
		Channel.new(Cape.project(18.465,-33.890),Cape.project(18.402,-33.808),185,2450,7.2),
	]
	var waterfront := Cape.project(18.425,-33.893)
	var island := Cape.project(18.385,-33.813)
	var anchorage := Cape.project(18.452,-33.889)
	var blouberg := Cape.project(18.464,-33.822)
	for i in 2:
		lanes.append(Channel.new(waterfront,island,85,1100 + i*9200,14))
		lanes.append(Channel.new(anchorage,blouberg,65,215 + i*7720,12))
	for i in 4:
		lanes.append(Channel.new(Cape.project(18.393,-33.892),Cape.project(18.350,-33.938),
			110, 420 + i*3290, 5.3))
	return lanes
