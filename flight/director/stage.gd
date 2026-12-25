extends Node3D
## Hangar 07 itself: the building and what stands along its walls, in light that models/hangar
## worked out beforehand. Lamps, daylight, sun and open doors are kept apart, and mixed here.

const HOME := "res://models/hangar/hall/"
const Pack := preload("res://models/hangar/hall/hall.glb")
const Surface := preload("res://flight/director/hall/surface.gdshader")
const Views := preload("res://models/hangar/hall/views.exr")
const Grain := preload("res://models/hangar/hall/grain.webp")
const BUILDING := 1 << 1 # Layer of the building; the sun shines on it, the lamps' key light does not.
const GROUND := 1 << 2 # Its floor, which takes shadows from both.
const MOVING := 1 << 3 # Crew and vehicles.
const STANDING := 1 << 4 # Those that stay where they are: they shade the floor as the aircraft does.
const LOW_SUN := Vector3(.85, -.36, .39) # As in hall_light.py.
const REACH := Vector4(2, .6, .6, .5) # What a full channel of the baked light stands for.
enum { CONCRETE, RIBBED, SHUTTER, PAINTED, TREAD }
const MEANS := [.229, .038, .196, .056, .031] # Brightness of those layers.
## Colour, layer, metres per tile, relief, how much of the scan shows, roughness, metal, grime.
const FINISHES := {
	"Masonry": ["66757f", CONCRETE, 2.6, 1.0, 1.0, .75, 0.0, .8],
	"Plinth": ["9a9894", CONCRETE, 1.3, 1.0, 1.0, .85, 0.0, 1.0],
	"Cladding": ["cfd1cd", RIBBED, 2.4, .9, .55, .58, .0, .45],
	"Roof sheet": ["d3d4d1", RIBBED, 2.4, .8, .45, .60, .0, .3],
	"Door sheet": ["aab6bc", RIBBED, 2.0, .9, .6, .52, .0, .4],
	"Shutter": ["b4b8b8", SHUTTER, 1.6, 1.0, .9, .55, .1, .6],
	"Door frame": ["8a979f", PAINTED, 1.4, .6, .5, .50, .0, .5],
	"Structure": ["b2b5b2", PAINTED, 1.5, .6, .45, .52, .0, .5],
	"Window frame": ["4d5357", PAINTED, .9, .5, .5, .50, .0, .3],
	"Coping": ["8f9193", PAINTED, 1.2, .5, .5, .55, .0, .6],
	"Hazard": ["d9a213", PAINTED, 1.1, .6, .6, .55, .0, .7],
	"Rail yellow": ["d49a1c", PAINTED, .8, .5, .5, .45, .0, .5],
	"Bench green": ["4f6b5c", PAINTED, .9, .6, .6, .48, .0, .5],
	"Door grey": ["78868f", PAINTED, 1.2, .5, .5, .50, .0, .5],
	"Grating": ["8c9093", TREAD, 1.0, 1.0, .9, .50, .35, .5],
	"Bare steel": ["9da0a3", PAINTED, .7, .6, .5, .36, .9, .4],
	"Galvanized": ["a9adaf", PAINTED, .8, .5, .5, .42, .8, .3],
	"Duct": ["b9bcbe", PAINTED, 1.6, .5, .4, .38, .85, .3],
	"Sprinkler": ["a62c22", PAINTED, .8, .5, .4, .45, .0, .4],
	"Air line": ["3b68a8", PAINTED, .8, .5, .4, .45, .0, .4],
	"Brass": ["b08a45", PAINTED, .4, .4, .3, .35, .9, .2],
	"Cable": ["232425", PAINTED, .4, .3, .2, .60, .0, .2],
	"Rubber": ["222324", PAINTED, .5, .6, .3, .85, .0, .3],
	"Bench top": ["a98a62", PAINTED, .7, .5, .7, .60, .0, .8],
	"Pallet": ["b39870", CONCRETE, .5, 1.0, .9, .90, .0, .8],
	"Board": ["96938c", PAINTED, .9, .4, .4, .70, .0, .5],
	"Paper": ["e4e2dc", CONCRETE, 1.7, .1, .1, .90, .0, .1],
	"Sign white": ["f0f0ec", CONCRETE, 1.9, .2, .2, .55, .0, .2],
	"Sign blue": ["2f4761", CONCRETE, 1.9, .2, .5, .55, .0, .5],
	"Sign red": ["b32a22", CONCRETE, 1.9, .2, .3, .55, .0, .3],
	"Sign yellow": ["dcae22", CONCRETE, 1.9, .2, .3, .55, .0, .3],
	"Sign green": ["1f7a4a", CONCRETE, 1.9, .2, .3, .55, .0, .3],
	"Cabinet red": ["9c2219", PAINTED, .9, .5, .5, .34, .0, .4],
	"Cabinet blue": ["2b4c75", PAINTED, .9, .5, .5, .36, .0, .4],
	"Locker": ["7f8b92", PAINTED, 1.0, .5, .5, .45, .0, .5],
	"Rack blue": ["274a7a", PAINTED, .8, .6, .6, .45, .0, .6],
	"Rack orange": ["c95a1e", PAINTED, .8, .6, .6, .45, .0, .6],
	"Exit sign": ["1f8a4c", CONCRETE, 1.9, .1, .1, .40, .0, .0],
}
const LIGHTING := ["Studio", "Sunset", "Blue hour"]
## For each of those: colour and strength of lamps, daylight, sun and open doors, then of the key
## light and its direction, of the sky and the land outside, and the exposure.
const MOODS := [
	{"lamps": ["fff1de", 1.0], "day": ["dce9ff", 1.3], "sun": ["ffd9a8", 0.0], "door": ["dfeaff", 2.2],
		"key": ["fff1de", 1.9, Vector3(-66, 145, 0)], "sky": "ffffff", "land": "ffffff", "level": 2.6, "exposure": 1.3},
	{"lamps": ["ffe2bd", .20], "day": ["ffd4b0", .85], "sun": ["ffb070", 1.5], "door": ["ffcfa0", 1.8],
		"key": ["ffb070", 5.6, Vector3.ZERO], "sky": "ffcfa0", "land": "e0a070", "level": 1.9, "exposure": 1.4},
	{"lamps": ["ffe3c0", .62], "day": ["a3b4d6", .20], "sun": ["a3b4d6", 0.0], "door": ["a3b4d6", .36],
		"key": ["ffe3c0", 1.15, Vector3(-66, 145, 0)], "sky": "8f9fc4", "land": "39435a", "level": .5, "exposure": 1.4, "pale": .75},
]
const KEY_SHARE := .42 # Of the lamps' light on the floor, what the key light's shadows take away.

var doors: Array[Node3D] = []
var galleries := {} # What stands or hangs on each side, port -1 and starboard 1.
var gallery_fade := {-1: 0.0, 1: 0.0}
var env := Environment.new()
var key := DirectionalLight3D.new()
var service := preload("res://flight/director/service.gd").new()
var contact := preload("res://flight/director/contact.gd").new()
var lighting := 0
var opened := 0.0
var lit := 1.0
var floor_mat := ShaderMaterial.new()
var _sky := ShaderMaterial.new()
var _mixed: Array[ShaderMaterial] = [] # Whatever takes the baked light.
var _lamps := ShaderMaterial.new()
var _roof_lights := ShaderMaterial.new()
var _airfield := ShaderMaterial.new()
var _apron := ShaderMaterial.new()
var _beams := MeshInstance3D.new()
var _dust := ShaderMaterial.new()
var _made := {}


func _ready() -> void:
	var hall: Node3D = Pack.instantiate()
	add_child(hall)
	_light_up()
	for part: MeshInstance3D in hall.find_children("*", "MeshInstance3D", true, false):
		part.layers = GROUND if part.name == "Floor" else BUILDING
		part.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in part.mesh.get_surface_count():
			part.set_surface_override_material(i, _finish(part, part.mesh.surface_get_material(i).resource_name))
	for side in [-1, 1]:
		var end: String = {-1: "Port", 1: "Starboard"}[side]
		doors.append(hall.get_node("Door" + end))
		var gallery := Node3D.new()
		gallery.name = "Side" + end
		add_child(gallery)
		galleries[side] = gallery
		for part in ["Gallery", "Work", "Equipment"]:
			hall.get_node(part + end).reparent(gallery)
	# The floor casts nothing, and small fittings are too far from the sun's patches to matter.
	for part in ["Floor", "Apron", "Lamps", "Lenses", "Signs", "Glass"]:
		hall.get_node(part).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hall.get_node("Shell").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	var dome := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 76
	ball.height = 152
	ball.radial_segments = 32
	ball.rings = 16
	dome.mesh = ball
	dome.name = "Airfield"
	dome.layers = BUILDING
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dome.material_override = _airfield
	add_child(dome)
	var air := BoxMesh.new()
	air.size = Vector3(40, 9.9, 47)
	_beams.mesh = air
	_beams.name = "Beams"
	_beams.position = Vector3(0, 2.95, .3)
	_beams.layers = BUILDING
	_beams.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dust.shader = preload("res://flight/director/hall/beams.gdshader")
	_dust.set_shader_parameter("sun", LOW_SUN.normalized())
	_beams.material_override = _dust
	add_child(_beams)
	add_child(service)
	keep_moving(service)
	for piece in service.standing():
		piece.layers |= STANDING
	service.staff.fitter.reparent(galleries[1]) # Fades with the bench of that wall.
	add_child(contact)
	reveal(1.7)


func _light_up() -> void:
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	_sky.shader = preload("res://flight/director/hall/sky.gdshader")
	_mixed.append(_sky)
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.sky.sky_material = _sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_agx_contrast = 1.42
	env.ssao_enabled = true
	# Only for the last hand's breadth where things touch; contact.gd and the baked light do the rest.
	env.ssao_radius = .4
	env.ssao_intensity = 5.0
	env.ssao_light_affect = .5
	# No reflections worked out from the screen: the panoramas give the floor the hall, for a quarter less time.
	env.glow_enabled = true
	env.glow_intensity = .5
	add_child(key)
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 55
	key.shadow_bias = .012
	key.shadow_normal_bias = .45
	key.directional_shadow_pancake_size = 70 # The wall that holds back the sun may stand far from what it shades.
	_lamps.shader = preload("res://flight/director/hall/lit_pane.gdshader")
	_lamps.set_shader_parameter("lamps", true)
	_roof_lights.shader = _lamps.shader
	var ground: Texture2D = load(HOME + "floor_colour.webp")
	for outside in [_airfield, _apron]:
		outside.shader = preload("res://flight/director/hall/outside.gdshader")
		outside.set_shader_parameter("airfield", load(HOME + "outside.webp"))
		outside.set_shader_parameter("ground", ground)
	_apron.set_shader_parameter("apron", true)
	floor_mat.shader = preload("res://flight/director/hall/floor.gdshader")
	floor_mat.set_shader_parameter("colours", ground)
	floor_mat.set_shader_parameter("reliefs", load(HOME + "floor_relief.jpg"))
	floor_mat.set_shader_parameter("sheet", load(HOME + "light_floor.webp"))
	_mixed.append(floor_mat)


func _finish(part: Node, kind: String) -> Material:
	match kind:
		"Floor": return floor_mat
		"Apron": return _apron
		"Lens": return _lamps
		"Roof light": return _roof_lights
	if _made.has([kind, part.name == "Shell"]):
		return _made[[kind, part.name == "Shell"]]
	var made := ShaderMaterial.new()
	_made[[kind, part.name == "Shell"]] = made
	_mixed.append(made)
	if kind == "Glass":
		made.shader = preload("res://flight/director/hall/pane.gdshader")
		return made
	var sheets := "scans" if kind == "Scan" else "surfaces"
	made.shader = preload("res://flight/director/hall/scan.gdshader") if kind == "Scan" else Surface
	made.set_shader_parameter("colours", load(HOME + sheets + "_colour.webp"))
	made.set_shader_parameter("reliefs", load(HOME + sheets + "_relief.jpg"))
	if kind == "Scan":
		return made
	var look: Array = FINISHES[kind]
	var names := ["tint", "layer", "tile", "depth", "picture", "rough", "metal", "grime"]
	for i in names.size():
		made.set_shader_parameter(names[i], Color(look[i]) if i == 0 else float(look[i]))
	made.set_shader_parameter("mean", MEANS[look[1]])
	made.set_shader_parameter("turned", kind == "Roof sheet")
	made.set_shader_parameter("stripes", .34 if kind == "Hazard" else 0.0)
	if part.name == "Shell":
		made.set_shader_parameter("sheeted", true)
		made.set_shader_parameter("sheet", load(HOME + "light_shell.webp"))
	return made


## The aircraft's shade is worked out once, so what comes and goes must not leave one.
func keep_moving(group: Node) -> void:
	for piece: VisualInstance3D in group.find_children("*", "VisualInstance3D", true, false):
		if piece is not Light3D:
			piece.layers = MOVING


## Lets the aircraft on show, which must stand ready, shade the floor and its own belly.
func shade(world: World3D) -> void:
	if not contact.sheet:
		var lamps := PackedVector3Array()
		for x in [-13.6, -6.8, 0.0, 6.8, 13.6]:
			for i in 8:
				lamps.append(Vector3(x, 9.5, -18.8 + 5.6 * i))
		contact.prepare(world, 1 | STANDING, lamps, Views)
		contact.changed.connect(_shaded)
	contact.refresh()


## The sheet is empty until it was drawn once. The sky lights the aircraft from a picture of its own,
## which is only made again when told, so tell it for each new sheet.
func _shaded() -> void:
	for made: ShaderMaterial in [floor_mat, _sky]:
		made.set_shader_parameter("covered", contact.sheet)
		made.set_shader_parameter("cover", contact.SPAN)


func advance(dt: float) -> void:
	service.advance(dt)
	contact.advance()
	var spot: Vector3 = service.tug.global_position
	floor_mat.set_shader_parameter("crawler", Vector4(spot.x, spot.z, .78, 1.72))


func clear_orbit(camera_x: float) -> void:
	# Seen from outside a wall's gallery, that side would stand before the aircraft.
	for side in galleries:
		var fade := smoothstep(12.0, 14.0, side * camera_x)
		if fade == gallery_fade[side]:
			continue
		gallery_fade[side] = fade
		var gallery: Node3D = galleries[side]
		gallery.visible = fade < 1.0
		if gallery.visible:
			for piece: MeshInstance3D in gallery.find_children("*", "MeshInstance3D", true, false):
				piece.transparency = fade


func reveal(t: float) -> void:
	opened = smoothstep(1.7, 5.1, t)
	doors[0].position.x = -9.7 * opened
	doors[1].position.x = 9.7 * opened
	lit = smoothstep(.1, 1.6, t)
	_mix()


func cycle_lighting() -> void:
	lighting = (lighting + 1) % LIGHTING.size()
	reveal(1.7)


## Sets every light of the hall for the mood, the lamps that burn already and the doors.
func _mix() -> void:
	var mood: Dictionary = MOODS[lighting]
	var sun_in: bool = mood.sun[1] > 0
	var strengths := [mood.lamps[1] * lit, mood.day[1], mood.sun[1], mood.door[1] * opened]
	var glow := Projection()
	var shine := Projection()
	for i in 4:
		var tint := Color(mood[["lamps", "day", "sun", "door"][i]][0]).srgb_to_linear()
		var part := Vector4(tint.r, tint.g, tint.b, 0) * float(strengths[i])
		shine[i] = part
		glow[i] = part * REACH[i]
	for made in _mixed:
		made.set_shader_parameter("glow", glow)
		made.set_shader_parameter("shine", shine)
		made.set_shader_parameter("views", Views)
		made.set_shader_parameter("spots", Grain)
		made.set_shader_parameter("share", 0.0 if sun_in else KEY_SHARE)
	floor_mat.set_shader_parameter("keyed", 0.0 if sun_in else 1.0)
	key.light_color = Color(mood.key[0])
	key.light_energy = mood.key[1] * (1.0 if sun_in else .03 + .97 * lit)
	key.light_angular_distance = .8 if sun_in else 5.0
	if sun_in:
		key.basis = Basis.looking_at(LOW_SUN)
	else:
		key.rotation_degrees = mood.key[2]
	# The low sun comes in through the windows; the lamps hang below the roof.
	key.light_cull_mask = 0xFFFFF if sun_in else 0xFFFFF & ~BUILDING
	key.shadow_caster_mask = 0xFFFFF if sun_in else 0xFFFFF & ~BUILDING
	_beams.visible = sun_in
	_dust.set_shader_parameter("colour", Color(mood.sun[0]))
	_dust.set_shader_parameter("strength", .0075 * mood.sun[1])
	var level: float = mood.level
	for outside in [_airfield, _apron]:
		outside.set_shader_parameter("sky", Color(mood.sky))
		outside.set_shader_parameter("land", Color(mood.land))
		outside.set_shader_parameter("level", level)
		outside.set_shader_parameter("pale", mood.get("pale", 0.0))
	_lamps.set_shader_parameter("colour", Color(mood.lamps[0]))
	_lamps.set_shader_parameter("strength", 1.0 + 26.0 * sqrt(mood.lamps[1]))
	_lamps.set_shader_parameter("started", lit)
	_roof_lights.set_shader_parameter("colour", Color(mood.day[0]))
	_roof_lights.set_shader_parameter("strength", 1.6 * mood.day[1])
	env.tonemap_exposure = mood.exposure
