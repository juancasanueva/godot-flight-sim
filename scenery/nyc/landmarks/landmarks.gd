extends Node3D
## The kits' own extras hold dimensions, bridge profiles and contact shapes;
## reserves.gd says where each building stands. Drive the cars and contact
## checks from the very same sections.

const Geo := preload("res://scenery/nyc/geo.gd")
const Kit := preload("res://models/nyc/landmarks.glb")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const Dress := preload("res://scenery/nyc/landmarks/dress.gd")
const Bustle := preload("res://scenery/nyc/life/bustle.gd")
const Solids := preload("res://scenery/world/solids.gd")
const KITS := [preload("res://models/nyc/midtown.glb"), preload("res://models/nyc/downtown.glb"),
	preload("res://models/nyc/boroughs.glb")]
## Floodlit crowns: colour and the height where the light starts.
const CROWNS := {
	"EmpireState": [Color(1.0, 0.97, 0.92), 257.0], "Chrysler": [Color(1.0, 0.95, 0.85), 186.0],
	"Rockefeller": [Color(1.0, 0.86, 0.66), 190.0], "MetLife": [Color(0.9, 0.95, 1.0), 240.0],
	"Woolworth": [Color(1.0, 0.80, 0.50), 108.0], "WallStreet40": [Color(1.0, 0.82, 0.55), 206.0],
	"PineStreet70": [Color(1.0, 0.84, 0.60), 214.0], "Municipal": [Color(1.0, 0.82, 0.55), 92.0],
	"MetropolitanLife": [Color(1.0, 0.86, 0.62), 126.0], "Williamsburgh": [Color(1.0, 0.80, 0.52), 92.0],
	"Waldorf": [Color(1.0, 0.86, 0.60), 158.0], "Flatiron": [Color(1.0, 0.80, 0.52), 66.0],
	"BankOfAmerica": [Color(0.55, 0.75, 1.0), 238.0], "OneWorld": [Color(0.6, 0.8, 1.0), 398.0],
	"RiversideChurch": [Color(1.0, 0.82, 0.55), 74.0], "SanRemo": [Color(1.0, 0.84, 0.6), 62.0],
	"BrooklynTower": [Color(1.0, 0.72, 0.42), 236.0], "HudsonStreet30": [Color(0.8, 0.9, 1.0), 212.0],
}
const HUB := Vector3(446, 25.5, -113) # The Wonder Wheel's axle.
const PAINT := [Color.WHITE, Color.SILVER, Color.DIM_GRAY, Color.STEEL_BLUE,
		Color.DARK_RED, Color("f2ae1b"), Color("f2ae1b")]

var _lights := Node3D.new()
var _traffic := MultiMesh.new()
var _bridges: Array[MeshInstance3D] = []
var _sites: Array[MeshInstance3D] = []
var _floodlit: Array[StandardMaterial3D] = []
var _time := 0.0
var _shapes: Array = []
var _dress := Dress.new()
var _bustle := Bustle.new()
var _wheel: MeshInstance3D
var _bay: Node3D


func setup(bay: Node3D) -> void:
	_bay = bay
	var kit := Kit.instantiate()
	add_child(kit)
	for scene: PackedScene in KITS:
		_place(scene.instantiate(), bay)
	_lights.name = "BridgeLights"
	add_child(_lights)
	var count := 0
	for obj: MeshInstance3D in kit.get_children():
		if obj.name == &"Sedan" or obj.name.ends_with("Lights"):
			continue
		var data: Dictionary = obj.get_meta("extras")
		if data.has("site"):
			var site: Array = data.site
			obj.position = Geo.world(site[0], site[1], 0)
			if not data.has("ramps"):
				obj.position.y = bay.height_at(obj.position.x, obj.position.z)
			obj.rotation_degrees.y = site[2]
			_sites.append(obj)
			if obj.name == &"Liberty":
				# Simulate the floodlights without extra real-time shadow maps.
				for i in obj.mesh.get_surface_count():
					var mat := obj.mesh.surface_get_material(i) as StandardMaterial3D
					if not mat.emission_enabled:
						mat = mat.duplicate()
						mat.emission = mat.albedo_color
						mat.emission_energy_multiplier = 0.52
						obj.set_surface_override_material(i, mat)
						_floodlit.append(mat)
		else:
			var geo: Array = data.geo
			obj.position = Geo.world(geo[0], geo[1], 0)
			var delta := Geo.world(geo[2], geo[3], 0) - obj.position
			obj.rotation.y = -atan2(delta.z, delta.x)
			_bridges.append(obj)
			count += _cars_per_lane(data) * 4
		var lamps := kit.get_node_or_null(str(obj.name) + "Lights") as MeshInstance3D
		if lamps:
			lamps.reparent(_lights, false)
			lamps.transform = obj.transform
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
	add_child(_bustle)
	_bustle.setup(bay, _dress)
	advance(0.0)
	set_night(false)


func _place(kit: Node3D, bay: Node3D) -> void:
	add_child(kit)
	for model: MeshInstance3D in kit.get_children():
		_dress.apply(model)
		if model.name == &"WonderWheel":
			_wheel = model
			continue
		var site: Array = Reserves.SITES[str(model.name)]
		model.position = Geo.world(site[0], site[1], 0)
		model.position.y = bay.height_at(model.position.x, model.position.z)
		model.rotation_degrees.y = -site[2]
		var data: Dictionary = model.get_meta("extras")
		_shapes.append([model, model.get_aabb(), data.solids, data.drums, data.get("ramps", [])])
		if CROWNS.has(str(model.name)):
			var crown: Array = CROWNS[str(model.name)]
			var light: Color = crown[0]
			model.set_instance_shader_parameter("crown", Vector4(light.r, light.g, light.b, crown[1]))
	if _wheel and _wheel.get_parent() == kit:
		_wheel.reparent(kit.get_node("ConeyIsland"), false)
		_wheel.position = HUB


func set_night(on: bool) -> void:
	_lights.visible = on
	_dress.set_night(1.0 if on else 0.0)
	_bustle.set_night(1.0 if on else 0.0)
	for mat in _floodlit:
		mat.emission_enabled = on


static func _cars_per_lane(data: Dictionary) -> int:
	return int(data.profile[6] / 38.0)


static func _deck(profile: Array, x: float) -> float:
	var i := 0 if x < profile[2] else (2 if x < profile[4] else 4)
	return remap(x, profile[i], profile[i + 2], profile[i + 1], profile[i + 3])


func advance(delta: float) -> void:
	seek(_time + delta)


func seek(seconds: float) -> void:
	_time = seconds
	_dress.follow(_bay.get("facades"), seconds)
	_bustle.seek(seconds)
	if _wheel:
		_wheel.rotation.z = fposmod(seconds * 0.06, TAU)
	var idx := 0
	for span in _bridges:
		var data: Dictionary = span.get_meta("extras")
		var profile: Array = data.profile
		var length: float = profile[6]
		var count := _cars_per_lane(data)
		for lane in 4:
			var sign := -1.0 if lane < 2 else 1.0
			var z: float = sign * data.width * (0.17 if lane % 2 == 0 else 0.345)
			var speed := 23.0 if lane % 2 == 0 else 18.0
			var pose := span.transform
			if sign < 0:
				pose.basis *= Basis(Vector3.UP, PI)
			for i in count:
				var x := fposmod((i + 0.21 * lane) * length / count + sign * speed * _time
						+ 12.0 * sin(idx * 4.3), length)
				pose.origin = span.transform * Vector3(x, _deck(profile, x) + 0.1, z)
				_traffic.set_instance_transform(idx, pose)
				idx += 1


func contact(p: Vector3) -> bool:
	if _bustle.contact(p):
		return true
	for shape: Array in _shapes:
		var inside: Vector3 = shape[0].to_local(p)
		if shape[1].has_point(inside) and (Solids.contact(shape[2], shape[3], inside)
				or _ramp_contact(inside, shape[4])):
			return true
	for site in _sites:
		var local := site.to_local(p)
		var data: Dictionary = site.get_meta("extras")
		if data.has("ramps"):
			if local.length_squared() < 600.0 * 600.0 and _ramp_contact(local, data.ramps):
				return true
			continue
		if local.y < 0.0 or local.y > data.site[3]:
			continue
		if maxf(absf(local.x), absf(local.z)) <= (15.0 if local.y < 47.0 else 9.0):
			return true
	for span in _bridges:
		var local := span.to_local(p)
		var data: Dictionary = span.get_meta("extras")
		var half: float = data.width / 2.0
		if local.x < 0 or local.x > data.profile[6] or absf(local.z) > half + 6.0:
			continue
		var h := _deck(data.profile, local.x)
		if absf(local.z) <= half and local.y >= h - data.depth - 1 and local.y <= h + 1.5:
			return true
		if data.has("arch") and _arch_contact(data, local, half):
			return true
		for tower in data.towers:
			if absf(local.x - tower) < 6 and local.y < data.height:
				if absf(local.z) > half - 3 or local.y < h or local.y > data.height - 5:
					return true
				if span.name == &"Brooklyn" and absf(local.z) < 2.0:
					return true
	return false


# The ribs of a steel arch outside the deck edges.
static func _arch_contact(data: Dictionary, p: Vector3, half: float) -> bool:
	var arch: Array = data.arch
	if p.x < arch[0] or p.x > arch[1] or absf(p.z) < half - 2.0:
		return false
	var t: float = remap(p.x, arch[0], arch[1], -1.0, 1.0)
	var crown := lerpf(arch[3], arch[2], t * t)
	return p.y < crown + 1.5 and p.y > crown - 8.0 - 5.0 * absf(t)


static func _ramp_contact(p: Vector3, ramps: Array) -> bool:
	for path in ramps:
		var a := Vector3(path[0], path[2], path[1])
		for i in range(3, path.size(), 3):
			var b := Vector3(path[i], path[i + 2], path[i + 1])
			var d := Geometry3D.get_closest_point_to_segment(p, a, b) - p
			if d.length_squared() < 25 and d.y >= -1 and d.y <= 2:
				return true
			a = b
	return false
