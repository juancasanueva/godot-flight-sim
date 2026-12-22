extends Node3D
## Converted barges and floating restaurants along the quays, at the berths
## found by the survey and clear of every bridge.

const Geo := preload("res://scenery/paris/geo.gd")
const Reserves := preload("res://scenery/paris/landmarks/reserves.gd")
const Kit := preload("res://scenery/paris/life/kit.gd")
const LIVERY := [Color(0.024, 0.045, 0.085), Color(0.030, 0.075, 0.045), Color(0.14, 0.022, 0.020),
	Color(0.42, 0.40, 0.35), Color(0.055, 0.058, 0.062), Color(0.075, 0.14, 0.19), Color(0.25, 0.17, 0.055)]
const BLOCK := 1600.0 # One batch for each stretch of river.
const CLEAR := 34.0 # Metres between a berth and a bridge.


func setup(berths: PackedVector4Array, paint: Material) -> void:
	name = "Moorings"
	var plots := {}
	for berth in berths:
		var p := Vector2(berth.x, berth.y)
		if _bridged(p):
			continue
		var dice := hash(Vector2i(p))
		var kind := 1 if dice % 9 == 0 else 0
		plots.get_or_add(Vector3i(floori(p.x / BLOCK), floori(p.y / BLOCK), kind), []).append([berth, dice >> 5])
	var hulls := [Kit.painted("Peniche"), Kit.painted("Restaurant")]
	for key: Vector3i in plots:
		var center := Vector3((key.x + 0.5) * BLOCK, 0, (key.y + 0.5) * BLOCK)
		var fleet := MultiMesh.new()
		fleet.transform_format = MultiMesh.TRANSFORM_3D
		fleet.use_colors = true
		fleet.mesh = hulls[key.z]
		fleet.instance_count = plots[key].size()
		for i in fleet.instance_count:
			var berth: Vector4 = plots[key][i][0]
			var dice: int = plots[key][i][1]
			var along := Vector3(berth.z, 0, berth.w)
			var pose := Transform3D(Basis.looking_at(along), Vector3(berth.x, 0, berth.y) - center)
			fleet.set_instance_transform(i, pose.scaled_local(Vector3(0.94, 1, 0.80 + 0.03 * (dice & 7))))
			fleet.set_instance_color(i, LIVERY[(dice >> 4) % LIVERY.size()])
		var batch := MultiMeshInstance3D.new()
		batch.multimesh = fleet
		batch.material_override = paint
		batch.position = center
		batch.visibility_range_end = 6500
		add_child(batch)


static func _bridged(p: Vector2) -> bool:
	for span: Array in Reserves.BRIDGES:
		var a := Geo.project(span[0], span[1])
		var b := Geo.project(span[2], span[3])
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < CLEAR + span[4] * 0.5:
			return true
	return false
