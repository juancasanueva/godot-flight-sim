extends Node3D
## Looks of every aircraft type for the jets of others: the parts of one dressed rig,
## without its engines, sounds and moving surfaces, shared by all jets of that type.
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const Models := preload("res://flight/campaign/sortie/models.gd")
const CREW := 600.0 # Metres from which nobody sees who sits inside,
const COCKPIT := 260.0 # or the cockpit.
const SMALL := 1024 # Pixels across the paint of other jets: a whole air force has to fit in memory.

var own: Look # The type the player flies, in full: its paint is in memory anyway.
var own_type := ""
var _looks := {} # Kept between the sorties: to read an aircraft takes longer than one frame.
var _wanted: Array[String] = []


class Look:
	var hull: Mesh # Never drawn: what shells hit and seekers aim at.
	var solid: TriangleMesh
	var paints: Array[ShaderMaterial] = [] # They follow the light of the day.
	var glass: ShaderMaterial
	var parts: Array[Array] = [] # Mesh, material, place, seen from, one of the wheels.


## Reads the files of these types one after the other, while there is time.
func order(types: Array) -> void:
	_wanted.assign(types.filter(func(type: String) -> bool:
		return not _looks.has(type) and Aircraft.PATHS.has(type) and ResourceLoader.exists(Aircraft.PATHS[type])))


## One step of that; most of the work is done by other threads. False when nothing is left.
func prepare(game: Node) -> bool:
	if _wanted.is_empty():
		return false
	var path: String = Aircraft.PATHS[_wanted[0]]
	match ResourceLoader.load_threaded_get_status(path):
		ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			ResourceLoader.load_threaded_request(path)
		ResourceLoader.THREAD_LOAD_LOADED:
			var scene := ResourceLoader.load_threaded_get(path)
			look(game, _wanted.pop_front())
			scene = null
		ResourceLoader.THREAD_LOAD_FAILED:
			_wanted.pop_front()
	return true


## The player's own type with all its detail, for the wingmen beside the player.
func look_own(game: Node) -> Look:
	var type: String = game.effects.trim.airframe
	if own_type != type or own == null:
		own_type = type
		own = _dress(game, type, true)
	return own


func look(game: Node, type: String) -> Look:
	if not _looks.has(type):
		_looks[type] = _dress(game, type, false)
	return _looks[type]


func _dress(game: Node, type: String, full: bool) -> Look:
	var out := Look.new()
	var rig := Aircraft.create(type)
	add_child(rig)
	rig.visible = false
	var exterior := Node3D.new()
	exterior.name = "Exterior"
	rig.add_child(exterior)
	var trim := Trim.new()
	trim.name = "Trim"
	exterior.add_child(trim)
	trim.environment(game.weather, game.bay)
	if full:
		for paint in trim.paints:
			paint.set_shader_parameter("scheme", game.effects.livery)
	trim.extension = 0
	trim.update(0, false, 0, false)
	var bounds := AABB()
	var made := {} # What is replaced by something lighter -> that.
	var home := rig.global_transform.affine_inverse()
	var legs: Array[MeshInstance3D] = []
	for part: MeshInstance3D in rig.find_children("*", "MeshInstance3D", true, false):
		var wheel := _named(part, rig, ["Gear", "Wheel", "Door", "Strut"])
		if wheel and trim.own_legs and part.mesh: # Its shut doors are the skin of the jet.
			legs.append(part)
			wheel = false
		if part.mesh == null or not wheel and not _shown(part, rig) or part.mesh is QuadMesh:
			continue
		var place := home * part.global_transform
		var range_end := 0.0
		if _named(part, rig, ["Pilot", "Helmet"]):
			range_end = CREW
		elif part.name.contains("Deck") or part.name.contains("Seat"):
			range_end = COCKPIT
		out.parts.append([part.mesh if full else _light(part.mesh, made), _paints(part) if full else _paints(part).map(_thin.bind(made)), place, range_end, wheel])
		if part.name == type + "Body" or part.name.ends_with("Wing") or part.name.contains("Panel"):
			bounds = bounds.merge(place * part.get_aabb()) if bounds.has_surface() else place * part.get_aabb()
	if legs:
		trim.extension = 1
		trim.update(0, true, 0, false)
		for part in legs:
			if _shown(part, rig):
				out.parts.append([part.mesh if full else _light(part.mesh, made), _paints(part) if full else _paints(part).map(_thin.bind(made)),
					home * part.global_transform, 0.0, true])
	for paint in trim.paints:
		if full or made.has(paint):
			out.paints.append(paint if full else made[paint])
	out.glass = trim.glass if full else made.get(trim.glass)
	rig.free()
	if not bounds.has_volume():
		bounds = AABB(Vector3(-5, -1.4, -7.5), Vector3(10, 4, 15))
	out.hull = Models.airframe(bounds)
	out.solid = out.hull.generate_triangle_mesh()
	return out


## The light and the clouds that the paint reflects, as on the player's own jet.
func refresh(sky: Node3D) -> void:
	for look: Look in _looks.values() + ([own] if own else []):
		for paint in look.paints:
			paint.set_shader_parameter("sun", sky.direction)
			paint.set_shader_parameter("cloud_time", sky.drift)
			paint.set_shader_parameter("front_cycle", sky.front_cycle)
		if look.glass == null:
			continue
		look.glass.set_shader_parameter("sun", sky.direction)
		look.glass.set_shader_parameter("drift", sky.drift)
		look.glass.set_shader_parameter("front_cycle", sky.front_cycle)
		look.glass.set_shader_parameter("storm", sky.storm)
		look.glass.set_shader_parameter("night", sky.night_amount)


# -- Lighter copies -------------------------------------------------------------------

# The same shape without the materials of the file, which would keep its images in memory.
static func _light(mesh: Mesh, made: Dictionary) -> Mesh:
	if not made.has(mesh):
		var copy: Mesh = mesh.duplicate()
		if copy is ArrayMesh:
			for i in copy.get_surface_count():
				copy.surface_set_material(i, null)
		made[mesh] = copy
	return made[mesh]


static func _thin(material: Material, made: Dictionary) -> Material:
	if material == null or made.has(material):
		return made.get(material)
	var copy: Material = material.duplicate()
	made[material] = copy
	if copy is ShaderMaterial:
		for uniform in copy.shader.get_shader_uniform_list():
			var value = copy.get_shader_parameter(uniform.name)
			if value is CompressedTexture2D:
				copy.set_shader_parameter(uniform.name, _shrink(value, made))
	elif copy is BaseMaterial3D:
		for slot in BaseMaterial3D.TEXTURE_MAX:
			var texture: Texture2D = copy.get_texture(slot)
			if texture is CompressedTexture2D:
				copy.set_texture(slot, _shrink(texture, made))
	return copy


# One of the smaller images that the file already holds for the distance.
static func _shrink(texture: Texture2D, made: Dictionary) -> Texture2D:
	if made.has(texture):
		return made[texture]
	made[texture] = texture
	var image := texture.get_image()
	var level := 0
	while image and maxi(image.get_width(), image.get_height()) >> level > SMALL:
		level += 1
	if level and image.has_mipmaps():
		var small := Image.create_from_data(maxi(1, image.get_width() >> level), maxi(1, image.get_height() >> level), true,
			image.get_format(), image.get_data().slice(image.get_mipmap_offset(level)))
		made[texture] = ImageTexture.create_from_image(small)
	elif level:
		image.resize(maxi(1, image.get_width() >> level), maxi(1, image.get_height() >> level), Image.INTERPOLATE_BILINEAR)
		image.generate_mipmaps()
		made[texture] = ImageTexture.create_from_image(image)
	return made[texture]


static func _paints(part: MeshInstance3D) -> Array[Material]:
	var out: Array[Material] = []
	for i in part.mesh.get_surface_count():
		out.append(part.get_active_material(i))
	return out


static func _named(part: Node, rig: Node, words: Array) -> bool:
	while part != rig:
		if words.any(func(word: String) -> bool: return String(part.name).contains(word)):
			return true
		part = part.get_parent()
	return false


static func _shown(part: Node3D, rig: Node3D) -> bool:
	while part != rig:
		if not part.visible:
			return false
		part = part.get_parent()
	return true


## Hangs the look of a type below a jet. Gives the wheels, to hide and show together.
static func hang(look: Look, jet: Node3D, wheels: bool) -> Node3D:
	var legs := Node3D.new()
	legs.name = "Wheels"
	jet.add_child(legs)
	legs.visible = wheels
	for row in look.parts:
		var part := MeshInstance3D.new()
		part.mesh = row[0]
		for i in row[1].size():
			part.set_surface_override_material(i, row[1][i])
		part.transform = row[2]
		part.visibility_range_end = row[3]
		(legs if row[4] else jet).add_child(part)
	return legs
