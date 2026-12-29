extends Node
## Lights a cockpit whose models carry baked light: dresses its parts in crafted.gdshader,
## measures the sky from five sides, and draws the shadows the sun throws inside.
const Crafted := preload("res://flight/cockpit/crafted.gdshader")
const Dial := preload("res://flight/cockpit/crafted_dial.gdshader")
const Print := preload("res://flight/cockpit/crafted_print.gdshader")
const Glass := preload("res://flight/cockpit/crafted_glass.gdshader")
const FOLDER := "res://models/interior/light/"
const Progress := preload("res://flight/progress.gd")
const SIDES := [Vector3.UP, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK] # As in the sheets.
const MIDDLE := Vector3(0, -.28, -.30) # Of what the shadows cover,
const SPAN := 1.9 # and how wide it is, metres.
const SHEET := 1536
const LOOK_AGAIN := .2 # Seconds between two looks at the sky.
const STILL := .0006 # The sun has moved when it turned more than this, radians.
enum { ENAMEL, WRINKLE, MOULDED, HIDE, CLOTH, METAL, FLEECE, WAFFLE }
const OWN := {FLEECE: "fleece", WAFFLE: "waffle"} # Reliefs on a sheet of their own.
## Layer, tile in metres, depth, smudges, scratches, worn edges; then roughness and metal when they
## differ from the model.
const FINISHES := {
	"paint": [ENAMEL, .11, .8, 1.0, 1.0, .55],
	"casting": [ENAMEL, .11, 1.0, 1.0, 1.0, .9],
	"black": [WRINKLE, .075, .8, .7, .6, .8],
	"moulded": [MOULDED, .06, .7, .6, .3, .25],
	"hide": [HIDE, .12, 1.0, .8, .1, 0.0],
	"cloth": [CLOTH, .05, 1.0, .3, 0.0, 0.0],
	"fleece": [FLEECE, .12, 1.8, 0.0, 0.0, 0.0, 1.0, 0.0],
	"waffle": [WAFFLE, .057, 1.0, .5, 0.0, 0.0, 1.0, 0.0],
	"metal": [METAL, .10, .7, .9, .8, 0.0],
	"plain": [ENAMEL, .11, .3, .3, .3, 0.0],
}

var _held: Array[Resource] = [] # Until the cockpit is dressed.
var _made := {} # Materials that parts share, by what they were made from.
var _jet: String
var _probe := SubViewport.new()
var _meter := ShaderMaterial.new() # Shows the light of each side of the sky.
var _air := Environment.new()
var _shade := SubViewport.new()
var _sun := Camera3D.new()
var _drawn := Vector3.ZERO # Where the sun stood when the shadows were drawn.
var _wait := 0.0
var _relief: TextureLayered = preload("res://models/interior/light/relief.webp")
var _wear: Texture2D = preload("res://models/interior/light/wear.webp")


func _init(jet: String) -> void:
	name = "Craft"
	_jet = jet
	_held = Progress.fetch(_sheets(), .8)
	_build_probe()
	_build_shade()


# The light of this cockpit: many large pictures, slow to read one after the other.
func _sheets() -> Array:
	var names := Array(ResourceLoader.list_directory(FOLDER)).filter(func(file: String) -> bool:
		return file.begins_with(_jet + "_") and file.ends_with(".webp"))
	return names.map(func(file: String) -> String: return FOLDER + file) + ["res://models/interior/%s_shade.glb" % _jet]


# The materials have what they need by now.
func _ready() -> void:
	_held = []


func _build_probe() -> void:
	_probe.name = "Daylight"
	_probe.size = Vector2i(20, 4)
	_probe.own_world_3d = true
	_probe.use_hdr_2d = true
	_probe.positional_shadow_atlas_size = 0
	_probe.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_air.background_mode = Environment.BG_COLOR
	_air.background_color = Color.BLACK
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	var lens := Camera3D.new()
	lens.projection = Camera3D.PROJECTION_ORTHOGONAL
	lens.size = 1
	lens.environment = _air
	_probe.add_child(lens)
	var card := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(5, 1)
	card.mesh = quad
	card.position.z = -1
	_meter.shader = preload("res://flight/cockpit/daylight.gdshader")
	card.material_override = _meter
	_probe.add_child(card)
	add_child(_probe)


func _build_shade() -> void:
	_shade.name = "Shade"
	_shade.size = Vector2i(SHEET, SHEET)
	_shade.own_world_3d = true
	_shade.use_hdr_2d = true
	_shade.transparent_bg = true
	_shade.positional_shadow_atlas_size = 0
	_shade.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_sun.projection = Camera3D.PROJECTION_ORTHOGONAL
	_sun.size = SPAN
	_sun.near = .1
	_sun.far = 4
	_shade.add_child(_sun)
	var model: Node3D = load("res://models/interior/%s_shade.glb" % _jet).instantiate()
	var dark := ShaderMaterial.new()
	dark.shader = preload("res://flight/cockpit/shade.gdshader")
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		part.material_override = dark
	_shade.add_child(model)
	add_child(_shade)


## Material for one surface. `sheet` is the part of the model that carries its light, and
## `turns` tells the parts that move.
func dress(source: BaseMaterial3D, sheet: String, finish: String, turns: bool) -> ShaderMaterial:
	var key := [source, finish, turns]
	if _made.has(key):
		return _made[key]
	var look: Array = FINISHES[finish]
	var made := _lit(Crafted, sheet)
	_made[key] = made
	var tint := source.albedo_color
	if source.albedo_texture:
		tint = (tint.srgb_to_linear() * .44).linear_to_srgb() # What the grey texture took away.
		tint.a = 1
	made.set_shader_parameter("tint", tint)
	made.set_shader_parameter("roughness", look[6] if look.size() > 6 else source.roughness)
	made.set_shader_parameter("metallic", look[7] if look.size() > 7 else source.metallic)
	made.set_shader_parameter("edge_map", _map(sheet, "edges"))
	made.set_shader_parameter("rounded", 0.0 if turns else 1.0)
	var alone: bool = look[0] in OWN
	made.set_shader_parameter("relief", load(FOLDER + OWN[look[0]] + ".webp") if alone else _relief)
	made.set_shader_parameter("grain", 0 if alone else look[0])
	made.set_shader_parameter("grain_size", look[1])
	made.set_shader_parameter("grain_depth", look[2])
	made.set_shader_parameter("smudges", look[3])
	made.set_shader_parameter("scratches", look[4])
	made.set_shader_parameter("chips", look[5])
	return made


## Words that models/interior/lettering.py printed for a part of the model.
func letter(source: BaseMaterial3D, sheet: String) -> ShaderMaterial:
	if _made.has(source):
		return _made[source]
	var made := _lit(Print, sheet)
	_made[source] = made
	made.set_shader_parameter("tint", source.albedo_color)
	made.set_shader_parameter("words", _map(sheet, "print"))
	return made


## The same words where a lamp stands behind them.
func light_letters(lamp: BaseMaterial3D, sheet: String) -> void:
	lamp.albedo_texture = _map(sheet, "print")
	lamp.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA


## Clear glass over the gauges of the model.
func glaze() -> ShaderMaterial:
	if not _made.has(Glass):
		_made[Glass] = ShaderMaterial.new()
		_made[Glass].shader = Glass
		_live(_made[Glass])
	return _made[Glass]


## Turn the material of a window with a live picture into one that its light shows.
## `window` is the part of the model that the picture took the place of.
func light_window(glass: ShaderMaterial, sheet: String, window: Mesh, printed: bool, bulbs: bool) -> void:
	glass.shader = Dial
	_live(glass)
	_wear_sheets(glass, sheet)
	glass.set_shader_parameter("printed", 1.0 if printed else 0.0)
	glass.set_shader_parameter("bulbs", 1.0 if bulbs else 0.0)
	var place := light_of(window)
	glass.set_shader_parameter("sheet_middle", place[0])
	glass.set_shader_parameter("sheet_right", place[1])
	glass.set_shader_parameter("sheet_up", place[2])


## Where a flat window of the model lies on the baked sheet: its middle, and the way to its
## right and to its upper edge.
static func light_of(mesh: Mesh) -> Array[Vector2]:
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var places: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var middle := Vector2.ZERO
	var right := Vector2.ZERO
	var up := Vector2.ZERO
	for i in points.size():
		middle += places[i]
		right += places[i] * signf(points[i].x)
		up += places[i] * signf(-points[i].z)
	return [middle / points.size(), right / points.size(), up / points.size()]


## Give a part that turns all the way round the light of the side that faces the pilot in the
## model. Its own would go round with it.
static func even_light(part: MeshInstance3D) -> void:
	var toward := (part.transform.basis.inverse() * -part.position).normalized()
	var whole := ArrayMesh.new()
	var sheets: Array[Array] = []
	var best := -INF
	var place := Vector2.ZERO
	for i in part.mesh.get_surface_count():
		sheets.append(part.mesh.surface_get_arrays(i))
		for j in sheets[i][Mesh.ARRAY_VERTEX].size():
			var near := toward.dot(sheets[i][Mesh.ARRAY_VERTEX][j])
			if near > best and toward.dot(sheets[i][Mesh.ARRAY_NORMAL][j]) > .8:
				best = near
				place = sheets[i][Mesh.ARRAY_TEX_UV2][j]
	var paints: Array[Material] = []
	for i in sheets.size():
		sheets[i][Mesh.ARRAY_TEX_UV2].fill(place)
		whole.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sheets[i])
		whole.surface_set_material(i, part.mesh.surface_get_material(i))
		paints.append(part.get_surface_override_material(i))
	part.mesh = whole
	for i in paints.size():
		part.set_surface_override_material(i, paints[i])


func _lit(shader: Shader, sheet: String) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = shader
	_live(made)
	_wear_sheets(made, sheet)
	return made


func _wear_sheets(made: ShaderMaterial, sheet: String) -> void:
	for map in [["sky_map", "sky"], ["sky_sides", "sky_sides"], ["bounce_map", "bounce"], ["bounce_sides", "bounce_sides"], ["lamps_map", "lamps"]]:
		made.set_shader_parameter(map[0], _map(sheet, map[1]))


func _map(sheet: String, title: String) -> Texture2D:
	return load(FOLDER + "%s_%s_%s.webp" % [_jet, sheet, title])


func _live(made: ShaderMaterial) -> void:
	made.set_shader_parameter("wear", _wear)
	made.set_shader_parameter("skylight", _probe.get_texture())
	made.set_shader_parameter("shade_map", _shade.get_texture())


## `pit` is the frame of the cockpit, `eye` the pilot in it, `lamps` the light of its lamps.
func fly(pit: Transform3D, eye: Vector3, weather: Node, lamps: Color, dt: float) -> void:
	var sun: Vector3 = (pit.basis.inverse() * weather.direction).normalized()
	var beam: Color = weather.sunlight.light_color.srgb_to_linear() * weather.sunlight.light_energy
	_share("pit_sun", sun)
	_share("pit_sun_light", Vector3(beam.r, beam.g, beam.b))
	_share("pit_lamps", Vector3(lamps.r, lamps.g, lamps.b))
	_share("pit_eye", eye)
	_share("pit_frame", pit.basis.inverse())
	_share("pit_shade", shadow_frame(sun))
	_wait -= dt
	if _wait <= 0:
		_wait = LOOK_AGAIN
		_air.sky = weather.env.sky
		_air.ambient_light_energy = weather.env.ambient_light_energy
		_meter.set_shader_parameter("frame", pit.basis)
		_probe.render_target_update_mode = SubViewport.UPDATE_ONCE
	if _drawn.angle_to(sun) > STILL or _drawn == Vector3.ZERO:
		_drawn = sun
		_sun.transform = Transform3D(_toward(sun), MIDDLE + sun * 2)
		_shade.render_target_update_mode = SubViewport.UPDATE_ONCE


static func _share(title: String, value: Variant) -> void:
	RenderingServer.global_shader_parameter_set(title, value)


## Axes of a camera that looks from the sun.
static func _toward(sun: Vector3) -> Basis:
	var right := (Vector3.BACK if absf(sun.y) > .9 else Vector3.UP).cross(sun).normalized()
	return Basis(right, sun.cross(right), sun)


## From a place in the cockpit to the sheet of the shadows, and its height toward the sun.
static func shadow_frame(sun: Vector3) -> Projection:
	var axes := _toward(sun)
	var rows := [axes.x / SPAN, -axes.y / SPAN, sun]
	var moved := [.5 - MIDDLE.dot(rows[0]), .5 - MIDDLE.dot(rows[1]), -MIDDLE.dot(sun)]
	return Projection(Vector4(rows[0].x, rows[1].x, rows[2].x, 0), Vector4(rows[0].y, rows[1].y, rows[2].y, 0),
		Vector4(rows[0].z, rows[1].z, rows[2].z, 0), Vector4(moved[0], moved[1], moved[2], 1))


func suspend() -> void:
	_probe.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_shade.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_drawn = Vector3.ZERO
	_wait = 0
