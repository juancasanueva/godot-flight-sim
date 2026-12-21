extends "res://scenery/nyc/harbor.gd"
## Reuse the two-way shipping circuits, hulls, wakes and night lights.
const Rio := preload("res://scenery/rio/geo.gd")


func _shore(bay: Node3D) -> void:
	ocean.set_shader_parameter("regional_map", Rio.BOUNDS.size)
	ocean.set_shader_parameter("relief", bay.elevation)
	ocean.set_shader_parameter("shore_photo", bay.map_texture)
	ocean.set_shader_parameter("span", Rio.BOUNDS.size.x)
	ocean.set_shader_parameter("gate_uv", -Rio.BOUNDS.position / Rio.BOUNDS.size.x)


func _lanes() -> Array[Route]:
	# Keep both freight lanes inside the bridge's main navigation span.
	var lanes: Array[Route] = [
		Channel.new(Rio.project(-43.15817,-22.890),Rio.project(-43.15817,-22.848),90,1600,7.5),
		Channel.new(Rio.project(-43.147,-22.901),Rio.project(-43.143,-22.938),145,2450,7.2),
	]
	var west := Rio.project(-43.166,-22.899)
	var east := Rio.project(-43.132,-22.893)
	var headland := Rio.project(-43.151,-22.914)
	var sound := Rio.project(-43.149,-22.939)
	for i in 2:
		lanes.append(Channel.new(west,east,85,1800 + i*3900,14))
		lanes.append(Channel.new(headland,sound,65,215 + i*2710,12))
	for i in 4:
		lanes.append(Channel.new(Rio.project(-43.186,-22.992),Rio.project(-43.162,-22.970),
			110, 420 + i*1640, 5.3))
	return lanes
