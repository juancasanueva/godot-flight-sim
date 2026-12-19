extends Node3D
## Retain compact placement lists, not a city-wide pool of GPU instances.
## Stream the nearest missing intersection cell each frame.

var cells := {}
var _active := {}
var _mesh: Mesh


func _ready() -> void:
	var model := preload("res://scenery/harbor/models.gd").new()
	var metal := model.STEEL
	var lamp := Color(1.0, 0.63, 0.26, 0.4)
	# Curved-arm streetlamp, signal head, street sign and pavement seating.
	model.box(0, 3.9, 0, 0.19, 8, 0.19, metal)
	model.box(0, 0.52, 0, 0.47, 1.1, 0.47, metal, 1, 0.56)
	model.box(-0.88, 7.8, 0, 1.96, 0.16, 0.18, metal)
	model.box(-1.83, 7.72, 0, 0.94, 0.23, 0.46, lamp)
	model.box(0, 4.0, 0.23, 0.47, 1.18, 0.33, metal)
	for i in 3:
		var color: Color = [Color.RED, Color.GOLD, Color.SEA_GREEN][i]
		model.box(0, 4.36-i*0.36, 0.42, 0.24, 0.23, 0.1, color)
	model.box(0, 5.3, 0, 2.3, 0.48, 0.09, Color(0.02,0.27,0.14))
	model.box(0, 5.31, 0, 1.7, 0.09, 0.1, model.WHITE)
	for z in [-3.6, -2.0]:
		model.box(0.61, 0.29, z, 0.52, 0.58, 0.14, metal)
	for i in 3:
		model.box(0.39 + 0.23*i, 0.58, -2.8, 0.19, 0.11, 2.2, Color(0.41,0.19,0.06))
	model.box(0.94, 0.85, -2.8, 0.1, 0.48, 2.2, metal)
	model.box(0.22, 0.54, -5, 0.61, 1.08, 0.61, Color(0.06,0.17,0.11))
	_mesh = model.finish()


func update(bay: Node3D, camera: Vector3, quality: int, distance_scale := 1.0) -> void:
	var reach: float = [460, 750, 1050][quality] * distance_scale
	bay.street.set_shader_parameter("furniture_range", reach)
	var best := reach + 760
	var next: Vector2i
	var found := false
	for key: Vector2i in cells:
		var center := Vector3(key.x*1000 + 500, 60, key.y*1000 + 500)
		var distance := camera.distance_to(center)
		if _active.has(key):
			_active[key].visibility_range_end = 2100 * distance_scale
			if distance > reach + 860:
				_active[key].queue_free()
				_active.erase(key)
		elif distance < best:
			best = distance
			next = key
			found = true
	if found:
		var batch = cells[next]
		var node: MultiMeshInstance3D = bay._scatter(_mesh, batch.poses, batch.colors, 2100 * distance_scale)
		node.reparent(self)
		node.material_override = bay.street
		node.set_instance_shader_parameter("furniture", true)
		node.extra_cull_margin = 320
		_active[next] = node
