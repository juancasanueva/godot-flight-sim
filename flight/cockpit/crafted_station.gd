extends "res://flight/cockpit/station.gd"
## A station whose models carry baked light, as those of the MiG-29, the F-16 and the A-10.
## craft.gd dresses its parts and words; its windows and gyros take the light of the place
## where the model has them. Without a `model` name it is a plain station.
const Craft := preload("res://flight/cockpit/craft.gd")
const SHEETS := {"Panel": "front", "Consoles": "sides", "Seat": "seat", "Canopy": "canopy"}
const LETTERS := ["Stencil", "Scale", "Stencils"]

var craft: Craft
## What differs from one cockpit to the next.
var paints := {} # What each paint of the models is made of, as in craft.gd.
var floodlight := Color.WHITE # Colour of the lamps around the pilot,
var edge_light := Color.WHITE # and of those behind the letters.
## Windows with a picture that glows, and those whose bright colours are lamps. Daylight
## shows all others, as printed faces.
var tubes := []
var bulbs := []
var sheet_of := {} # The model that holds a window, when it is not the panel.
var combiner := Color.TRANSPARENT # Tint of the head-up display's glass, if not that of station.gd.
var _letters: Array[ShaderMaterial] = []
var _lettered := -1.0


func _init(aircraft: String, panel: Control, instruments: Faces, screens: Displays, model: String) -> void:
	super(aircraft, panel, instruments, screens)
	if model == "":
		return
	lamplight = false
	craft = Craft.new(model)
	add_child(craft)


func _dress(part: MeshInstance3D, station: String) -> void:
	super(part, station)
	if not craft:
		return
	var sheet: String = SHEETS[station]
	for i in part.mesh.get_surface_count():
		var source := part.mesh.surface_get_material(i) as StandardMaterial3D
		var title := source.resource_name.get_slice(".", 0)
		if title == "Gauge glass":
			part.set_surface_override_material(i, craft.glaze())
			continue
		if title == "Combiner" and combiner.a > 0:
			(part.get_surface_override_material(i) as StandardMaterial3D).albedo_color = combiner
			continue
		if title.begins_with("Print "):
			_print(part, i, title.trim_prefix("Print "), sheet)
			continue
		for finish: String in paints:
			if title in paints[finish]:
				var made := craft.dress(source, sheet, finish, part.name != station)
				part.set_surface_override_material(i, made)
				if title in LETTERS:
					_glow_with(made)
	coatings.clear()
	legends.clear()


# Words of the model: lamps shine through some, and light from behind shows the others at night.
func _print(part: MeshInstance3D, surface: int, title: String, sheet: String) -> void:
	if title.begins_with("Lamp ") or title in ["MasterCaution", "Gear locked"]:
		var lamp := _copy(part, surface)
		craft.light_letters(lamp, sheet)
		if title == "MasterCaution":
			caution = lamp
		elif title == "Gear locked":
			_gear.append(lamp)
		else:
			var bulb := title.trim_prefix("Lamp ")
			if not lamps.has(bulb):
				lamps[bulb] = []
			lamps[bulb].append(lamp)
		return
	var words := craft.letter(part.mesh.surface_get_material(surface), sheet)
	part.set_surface_override_material(surface, words)
	if title in LETTERS:
		_glow_with(words)


# Size of a window of the model, metres.
func _glass(title: String) -> Vector2:
	var box: AABB = moving["Screen " + title].mesh.get_aabb()
	return Vector2(box.size.x, box.size.z)


func _window(id: String, part: String, dimensions: Vector2, atlas: SubViewport, region: Rect2) -> MeshInstance3D:
	if not craft:
		return super(id, part, dimensions, atlas, region)
	var shape: Mesh = moving[part].mesh
	var face := super(id, part, dimensions, atlas, region)
	var printed := part not in tubes
	craft.light_window(face.material_override, sheet_of.get(part, "front"), shape, printed, part in bulbs)
	if printed:
		_glow_with(face.material_override)
	return face


# A ball in the place of a window of the model, in the light of its surroundings.
func _gyro(id: String, title: String, standby: bool) -> ShaderMaterial:
	_ball(id, Vector3.ZERO, _glass(title).x, standby)
	var window: MeshInstance3D = moving["Screen " + title]
	moving.erase("Screen " + title)
	var face: MeshInstance3D = get_node(id)
	face.transform = window.transform * Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(0, .0003, 0))
	var ball: ShaderMaterial = face.material_override
	craft.light_window(ball, "front", window.mesh, true, false)
	ball.shader = preload("res://flight/cockpit/crafted_ball.gdshader")
	_glow_with(ball)
	window.free()
	return ball


func _glow_with(made: ShaderMaterial) -> void:
	if made not in _letters:
		made.set_shader_parameter("glow_tint", edge_light)
		_letters.append(made)


func suspend() -> void:
	super()
	if craft:
		craft.suspend()


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	super(game, dt, spool, illumination)
	if not craft:
		return
	var pit: Node3D = get_parent()
	var night: float = game.weather.night_amount
	craft.fly(pit.global_transform, pit.eye, game.weather, floodlight * (illumination * night * .34), dt)
	var dusk := maxf(night, 1 - smoothstep(.12, .45, game.weather.direction.y))
	var glow := dusk * illumination * .55
	if not is_equal_approx(glow, _lettered):
		_lettered = glow
		for made in _letters:
			made.set_shader_parameter("glow", glow)
