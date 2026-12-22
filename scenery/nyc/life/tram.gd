extends Node3D
## The Roosevelt Island tram: two cabins shuttle between Second Avenue and the
## island, beside the Queensboro Bridge.

const Geo := preload("res://scenery/nyc/geo.gd")
const ENDS := [[-73.96395, 40.76130], [-73.95335, 40.75735]]
# Share of the way and height of the cables above the sea at each support.
const SUPPORTS := [[0.0, 24.0], [0.235, 72.0], [0.475, 76.0], [0.90, 60.0], [1.0, 19.0]]
const TOWER := 70.0 # Saddle height of the model.
const GAUGE := 5.4
const SAG := 0.018 # Drop at mid-span, as a share of the span.
const CYCLE := 420.0

var cabins: Array[MeshInstance3D] = []
var _length: float
var _towers: Array[Vector3] = []


func setup(bay: Node3D, parts: Dictionary) -> void:
	name = "Tram"
	var a := Geo.project(ENDS[0][0], ENDS[0][1])
	var b := Geo.project(ENDS[1][0], ENDS[1][1])
	_length = a.distance_to(b)
	# Local -Z runs from Manhattan to the island.
	position = Vector3(a.x, 0, a.y)
	rotation.y = -(b - a).angle() - PI / 2
	for i in range(1, SUPPORTS.size() - 1):
		var at := Vector3(0, SUPPORTS[i][1], -SUPPORTS[i][0] * _length)
		var tower := MeshInstance3D.new()
		tower.name = "Tower_%d" % i
		tower.mesh = parts.TramTower
		tower.position = at - Vector3(0, TOWER, 0)
		# The river piers stand lower than the model's own footing.
		var ground: float = bay.height_at(to_global(at).x, to_global(at).z) if is_inside_tree() else 2.5
		tower.scale.y = (at.y - ground) / TOWER
		tower.position.y = ground
		tower.visibility_range_end = 9000
		add_child(tower)
		_towers.append(Vector3(at.x, at.y, at.z))
	var cable := MeshInstance3D.new()
	cable.name = "Cables"
	cable.mesh = _cables()
	cable.visibility_range_end = 2600
	cable.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(cable)
	for side in [-1, 1]:
		var cabin := MeshInstance3D.new()
		cabin.name = "Cabin_%d" % cabins.size()
		cabin.mesh = parts.TramCar
		cabin.visibility_range_end = 5000
		add_child(cabin)
		cabins.append(cabin)
	for end in 2:
		var station := MeshInstance3D.new()
		var hall := BoxMesh.new()
		hall.size = Vector3(17, SUPPORTS[-1 if end else 0][1] - 8.0, 17)
		station.name = "Station_%d" % end
		station.mesh = hall
		var stone := StandardMaterial3D.new()
		stone.albedo_color = Color("a39c90")
		station.material_override = stone
		station.position = Vector3(0, hall.size.y * 0.5 - 1.0, 9.0 if end == 0 else -_length - 9.0)
		add_child(station)
	seek(0.0)


## Height of the cable at a share of the way.
static func cable(t: float, length: float) -> float:
	for i in range(1, SUPPORTS.size()):
		if t <= SUPPORTS[i][0]:
			var u := inverse_lerp(SUPPORTS[i - 1][0], SUPPORTS[i][0], t)
			var span: float = (SUPPORTS[i][0] - SUPPORTS[i - 1][0]) * length
			return lerpf(SUPPORTS[i - 1][1], SUPPORTS[i][1], u) - 4.0 * SAG * span * u * (1.0 - u)
	return SUPPORTS[-1][1]


func _cables() -> ArrayMesh:
	var lines := SurfaceTool.new()
	lines.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color("30343a")
	steel.cull_mode = BaseMaterial3D.CULL_DISABLED
	lines.set_material(steel)
	for x: float in [-GAUGE - 1.2, -GAUGE + 1.2, GAUGE - 1.2, GAUGE + 1.2]:
		for i in 96:
			var t := i / 96.0
			var u := (i + 1) / 96.0
			var p := Vector3(x, cable(t, _length), -t * _length)
			var q := Vector3(x, cable(u, _length), -u * _length)
			for off: Vector3 in [Vector3(0.07, 0, 0), Vector3(0, 0.07, 0)]:
				for corner: Vector3 in [p - off, p + off, q + off, p - off, q + off, q - off]:
					lines.set_normal(Vector3.UP)
					lines.add_vertex(corner)
	return lines.commit()


func seek(seconds: float) -> void:
	for i in cabins.size():
		# Board, cross, board, return; the other cabin mirrors it.
		var t := fposmod(seconds / CYCLE + 0.13 + 0.5 * i, 1.0)
		var way := smoothstep(0.08, 0.42, t) * (1.0 - smoothstep(0.58, 0.92, t))
		var x := GAUGE if i else -GAUGE
		cabins[i].position = Vector3(x, cable(way, _length), -way * _length)
		cabins[i].rotation.z = 0.02 * sin(seconds * 0.7 + i) * sin(way * PI)


func contact(p: Vector3) -> bool:
	if _towers.is_empty():
		return false
	var q := to_local(p)
	if absf(q.x) > 10.0 or q.z > 20.0 or q.z < -_length - 20.0:
		return false
	for tower in _towers:
		if q.y < tower.y + 1.0 and absf(q.z - tower.z) < 3.0:
			var half := lerpf(9.5, 6.5, clampf(q.y / tower.y, 0.0, 1.0))
			if absf(q.x) < half and (absf(q.x) > half - 2.0 or q.y > tower.y - 3.0):
				return true
	return false
