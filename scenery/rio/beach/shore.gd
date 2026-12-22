extends Node3D
## Mosaic promenades, beach life and the gliders that leave Pedra Bonita.
## None of these parts have contact. The gliders follow the flight clock.

const Geo := preload("res://scenery/rio/geo.gd")
const Kit := preload("res://models/rio/shore.glb")
const WALKS := preload("res://scenery/rio/beach/walks.json")
const CLOTH := [Color("d8b11e"), Color("b3261f"), Color("1d5fa8"), Color("2c8a4b"), Color("d96a1f"),
		Color("e3ded0"), Color("c23a78"), Color("19808a")]
const SKIN := [Color("e0a27a"), Color("a86f4a"), Color("6f452c"), Color("c98a60")]
const RAMP := Vector2(-43.27904, -22.98794)
const LANDING := Vector2(-43.2668, -22.9993)
const FLIGHT := 420.0 # Seconds from the ramp to the sand.
const GLIDERS := 9
# Parasols per square of sand, eight metres a side.
const CROWD := 0.62

var _folk: Array[MultiMeshInstance3D] = []
var _walks: Array[ShaderMaterial] = []
var _lamps: Array[StandardMaterial3D] = []
var _gliders: Array[MeshInstance3D] = []
var _paths: Array[Curve3D] = []
var _city: Node3D


func setup(city: Node3D) -> void:
	_city = city
	var kit := Kit.instantiate()
	for i in WALKS.data.size():
		var walk: Dictionary = WALKS.data[i]
		_promenade(walk)
		_beach(walk, kit, i)
	for i in GLIDERS:
		_glider(kit, i)
	kit.free()
	seek(0.0)
	set_night(false)


func _points(walk: Dictionary) -> PackedVector3Array:
	var path := PackedVector3Array() # East, depth of the sand, south.
	var flat: Array = walk.points
	for i in range(0, flat.size(), 3):
		var p := Geo.project(flat[i], flat[i + 1])
		path.append(Vector3(p.x, flat[i + 2], p.y))
	return path


# The side of the walk that faces the sea.
func _seaward(path: PackedVector3Array, i: int) -> Vector2:
	var a := path[maxi(i - 1, 0)]
	var b := path[mini(i + 1, path.size() - 1)]
	return -Vector2(b.x - a.x, b.z - a.z).normalized().orthogonal()


func _promenade(walk: Dictionary) -> void:
	var path := _points(walk)
	var origin := path[0]
	origin.y = 0
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	const ACROSS := 4
	var rows := 0
	for i in path.size():
		var steps := 2 if i < path.size() - 1 else 1
		for k in steps:
			var next := path[mini(i + 1, path.size() - 1)]
			var t := k * 0.5
			var center := Vector2(path[i].x, path[i].z).lerp(Vector2(next.x, next.z), t)
			var side := _seaward(path, i).lerp(_seaward(path, mini(i + 1, path.size() - 1)), t).normalized()
			for j in ACROSS + 1:
				var x: float = (float(j) / ACROSS - 0.5) * walk.width
				var p := center + side * x
				tool.set_normal(Vector3.UP)
				tool.set_uv(Vector2(x, along))
				tool.add_vertex(Vector3(p.x, maxf(_city.height_at(p.x, p.y), 1.0) + 0.55, p.y) - origin)
			along += Vector2(next.x - path[i].x, next.z - path[i].z).length() * 0.5
			rows += 1
	for row in rows - 1:
		for j in ACROSS:
			var a := row * (ACROSS + 1) + j
			for index in [a, a + ACROSS + 2, a + 1, a, a + ACROSS + 1, a + ACROSS + 2]:
				tool.add_index(index)
	var stone := ShaderMaterial.new()
	stone.shader = preload("res://scenery/rio/beach/pavement.gdshader")
	stone.set_shader_parameter("pattern", int(walk.pattern))
	_walks.append(stone)
	var ribbon := MeshInstance3D.new()
	ribbon.name = "Promenade_" + walk.name
	ribbon.mesh = tool.commit()
	ribbon.material_override = stone
	ribbon.position = origin
	ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ribbon)


func _beach(walk: Dictionary, kit: Node3D, index: int) -> void:
	var path := _points(walk)
	var rng := RandomNumberGenerator.new()
	rng.seed = 1808 + index
	const RUN := 40 # Samples in one batch, about 500 m of beach.
	for first in range(0, path.size() - 1, RUN):
		var center := path[mini(first + RUN / 2, path.size() - 1)]
		center.y = 0
		var parasols: Array[Transform3D] = []
		var people: Array[Transform3D] = []
		var kiosks: Array[Transform3D] = []
		var posts: Array[Transform3D] = []
		for i in range(first, mini(first + RUN, path.size() - 1)):
			var side := _seaward(path, i)
			var at := Vector2(path[i].x, path[i].z)
			var length := at.distance_to(Vector2(path[i + 1].x, path[i + 1].z))
			var turn := Basis(Vector3.UP, atan2(side.x, side.y))
			var edge: float = walk.width * 0.5
			for n in int(length * path[i].y / 64.0 * CROWD):
				# The crowd is thickest towards the water.
				var out := edge + 9.0 + sqrt(rng.randf()) * maxf(path[i].y - 26.0, 0.0)
				var p := at + side * out + side.orthogonal() * rng.randf_range(-0.5, 0.5) * length
				var h: float = _city.height_at(p.x, p.y)
				if h < 0.9 or h > 9.0:
					continue
				var spin := Basis(Vector3.UP, rng.randf() * TAU)
				parasols.append(Transform3D(turn * Basis(Vector3.UP, rng.randf_range(-0.5, 0.5)), Vector3(p.x, h, p.y) - center))
				for friend in rng.randi_range(0, 2):
					var q := p + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(1.6, 4.0)
					h = _city.height_at(q.x, q.y)
					people.append(Transform3D(spin.scaled(Vector3.ONE * rng.randf_range(0.86, 1.06)), Vector3(q.x, h, q.y) - center))
			if i % 13 == 6:
				var p := at + side * (edge - 2.0)
				kiosks.append(Transform3D(turn, Vector3(p.x, _city.height_at(p.x, p.y) + 0.5, p.y) - center))
			if i % 52 == 30:
				var p := at + side * (edge + 9.0)
				posts.append(Transform3D(turn, Vector3(p.x, _city.height_at(p.x, p.y) - 0.1, p.y) - center))
		_folk.append(_batch(kit.get_node("BeachUmbrella"), parasols, center, CLOTH, rng, 2600.0))
		_folk.append(_batch(kit.get_node("Bather"), people, center, CLOTH, rng, 1000.0))
		_batch(kit.get_node("Kiosk"), kiosks, center, CLOTH, rng, 4500.0)
		_batch(kit.get_node("LifeguardPost"), posts, center, CLOTH, rng, 4500.0)


func _batch(part: MeshInstance3D, places: Array[Transform3D], center: Vector3, palette: Array,
		rng: RandomNumberGenerator, reach: float) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = _dyed(part.mesh)
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
		many.set_instance_color(i, palette[rng.randi_range(0, palette.size() - 1)])
	var group := MultiMeshInstance3D.new()
	group.multimesh = many
	group.position = center
	group.visibility_range_end = reach
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if reach > 2000.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(group)
	return group


var _dyes := {}


# One copy of each mesh, whose cloth takes the instance colour.
func _dyed(mesh: Mesh) -> Mesh:
	if not _dyes.has(mesh):
		var copy := mesh.duplicate() as Mesh
		for i in copy.get_surface_count():
			var material := copy.surface_get_material(i).duplicate() as StandardMaterial3D
			material.vertex_color_use_as_albedo = "cloth" in material.resource_name
			if "lamp" in material.resource_name:
				_lamps.append(material)
			copy.surface_set_material(i, material)
		_dyes[mesh] = copy
	return _dyes[mesh]


# Ridge lift in front of the ramp, then wide turns down to São Conrado.
func _glider(kit: Node3D, index: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 520 + index
	var top := Geo.project(RAMP.x, RAMP.y)
	var sand := Geo.project(LANDING.x, LANDING.y)
	var curve := Curve3D.new()
	curve.bake_interval = 4.0
	var turns := rng.randf_range(4.0, 6.5)
	var radius := rng.randf_range(130.0, 230.0)
	var start: float = _city.height_at(top.x, top.y) + 4.0
	var end: float = _city.height_at(sand.x, sand.y) + 1.6
	var phase := rng.randf() * TAU
	const STEPS := 220
	for i in STEPS + 1:
		var t := float(i) / STEPS
		var away := smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(0.86, 1.0, t))
		var p := top.lerp(sand, clampf(t * 1.25 - 0.1, t * 0.6, 1.0) if t < 0.88 else lerpf(1.0, 1.0, t))
		p += Vector2.from_angle(phase + turns * TAU * t) * radius * away
		var h := lerpf(start, end, pow(t, 1.15)) + 45.0 * sin(PI * minf(t * 3.0, 1.0))
		h = maxf(h, float(_city.height_at(p.x, p.y)) + 34.0 * away)
		curve.add_point(Vector3(p.x, h, p.y))
	_paths.append(curve)
	var wing := MeshInstance3D.new()
	wing.name = "Glider_%d" % index
	var source: Mesh = (kit.get_node("HangGlider" if index % 3 else "Paraglider") as MeshInstance3D).mesh
	wing.mesh = source.duplicate()
	for i in wing.mesh.get_surface_count():
		var material := wing.mesh.surface_get_material(i).duplicate() as StandardMaterial3D
		if "cloth" in material.resource_name:
			material.albedo_color = CLOTH[index % CLOTH.size()]
		wing.mesh.surface_set_material(i, material)
	wing.scale = Vector3.ONE * 1.15
	add_child(wing)
	_gliders.append(wing)


func seek(seconds: float) -> void:
	var ground: ShaderMaterial = _city.get("ground")
	if ground:
		for stone in _walks:
			stone.set_shader_parameter("distance_haze", ground.get_shader_parameter("distance_haze"))
	for i in _gliders.size():
		var t := fposmod(seconds / FLIGHT + float(i) / GLIDERS, 1.0)
		var curve := _paths[i]
		var length := curve.get_baked_length()
		var here := curve.sample_baked(t * length)
		var ahead := curve.sample_baked(minf(t * length + 9.0, length))
		var behind := curve.sample_baked(maxf(t * length - 9.0, 0.0))
		var heading := ahead - behind
		if heading.length_squared() < 1.0:
			continue
		var before := here - behind
		var after := ahead - here
		var bank := clampf(-Vector2(before.x, before.z).angle_to(Vector2(after.x, after.z)) * 6.0, -0.7, 0.7)
		_gliders[i].transform = Transform3D(Basis.looking_at(heading) * Basis(Vector3.BACK, bank) * Basis.from_scale(Vector3.ONE * 1.15), here)


func set_night(on: bool) -> void:
	for group in _folk:
		group.visible = not on
	for wing in _gliders:
		wing.visible = not on
	for stone in _walks:
		stone.set_shader_parameter("night", float(on))
	for material in _lamps:
		material.emission_enabled = on
