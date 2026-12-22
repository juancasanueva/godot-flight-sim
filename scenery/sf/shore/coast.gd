extends Node3D
## The Bay's sea walls, piers, marina docks and moored boats, by district.
## Only the terrain under the wide piers has contact.

const Geo := preload("res://scenery/sf/geo.gd")
const PACK := preload("res://scenery/sf/shore/shore.res")
const Boats := preload("res://scenery/sf/shore/boats.gd")

var edges := ShaderMaterial.new()
var paint := ShaderMaterial.new()


func setup(bay: Node3D) -> void:
	name = "Shore"
	edges.shader = preload("res://scenery/nyc/city/shore.gdshader")
	edges.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	for layer in [["walls", 12000.0], ["docks", 5000.0]]:
		var tiles: Dictionary = PACK.get_meta(layer[0])
		for cell: Vector2i in tiles:
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tiles[cell])
			var tile := MeshInstance3D.new()
			tile.mesh = mesh
			tile.material_override = edges
			_place(bay, tile, cell, layer[1])
	var moored: Dictionary = PACK.get_meta("boats")
	var models := [Boats.new().sloop(), Boats.new().cruiser()]
	for cell: Vector2i in moored:
		var boats: PackedVector4Array = moored[cell]
		for kind in 2:
			_fleet(bay, cell, boats, kind, models[kind])


func _fleet(bay: Node3D, cell: Vector2i, boats: PackedVector4Array, kind: int, model: Mesh) -> void:
	var poses: Array[Transform3D] = []
	var tints: Array[Color] = []
	for boat in boats:
		if int(boat.w / 100.0) - 1 != kind:
			continue
		var size := fmod(boat.w, 100.0) / 10.0
		var pose := Transform3D(Basis(Vector3.UP, -boat.z - PI / 2.0).scaled(Vector3.ONE * size), Vector3(boat.x, 0, boat.y))
		poses.append(pose)
		tints.append(Boats.HULLS[hash(boat) % Boats.HULLS.size()])
	if poses.is_empty():
		return
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = model
	batch.instance_count = poses.size()
	for i in poses.size():
		batch.set_instance_transform(i, poses[i])
		batch.set_instance_color(i, tints[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = batch
	node.material_override = paint
	_place(bay, node, cell, 3800.0)


func _place(bay: Node3D, node: GeometryInstance3D, cell: Vector2i, far: float) -> void:
	var corner := Geo.BOUNDS.position + Vector2(cell) * (Geo.WIDTH / 4.0)
	node.position = Vector3(corner.x, 0, corner.y)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end = far
	add_child(node)
	bay.register_scenery(node)


func follow(wetness: float, night: float, haze: Variant) -> void:
	edges.set_shader_parameter("wetness", wetness)
	edges.set_shader_parameter("night", night)
	edges.set_shader_parameter("distance_haze", haze)
	paint.set_shader_parameter("night", night)
