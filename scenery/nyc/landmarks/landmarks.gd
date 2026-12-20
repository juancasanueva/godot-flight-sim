extends Node3D
## GLB extras hold each model's geographic anchors, vertical profile and
## dimensions. Drive the cars and contact checks from the very same sections.

const Geo := preload("res://scenery/nyc/geo.gd")
const Kit := preload("res://models/nyc/landmarks.glb")
const PAINT := [Color.WHITE, Color.SILVER, Color.DIM_GRAY, Color.STEEL_BLUE,
		Color.DARK_RED, Color.GOLDENROD]

var _lights := Node3D.new()
var _traffic := MultiMesh.new()
var _bridges: Array[MeshInstance3D] = []
var _sites: Array[MeshInstance3D] = []
var _floodlit: Array[StandardMaterial3D] = []
var _time := 0.0


func setup(bay: Node3D) -> void:
	var kit := Kit.instantiate()
	add_child(kit)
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
	advance(0.0)
	set_night(false)


func set_night(on: bool) -> void:
	_lights.visible = on
	for mat in _floodlit:
		mat.emission_enabled = on


static func _cars_per_lane(data: Dictionary) -> int:
	return int(data.profile[6] / 65.0)


static func _deck(profile: Array, x: float) -> float:
	var i := 0 if x < profile[2] else (2 if x < profile[4] else 4)
	return remap(x, profile[i], profile[i + 2], profile[i + 1], profile[i + 3])


func advance(delta: float) -> void:
	seek(_time + delta)


func seek(seconds: float) -> void:
	_time = seconds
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
	for site in _sites:
		var local := site.to_local(p)
		var data: Dictionary = site.get_meta("extras")
		if data.has("ramps"):
			if local.length_squared() < 600.0 * 600.0 and _ramp_contact(local, data.ramps):
				return true
			continue
		if local.y < 0.0 or local.y > data.site[3]:
			continue
		var width: float = data.site[4]
		if site.name == &"Liberty":
			width = 15.0 if local.y < 47.0 else 9.0
		elif local.y > data.site[3] * 0.8:
			width = 5.0
		if maxf(absf(local.x), absf(local.z)) <= width:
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
		for tower in data.towers:
			if absf(local.x - tower) < 6 and local.y < data.height:
				if absf(local.z) > half - 3 or local.y < h or local.y > data.height - 5:
					return true
				if span.name == &"Brooklyn" and absf(local.z) < 2.0:
					return true
	return false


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
