extends Node3D
## The Blender kit exports the curves used for both traffic and deck contact.

const Geo := preload("res://scenery/rio/geo.gd")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
const Kit := preload("res://models/rio/landmarks.glb")
const Wonders := preload("res://models/rio/wonders.glb")
const Shore := preload("res://scenery/rio/beach/shore.gd")
const PIER := 7 # The museum stands over the bay, at sea level.
const WHEEL := 11
const AXLE := 46.5 # Height of the wheel's axle, metres.
const FIRST_WONDER := 5
const PAINT := [Color.WHITE, Color.SILVER, Color.DIM_GRAY, Color.STEEL_BLUE,
		Color.DARK_RED, Color.GOLDENROD]


class Deck:
	var path := Curve3D.new()
	var piers := PackedVector3Array()
	var half: float
	var lanes: int
	var length: float
	var per_lane: int

	func _init(art: MeshInstance3D) -> void:
		var data: Dictionary = art.get_meta("extras")
		half = data.width / 2.0
		lanes = 8 if half > 10 else 3
		path.bake_interval = 4
		for i in range(0, data.path.size(), 3):
			path.add_point(art.position + Vector3(data.path[i], data.path[i + 2], data.path[i + 1]))
		for i in range(0, data.piers.size(), 3):
			piers.append(art.position + Vector3(data.piers[i], data.piers[i + 2], data.piers[i + 1]))
		length = path.get_baked_length()
		per_lane = int(length / (135 if lanes == 8 else 67))

	func move(traffic: MultiMesh, index: int, time: float) -> int:
		for lane in lanes:
			# The main span has four lanes each way. Both ramp paths are
			# already ordered in the direction of travel.
			var direction := -1.0 if lanes == 8 and lane < 4 else 1.0
			var offset := (lane - (lanes - 1) * .5) * 3.55
			var speed := 23 - absf(offset) * .53 if lanes == 8 else 13.0 + lane
			for i in per_lane:
				var distance := fposmod((i + lane * .38) * length / per_lane
						+ direction * speed * time + sin(index * 3.25) * 18, length)
				var axis := path.sample_baked(distance + 1) - path.sample_baked(distance - 1)
				var side := axis.cross(Vector3.UP).normalized()
				var center := path.sample_baked(distance) + side * offset + Vector3.UP * .1
				var basis := Basis(axis.normalized() * direction, side.cross(axis).normalized(),
						side * direction)
				traffic.set_instance_transform(index, Transform3D(basis, center))
				index += 1
		return index

	func contact(p: Vector3) -> bool:
		for i in range(1, path.point_count):
			var a := path.get_point_position(i - 1)
			var b := path.get_point_position(i)
			var closest := Geometry3D.get_closest_point_to_segment(p, a, b)
			var d := p - closest
			var depth := 7.2 if a.distance_to(b) > 150 else 4.4
			if d.y >= -depth and d.y <= 1.1 and d.x*d.x + d.z*d.z <= half * half:
				return true
		for pier in piers:
			var d := p - pier
			if d.y < 0 and d.x*d.x + d.z*d.z < half * half:
				return true
		return false


var _sites: Array[MeshInstance3D] = []
var _lights := Node3D.new()
var _glow: Array[StandardMaterial3D] = []
var _ropes: Array[MeshInstance3D] = []
var _cabins: Array[MeshInstance3D] = []
var _traffic := MultiMesh.new()
var _decks: Array[Deck] = []
var _time := 0.0
var _shapes: Array = []
var _star: MeshInstance3D
var _shore: Shore


func setup(city: Node3D) -> void:
	var kit := Kit.instantiate()
	add_child(kit)
	var wonders := Wonders.instantiate()
	for art in wonders.get_children():
		art.owner = null
		art.reparent(kit, false)
	wonders.free()
	_lights.name = "BridgeLights"
	add_child(_lights)
	_sites.resize(Reserves.SITES.size())
	var count := 0
	for art: MeshInstance3D in kit.get_children():
		var data: Dictionary = art.get_meta("extras", {})
		if data.has("path"):
			var west: Array = Reserves.BRIDGES[0]
			art.position = Geo.world(west[0], west[1], 0)
			var lights := kit.get_node(str(art.name) + "Lights") as MeshInstance3D
			lights.reparent(_lights, false)
			lights.position = art.position
			var deck := Deck.new(art)
			_decks.append(deck)
			count += deck.lanes * deck.per_lane
		elif data.has("site"):
			var site: Array = Reserves.SITES[data.site]
			art.position = Geo.world(site[0], site[1], 0)
			art.position.y = city.height_at(art.position.x, art.position.z)
			if data.site == PIER:
				art.position.y = 0.0
			_sites[data.site] = art
			if data.has("solids"):
				art.rotation_degrees.y = -data.heading
				_shapes.append([art, art.get_aabb(), data.solids, data.drums])
			for i in art.mesh.get_surface_count():
				var material := art.mesh.surface_get_material(i).duplicate() as StandardMaterial3D
				material.emission = material.albedo_color * Color("ffedce")
				material.emission_energy_multiplier = 1.6 if data.site == 0 else .45
				if data.has("solids"):
					_wash(material)
				art.set_surface_override_material(i, material)
				_glow.append(material)
	_sites[0].rotation_degrees.y = 90
	_shore = Shore.new()
	add_child(_shore)
	_shore.setup(city)
	_star = kit.get_node("RioStarRim")
	_star.reparent(_sites[WHEEL], false)
	_star.position.y = AXLE
	_cableway(kit, 1)
	_cableway(kit, 3)
	_fleet(kit.get_node("Sedan"), count)
	seek(0)
	set_night(false)


# Floodlights on the walls, warm windows and bright lamps.
func _wash(material: StandardMaterial3D) -> void:
	var part := material.resource_name
	var glow := .13
	if "lamp" in part:
		glow = 9.0
	elif "window" in part or "stained" in part:
		glow = .8
		material.emission = Color("ffc98a") if "window" in part else Color("5b8fd6")
	elif "membrane" in part or "white" in part:
		glow = .34
	elif "turf" in part or "seats" in part:
		glow = .5
	material.emission_energy_multiplier = glow


func _fleet(sedan: MeshInstance3D, count: int) -> void:
	sedan.visible = false
	_traffic.mesh = sedan.mesh.duplicate()
	var body := sedan.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	body.vertex_color_use_as_albedo = true
	_traffic.mesh.surface_set_material(0, body)
	_traffic.transform_format = MultiMesh.TRANSFORM_3D
	_traffic.use_colors = true
	_traffic.instance_count = count
	for i in count:
		_traffic.set_instance_color(i, PAINT[(i * 13 + i / 7) % PAINT.size()])
	var group := MultiMeshInstance3D.new()
	group.name = "Traffic"
	group.multimesh = _traffic
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(group)


func _cableway(kit: Node3D, first: int) -> void:
	var top := _sites[first]
	var bottom := _sites[first + 1]
	# Raise the uphill platform so cabins clear the crest before descending.
	top.position.y += 10
	bottom.position.y += 2
	var axis := bottom.position - top.position
	var side := axis.cross(Vector3.UP).normalized()
	top.rotation.y = -atan2(axis.z, axis.x)
	bottom.rotation.y = top.rotation.y
	var rope := kit.get_node("Cable") as MeshInstance3D
	if first != 1:
		rope = rope.duplicate()
		add_child(rope)
	# Shear the exported 500 m catenary along the surveyed incline; keep
	# vertical sag and separation of the two ropes in metres.
	rope.transform = Transform3D(Basis(axis / 500, Vector3.UP, side), top.position + Vector3.UP * 9.5)
	_ropes.append(rope)
	for lane in 2:
		var car := kit.get_node("Bondinho") as MeshInstance3D
		if not _cabins.is_empty():
			car = car.duplicate()
			add_child(car)
		car.rotation.y = top.rotation.y
		_cabins.append(car)


func set_night(on: bool) -> void:
	_lights.visible = on
	if _shore:
		_shore.set_night(on)
	for material in _glow:
		material.emission_enabled = on


func advance(delta: float) -> void:
	seek(_time + delta)


func seek(seconds: float) -> void:
	_time = seconds
	if _shore:
		_shore.seek(seconds)
	if _star:
		_star.rotation.z = fposmod(seconds * TAU / 300.0, TAU) # One turn in five minutes.
	var index := 0
	for deck in _decks:
		index = deck.move(_traffic, index, seconds)
	for i in _cabins.size():
		var side := 1.0 if i % 2 else -1.0
		var t := .5 + side * .49 * cos(seconds * PI / 120 + (i / 2) * 2.0)
		_cabins[i].position = _ropes[i / 2].transform * Vector3(500*t, -4 - 64*t*(1-t), side*3)


func contact(p: Vector3) -> bool:
	var local := _sites[0].to_local(p)
	var x := absf(local.x)
	var z := absf(local.z)
	if local.y >= 0 and local.y <= 38:
		if local.y < 8 and x < 6.4 and z < 6.4:
			return true
		if x < 4.9 - .104 * (local.y - 8) and z < 3.6 - .047 * (local.y - 8):
			return true
		if x < 14 and z < 1.7 and local.y >= 23 + x * .55 and local.y < 32.4:
			return true
	var rim := _sites[WHEEL].to_local(p) - Vector3.UP * AXLE
	if absf(rim.z) < 1.8 and Vector2(rim.x, rim.y).length() < 44.5:
		return true
	for shape in _shapes:
		if _shape_contact(shape, shape[0].to_local(p)):
			return true
	for i in range(1, FIRST_WONDER):
		if _sites[i].get_aabb().has_point(_sites[i].to_local(p)):
			return true
	for cabin in _cabins:
		if cabin.get_aabb().has_point(cabin.to_local(p)):
			return true
	if p.y < 72:
		for deck in _decks:
			if deck.contact(p):
				return true
	return false


# Boxes, then elliptical rings that leave the inside of a stadium open.
func _shape_contact(shape: Array, p: Vector3) -> bool:
	if not shape[1].has_point(p):
		return false
	var boxes: Array = shape[2]
	for i in range(0, boxes.size(), 6):
		if p.x > boxes[i] and p.x < boxes[i + 1] and p.z > boxes[i + 2] \
				and p.z < boxes[i + 3] and p.y > boxes[i + 4] and p.y < boxes[i + 5]:
			return true
	var drums: Array = shape[3]
	for i in range(0, drums.size(), 7):
		if p.y > drums[i + 5] and p.y < drums[i + 6]:
			var reach := Vector2((p.x - drums[i]) / drums[i + 2], (p.z - drums[i + 1]) / drums[i + 3]).length()
			if reach < 1.0 and reach >= drums[i + 4]:
				return true
	return false
