extends Node3D
## Bridge coordinates and landmark cutouts are shared with the survey compiler.
## The GLB contains the matching tower section, deck lengths and ramp paths.

const Geo := preload("res://scenery/paris/geo.gd")
const Reserves := preload("res://scenery/paris/landmarks/reserves.gd")
const Kit := preload("res://models/paris/landmarks.glb")
const Solids := preload("res://scenery/world/solids.gd")
const Patrouille := preload("res://scenery/paris/life/patrouille.gd")
const NightDress := preload("res://scenery/paris/life/eiffel.gd")
const Balloon := preload("res://scenery/paris/life/balloon.gd")
const KITS := [preload("res://models/paris/monuments.glb"), preload("res://models/paris/modern.glb")]
const MILL_AXLE := Vector3(0, 17.6, 6.4)
const PAINT := [Color.WHITE, Color.SILVER, Color.DIM_GRAY, Color.STEEL_BLUE,
		Color.DARK_RED, Color.GOLDENROD]

var _lights := Node3D.new()
var _traffic := MultiMesh.new()
var _bridges: Array[MeshInstance3D] = []
var _sites: Array[MeshInstance3D] = []
var _floodlit: Array[StandardMaterial3D] = []
var _flyover: MeshInstance3D
var _routes: Array[Curve3D] = []
var _time := 0.0
var _shapes: Array = []
var _sails: MeshInstance3D
var _air := Patrouille.new()
var _dress := NightDress.new()
var _balloon := Balloon.new()


func setup(city: Node3D) -> void:
	var kit := Kit.instantiate()
	add_child(kit)
	for scene: PackedScene in KITS:
		var part := scene.instantiate()
		for art in part.get_children():
			art.owner = null
			art.reparent(kit, false)
		part.free()
	_lights.name = "BridgeLights"
	add_child(_lights)
	var count := 0
	for obj: MeshInstance3D in kit.get_children():
		if obj.name in [&"Sedan", &"MoulinSails"] or obj.name.ends_with("Lights"):
			continue
		var data: Dictionary = obj.get_meta("extras")
		if data.has("bridge"):
			var geo: Array = Reserves.BRIDGES[data.bridge]
			obj.position = Geo.world(geo[0], geo[1], 0)
			var delta := Geo.world(geo[2], geo[3], 0) - obj.position
			obj.rotation.y = -atan2(delta.z, delta.x)
			_bridges.append(obj)
			count += _lanes(geo) * _per_lane(data.length)
		else:
			if data.has("ramps"):
				obj.position = Geo.world(2.3587, 48.9004, 0)
				_flyover = obj
				for path in data.ramps:
					var route := Curve3D.new()
					for i in range(0, path.size(), 3):
						route.add_point(Vector3(path[i], path[i + 2], path[i + 1]))
					_routes.append(route)
					count += _per_lane(route.get_baked_length())
			else:
				var site: Array = Reserves.SITES[data.site]
				obj.position = Geo.world(site[0], site[1], 0)
				if data.has("solids"):
					obj.rotation_degrees.y = -data.heading
					_shapes.append([obj, obj.get_aabb(), data.solids, data.drums])
				else:
					obj.rotation_degrees.y = data.yaw
					_sites.append(obj)
				_floodlight(obj)
			obj.position.y = city.height_at(obj.position.x, obj.position.z)
		var lamps := kit.get_node_or_null(str(obj.name) + "Lights") as MeshInstance3D
		if lamps:
			lamps.reparent(_lights, false)
			lamps.transform = obj.transform
	_sails = kit.get_node("MoulinSails")
	_sails.reparent(kit.get_node("MoulinRouge"), false)
	_sails.position = MILL_AXLE
	_floodlight(_sails)
	add_child(_air)
	_air.setup(preload("res://scenery/terrain/micro.png"))
	add_child(_balloon)
	_balloon.setup(city)
	var tower := kit.get_node("Eiffel") as MeshInstance3D
	add_child(_dress)
	_dress.setup(tower.get_meta("extras").section)
	_dress.transform = tower.transform
	var sedan := kit.get_node("Sedan") as MeshInstance3D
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
	seek(0.0)
	set_night(false)


func _floodlight(obj: MeshInstance3D) -> void:
	for i in obj.mesh.get_surface_count():
		var mat := obj.mesh.surface_get_material(i) as StandardMaterial3D
		if not mat.emission_enabled:
			mat = mat.duplicate()
			mat.emission = mat.albedo_color * Color("ffcd88")
			mat.emission_energy_multiplier = 2.6 if obj.name == &"Eiffel" else 0.47
			if mat.resource_name.begins_with("Paris "):
				_wash(mat)
			obj.set_surface_override_material(i, mat)
			_floodlit.append(mat)


# Warm light on the stone, lit rooms behind the glass, gilding that glows.
func _wash(material: StandardMaterial3D) -> void:
	var part := material.resource_name
	var glow := .30
	if "lamp" in part:
		glow = 9.0
	elif "window" in part:
		glow = 1.3
		material.emission = Color("ffbf78")
	elif "stained" in part:
		glow = .55
		material.emission = Color("6d7fc4")
	elif "skylight" in part or "sail" in part:
		glow = .42
		material.emission = Color("ffe0ae")
	elif "gilding" in part:
		glow = .85
	elif "roof" in part or "zinc" in part or "slate" in part or "cladding" in part:
		glow = .10
	elif "turf" in part or "seats" in part:
		glow = .55
		material.emission = material.albedo_color
	elif "mill" in part:
		glow = 1.6
		material.emission = Color("c02418")
	elif "mirror" in part or "pool" in part or "paving" in part:
		glow = .04
	material.emission_energy_multiplier = glow


func set_night(on: bool) -> void:
	_lights.visible = on
	_dress.set_night(on)
	_air.set_night(1.0 if on else 0.0)
	for mat in _floodlit:
		mat.emission_enabled = on


static func _lanes(span: Array) -> int:
	if span.size() > 5:
		return span[5]
	var width: float = span[4]
	return 0 if width < 6 else (2 if width <= 25 else 4)


static func _per_lane(length: float) -> int:
	return int(length / 24.0)


static func _deck(x: float, length: float) -> float:
	return 5.0 + 5.0 * minf(1.0, length / 90.0) * (1.0 - pow(2.0 * x / length - 1.0, 2))


func advance(delta: float) -> void:
	seek(_time + delta)


func seek(seconds: float) -> void:
	_time = seconds
	_air.seek(seconds)
	_dress.seek(seconds)
	_balloon.seek(seconds)
	if _sails:
		_sails.rotation.z = -fposmod(seconds * 0.42, TAU)
	var idx := 0
	for span in _bridges:
		var data: Dictionary = span.get_meta("extras")
		var width: float = Reserves.BRIDGES[data.bridge][4]
		var count := _per_lane(data.length)
		for lane in _lanes(Reserves.BRIDGES[data.bridge]):
			var direction := -1.0 if lane % 2 == 0 else 1.0
			var offset := width * (0.12 if lane < 2 else 0.28)
			if span.name == &"BirHakeim":
				offset = 6.5 # Two carriageways flank the elevated Métro.
			var pose := span.transform
			if direction < 0:
				pose.basis *= Basis(Vector3.UP, PI)
			for i in count:
				var speed := 11.0 if lane < 2 else 9.0
				var x := fposmod((i + 0.21 * lane) * data.length / count + direction * speed * _time
						+ 5.0 * sin(idx * 4.3), data.length)
				pose.origin = span.transform * Vector3(x, _deck(x, data.length) + .1, direction * offset)
				_traffic.set_instance_transform(idx, pose)
				idx += 1
	for route in _routes:
		var length := route.get_baked_length()
		var count := _per_lane(length)
		for i in count:
			var distance := fposmod((i + .5) * length / count + 15.0 * _time, length)
			var tangent := route.sample_baked(distance + 1) - route.sample_baked(distance - 1)
			var basis := Basis(Vector3.UP, -atan2(tangent.z, tangent.x))
			var origin := _flyover.position + route.sample_baked(distance) + Vector3.UP * .1
			_traffic.set_instance_transform(idx, Transform3D(basis, origin))
			idx += 1


func contact(p: Vector3) -> bool:
	for shape: Array in _shapes:
		var inside: Vector3 = shape[0].to_local(p)
		if shape[1].has_point(inside) and Solids.contact(shape[2], shape[3], inside):
			return true
	for site in _sites:
		var local := site.to_local(p)
		if p.y >= site.position.y and _site_contact(site, local):
			return true
	for span in _bridges:
		var local := span.to_local(p)
		var data: Dictionary = span.get_meta("extras")
		var half := float(Reserves.BRIDGES[data.bridge][4]) / 2.0
		if local.x < 0 or local.x > data.length or absf(local.z) > half:
			continue
		var h := _deck(local.x, data.length)
		var piers: Array = data.piers
		var i := 1
		while local.x > piers[i]:
			i += 1
		var pier := minf(local.x - piers[i - 1], piers[i] - local.x)
		var t := inverse_lerp(piers[i - 1], piers[i], local.x)
		var vault := h - 2.35 - 2.8 * pow(2 * t - 1, 2)
		if local.y >= vault and local.y <= h + 1.2:
			return true
		if local.y < h and pier < 2.0:
			return true
		if span.name == &"AlexandreIII" and pier < 3 and absf(local.z) > half - 4 and local.y < 28:
			return true
		if span.name == &"BirHakeim" and absf(local.z) < 3.2 and absf(local.y - h - 7) < 1:
			return true
	var local := _flyover.to_local(p)
	if local.length_squared() < 350.0 * 350.0:
		for route in _routes:
			var a := route.get_point_position(0)
			for i in range(1, route.point_count):
				var b := route.get_point_position(i)
				var d := Geometry3D.get_closest_point_to_segment(local, a, b) - local
				if d.length_squared() < 20 and d.y >= -1 and d.y <= 2:
					return true
				a = b
	return false


static func _site_contact(site: MeshInstance3D, local: Vector3) -> bool:
	var p := local.abs()
	var w := maxf(p.x, p.z)
	if w > 67:
		return false
	match site.name:
		&"Eiffel":
			if p.y > 330:
				return false
			if p.y > 300:
				return w <= 2
			if p.y >= 272:
				return w <= 10
			if p.y < 5:
				return w <= 63 and minf(p.x, p.z) >= 39
			if p.y >= 52 and p.y <= 62:
				return w <= 36
			if p.y >= 112 and p.y <= 122:
				return w <= 19
			var section: Array = site.get_meta("extras").section
			for i in range(2, section.size(), 2):
				if p.y <= section[i]:
					var radius := remap(p.y, section[i - 2], section[i], section[i - 1], section[i + 1])
					return w <= radius + 1 and (p.y >= 43 or minf(p.x, p.z) >= radius - 20)
		&"Triomphe":
			if p.x > 14 or p.z > 24 or p.y > 50:
				return false
			var main := p.z < 9 and p.y < 20 + sqrt(81 - p.z * p.z)
			var side := p.x < 4 and p.y < 15 + sqrt(16 - p.x * p.x)
			return not main and not side
		&"Louvre":
			return w <= 18 - 0.82 * p.y
		&"Montparnasse":
			return p.x < 32 and p.z < 16 and p.y < 210
		&"Obelisk":
			var section: Array = site.get_meta("extras").section
			for i in range(2, section.size(), 2):
				if p.y <= section[i]:
					return w <= remap(p.y, section[i - 2], section[i], section[i - 1], section[i + 1])
	return false
