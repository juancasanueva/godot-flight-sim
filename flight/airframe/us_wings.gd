extends RefCounted
## Removable artwork on the clean US airframes. Coordinates are in jet metres.
const Pack := preload("res://flight/airframe/us_pack.gd")
const Block52 := preload("res://flight/airframe/blk52.gd")
const PARTS := ["OuterA", "OuterB", "MidA", "MidB", "InnerA", "InnerB"]
const CODES := ["AIM9X", "AIM120", "AIM7", "AGM88", "AGM65", "GBU24"]
# Distance from the body centreline to the shoe, excluding fins.
const RADII := [.064, .089, .102, .124, .148, .214]
const TIP_TILT := -.053
# Aft ends of the wingtip rails, measured along each tilted mount.
const FALCON_TIP_END := 1.30472
const HORNET_TIP_END := 1.39694
const EAGLE_PYLONS := "res://models/local/eagle_pylons.glb"
const EAGLE_PARTS := PARTS + ["InnerAim7", "InnerAgm88"]
# Key by station choice, since the same model fits both side rails.
# Starboard store centres and roll about +Z. Mirror both for the port side.
const EAGLE_MOUNTS := {
	"OuterA": ["AIM9X", Vector4(3.335, .077, 1.10, 90)],
	"OuterB": ["AIM120", Vector4(3.387, .077, .80, 90)],
	"MidA": ["AIM9X", Vector4(2.533, .077, 1.10, -90)],
	"MidB": ["AIM120", Vector4(2.481, .077, .80, -90)],
	"InnerA": ["AGM65", Vector4(2.934, -.379, 1.40, 0)],
	"InnerB": ["GBU24", Vector4(2.934, -.445, 1.00, 0)],
	"InnerAim7": ["AIM7", Vector4(2.934, -.377, 1.20, 0)],
	"InnerAgm88": ["AGM88", Vector4(2.934, -.379, 1.20, 0)],
}
const PYLON_SCENES := {
	"Block52": "res://models/local/falcon_blk52_pylons.glb",
	"Falcon": "res://models/local/falcon_pylons.glb",
	"Hornet": "res://models/local/hornet_pylons.glb",
}
# Centreline clearance from the two lower guide strips on F-16-rails.
const FALCON_DROPS := {"AIM7": .121, "AGM88": .137, "AGM65": .148, "GBU24": .277}
const BLK52_DROPS := {"AIM7": .103, "AGM88": .133, "AGM65": .169, "GBU24": .266}
# Distance below the original contact pads, then offset aft in rail space.
const HORNET_OFFSETS := {
	"AIM7": Vector2(.107, 0), "AGM88": Vector2(.140, 0),
	"AGM65": Vector2(.163, .40), "GBU24": Vector2(.244, 0),
}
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


static func _fit_eagle_pylons(jet: Node3D) -> bool:
	if not ResourceLoader.exists(EAGLE_PYLONS):
		return false
	var scene := load(EAGLE_PYLONS) as PackedScene
	if not scene:
		return false
	var source := scene.instantiate()
	var original := source.get_node_or_null("EaglePylons") as MeshInstance3D
	if not original or not original.mesh:
		source.free()
		return false
	# One textured assembly shared by all three station pairs on this jet.
	var pylons := MeshInstance3D.new()
	pylons.name = "EaglePylons"
	pylons.mesh = original.mesh
	pylons.hide()
	jet.add_child(pylons)
	source.free()
	return true


static func fit(jet: Node3D, prefix: String) -> void:
	if prefix == "Falcon" and jet.has_node("jet"):
		prefix = "Bundled"
	elif not STATIONS.has(prefix) or not jet.has_node(prefix + "Body"):
		return
	if jet.has_node(PARTS[0]) or not Pack.available():
		return
	var eagle := prefix == "Eagle" and _fit_eagle_pylons(jet)
	if not _shoe and not eagle:
		_shoe = BoxMesh.new()
		_shoe.size = Vector3(.068, .06, 1.24)
		var alloy := StandardMaterial3D.new()
		alloy.albedo_color = Color("56616c")
		alloy.metallic = .55
		_shoe.material = alloy
	var rails: Node3D
	var block52 := prefix == "Falcon" and ResourceLoader.exists(PYLON_SCENES.Block52)
	var rail_path: String = PYLON_SCENES.Block52 if block52 else PYLON_SCENES.get(prefix, "")
	if not rail_path.is_empty() and ResourceLoader.exists(rail_path):
		var scene := load(rail_path) as PackedScene
		if scene:
			rails = scene.instantiate()
	# Older exports combine the tanks and saddles. Keep their original menu.
	var separate := block52 and rails != null and rails.has_node("TankPort")
	var parts := EAGLE_PARTS if prefix == "Eagle" else PARTS
	for i in (2 if separate else parts.size()):
		var pair := Node3D.new()
		pair.name = parts[i]
		pair.hide()
		jet.add_child(pair)
		var tip := i < 2 and prefix != "Eagle"
		var station: Vector3 = STATIONS[prefix][mini(i >> 1, 2)]
		var code: String = EAGLE_MOUNTS[parts[i]][0] if prefix == "Eagle" else CODES[i]
		for side in [-1, 1]:
			var mount := Node3D.new()
			mount.name = "Port" if side < 0 else "Starboard"
			mount.position = station * Vector3(side, 1, 1)
			pair.add_child(mount)
			var body := Pack.item(code)
			if eagle:
				var pos: Vector4 = EAGLE_MOUNTS[parts[i]][1]
				mount.position = Vector3(side * pos.x, pos.y, pos.z)
				mount.rotation.z = deg_to_rad(side * pos.w)
				mount.add_child(body)
				continue
			var support := MeshInstance3D.new()
			var original: MeshInstance3D
			if rails and not tip:
				var station_name := "Mid" if i < 4 else "Inner"
				original = rails.get_node_or_null(station_name + str(mount.name))
			if tip:
				support.name = "Shoe"
				support.mesh = _shoe
				support.position.x = side * .084
				body.position.x = side * (.113 + RADII[i])
				if separate:
					body.position.z = FALCON_TIP_END - (body.transform * body.get_aabb()).end.z
				elif prefix == "Hornet":
					body.position.z = HORNET_TIP_END - (body.transform * body.get_aabb()).end.z
				# The two local rails rise slightly towards the tail.
				if prefix != "Bundled":
					mount.rotation.x = TIP_TILT
			elif original and original.mesh:
				support.name = "Pylon"
				support.mesh = original.mesh
				# The donor's two materials have their own UVs, not the Falcon paint atlas.
				if not block52:
					support.material_override = jet.get_node(prefix + "Body").mesh.surface_get_material(0)
				mount.position = original.position
				var axis: Basis
				var offset: Vector2
				if block52:
					axis = Basis(Vector3.RIGHT, -deg_to_rad(2.5))
					offset = Vector2(BLK52_DROPS[CODES[i]], 0)
				elif prefix == "Falcon":
					axis = Basis(Vector3.RIGHT, -deg_to_rad(3))
					offset = Vector2(FALCON_DROPS[CODES[i]], 0)
				else:
					# The Hornet's saddles also toe out. Keep the pivot for wing flex.
					mount.set_meta("rail_origin", original.position)
					axis = Basis(Vector3.UP, -side * deg_to_rad(3)) * Basis(Vector3.RIGHT, -.0658)
					offset = HORNET_OFFSETS[CODES[i]]
				body.position = axis * Vector3(0, -offset.x, offset.y)
				body.basis = axis * body.basis
			else:
				support.name = "Pylon"
				support.mesh = pylon_mesh()
				body.position.y = -(.31 + RADII[CODES.find(code)])
			mount.add_child(support)
			mount.add_child(body)
	if rails:
		if separate:
			Block52.fit(jet, rails)
		elif block52:
			var tanks := rails.get_node_or_null("InnerTanks") as MeshInstance3D
			if tanks and tanks.mesh:
				tanks.hide()
				tanks.owner = null
				rails.remove_child(tanks)
				jet.add_child(tanks)
		rails.free()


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
				rest = mount.get_meta("rail_origin", rest)
				var hinge := Vector3(side * pivot.x, pivot.y, 0)
				var turn := Basis(Vector3.BACK, side * fold if i < 2 else 0.0)
				mount.basis = turn * Basis(Vector3.RIGHT, TIP_TILT if i < 2 else 0.0)
				mount.position = hinge + turn * (rest - hinge)
				mount.position.y += flex * (absf(rest.x) - 1.54)


static func pylon_mesh() -> ArrayMesh:
	if not _pylon:
		_pylon = _make_pylon()
	return _pylon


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
