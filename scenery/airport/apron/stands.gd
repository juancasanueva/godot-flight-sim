extends Node3D
## Static stands share a single airliner surface and one aircraft draw per row.

const AIRLINER := preload("res://scenery/airport/apron/airliner.glb")
const JETWAY := preload("res://scenery/airport/apron/jetway.glb")
const PAINT := [
	Color(0.024, 0.072, 0.23, 1.0), Color(0.018, 0.23, 0.62, 0.0),
	Color(0.67, 0.04, 0.029, 0.0), Color(0.006, 0.28, 0.31, 0.5),
	Color(0.15, 0.042, 0.31, 0.5), Color(0.88, 0.19, 0.025, 0.0),
	Color(0.012, 0.08, 0.22, 0.5)
]

var poses: Array[Transform3D] = []
var paints := PackedColorArray()
var _mesh: Mesh
var _jetway: Mesh
var finish := ShaderMaterial.new()


func _init() -> void:
	finish.shader = preload("res://scenery/airport/apron/livery.gdshader")
	_mesh = _surface(AIRLINER)
	_jetway = _surface(JETWAY)


func _surface(scene: PackedScene) -> Mesh:
	var model := scene.instantiate()
	var mesh: Mesh = model.get_child(0).mesh
	model.free()
	return mesh


func row(face: Vector2, along: Vector2, normal: Vector2, count: int, occupied: Array) -> void:
	var fleet := _batch(self, _mesh, occupied.size())
	var equipment := _batch(fleet, _jetway, occupied.size())
	var heading := Basis(Vector3.UP, atan2(normal.x, normal.y))
	for index in occupied.size():
		var gate: int = occupied[index]
		var id := int(face.x) + 3 * gate
		var paint: Color = PAINT[id % PAINT.size()]
		var stretch := 0.96 + 0.04 * (id % 5)
		var point := face + along * ((gate + 0.5) / count)
		# Keep the front door against the cab even on a stretched fuselage.
		var pose := Transform3D(heading, Vector3(point.x, 4.0, point.y))
		equipment.multimesh.set_instance_transform(index, pose)
		equipment.multimesh.set_instance_custom_data(index, paint)
		pose = pose.translated_local(Vector3(5.2, 0, 26.5 + 13.55 * stretch))
		poses.append(pose.scaled_local(Vector3(1, 1, stretch)))
		paints.append(paint)
		fleet.multimesh.set_instance_transform(index, poses[-1])
		fleet.multimesh.set_instance_custom_data(index, paint)


func _batch(parent: Node3D, mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var fleet := MultiMesh.new()
	fleet.transform_format = MultiMesh.TRANSFORM_3D
	fleet.use_custom_data = true
	fleet.mesh = mesh
	fleet.instance_count = count
	var batch := MultiMeshInstance3D.new()
	batch.multimesh = fleet
	batch.material_override = finish
	batch.visibility_range_end = 8500
	parent.add_child(batch)
	return batch
