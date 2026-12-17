extends RefCounted
## Removable artwork on the clean US airframes. Coordinates are in jet metres.
const Pack := preload("res://flight/airframe/us_pack.gd")
const PARTS := ["OuterA", "OuterB", "MidA", "MidB", "InnerA", "InnerB"]
const CODES := ["AIM9X", "AIM120", "AIM7", "AGM88", "AGM65", "GBU24"]
# Distance from the body centreline to the shoe, excluding fins.
const RADII := [.064, .089, .102, .124, .148, .214]
const TIP_TILT := -.053
# Starboard rail centre (Eagle: outer wing skin), then two wing undersides.
const STATIONS := {
	"Falcon": [Vector3(4.60, -.062, 1.83), Vector3(3.38, -.08, 1.66), Vector3(2.35, -.09, .86)],
	"Hornet": [Vector3(6.45, .495, 2.65), Vector3(3.87, .56, 2.10), Vector3(2.70, .585, 1.43)],
	"Eagle": [Vector3(5.02, .365, 3.68), Vector3(4.10, .36, 2.70), Vector3(3, .355, 1.52)],
	# Allow room for the original Falcon's fixed travel tanks.
	"Bundled": [Vector3(4.889, .03, 2.32), Vector3(3.91, -.03, 1.98), Vector3(3.04, -.04, 1.48)],
}
static var _pylon: ArrayMesh
static var _shoe: BoxMesh


static func fit(jet: Node3D, prefix: String) -> void:
	if prefix == "Falcon" and jet.has_node("jet"):
		prefix = "Bundled"
	elif not STATIONS.has(prefix) or not jet.has_node(prefix + "Body"):
		return
	if jet.has_node(PARTS[0]) or not Pack.available():
		return
	if not _pylon:
		_pylon = _make_pylon()
		_shoe = BoxMesh.new()
		_shoe.size = Vector3(.068, .06, 1.24)
		var alloy := StandardMaterial3D.new()
		alloy.albedo_color = Color("56616c")
		alloy.metallic = .55
		_shoe.material = alloy
	for i in PARTS.size():
		var pair := Node3D.new()
		pair.name = PARTS[i]
		pair.hide()
		jet.add_child(pair)
		var tip := i < 2 and prefix != "Eagle"
		var station: Vector3 = STATIONS[prefix][i >> 1]
		for side in [-1, 1]:
			var mount := Node3D.new()
			mount.name = "Port" if side < 0 else "Starboard"
			mount.position = station * Vector3(side, 1, 1)
			pair.add_child(mount)
			var support := MeshInstance3D.new()
			var body := Pack.item(CODES[i])
			if tip:
				support.name = "Shoe"
				support.mesh = _shoe
				support.position.x = side * .084
				body.position.x = side * (.113 + RADII[i])
				# The two local rails rise slightly towards the tail.
				if prefix != "Bundled":
					mount.rotation.x = TIP_TILT
			else:
				support.name = "Pylon"
				support.mesh = _pylon
				body.position.y = -(.31 + RADII[i])
			mount.add_child(support)
			mount.add_child(body)


static func pose(jet: Node3D, pivot: Vector2, fold: float, flex: float) -> void:
	if not jet.has_node(PARTS[0]):
		return
	var bundled := jet.has_node("jet")
	if not bundled and not jet.has_node("HornetBody"):
		return
	var stations: Array = STATIONS["Bundled" if bundled else "Hornet"]
	for i in PARTS.size():
		var station: Vector3 = stations[i >> 1]
		var pair := jet.get_node(PARTS[i])
		for mount: Node3D in pair.get_children():
			var side := -1.0 if mount.name == "Port" else 1.0
			var rest := station * Vector3(side, 1, 1)
			if bundled:
				var root := Vector3(side * 1.54, .03, 2.835)
				mount.rotation.z = side * flex
				mount.position = root + mount.basis * (rest - root)
			else:
				var hinge := Vector3(side * pivot.x, pivot.y, 0)
				var turn := Basis(Vector3.BACK, side * fold if i < 2 else 0.0)
				mount.basis = turn * Basis(Vector3.RIGHT, TIP_TILT if i < 2 else 0.0)
				mount.position = hinge + turn * (rest - hinge)
				mount.position.y += flex * (station.x - 1.54)


static func _make_pylon() -> ArrayMesh:
	# Cross sections from the dark lower shoe to the swept wing saddle.
	# Height, half width, leading and trailing edges.
	var rings := [
		Vector4(-.32, .064, -.60, .51), Vector4(-.27, .064, -.60, .51),
		Vector4(-.25, .048, -.49, .43), Vector4(-.04, .066, -.65, .60),
		Vector4(.03, .088, -.67, .62),
	]
	var colors := ["343e49", "64727e", "909da9", "606c78"]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var previous := PackedVector3Array()
	for i in rings.size():
		var r: Vector4 = rings[i]
		var rim := PackedVector3Array([
			Vector3(-r.y, r.x, r.z), Vector3(r.y, r.x, r.z),
			Vector3(r.y, r.x, r.w), Vector3(-r.y, r.x, r.w),
		])
		if i > 0:
			tool.set_color(Color(colors[i - 1]).srgb_to_linear())
			for j in 4:
				for point in [previous[j-1], previous[j], rim[j-1], rim[j-1], previous[j], rim[j]]:
					tool.add_vertex(point)
		if i == 0 or i == rings.size() - 1:
			tool.set_color(Color("424b55").srgb_to_linear())
			for j in [0, 1, 2, 0, 2, 3]:
				tool.add_vertex(rim[3 - j if i == 0 else j])
		previous = rim
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.metallic = .32
	paint.roughness = .52
	tool.set_material(paint)
	tool.generate_normals()
	return tool.commit()
