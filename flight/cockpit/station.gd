extends Node3D
## A modelled cockpit with live displays and instruments: the part that viper.gd,
## warthog.gd and hornet.gd share. Authoring origin is the eye, not the aircraft pivot.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const Displays := preload("res://flight/cockpit/viper_displays.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Page := preload("res://flight/cockpit/viper_page.gd")
const Glass := preload("res://flight/cockpit/viper_glass.gdshader")
const Optics := preload("res://flight/cockpit/optics.gd")
const Ball := preload("res://flight/cockpit/viper_ball.gdshader")
const RANGE_KEY := 99 # Answer of touch() for a key that changes the range of the map.
const LAMP_TEST := 1.6 # Seconds that every lamp stays lit after power up.

var picture: Picture
var faces: Faces
var displays: Displays
## What differs from one cockpit to the next.
var monitors := ["Radar", "Map"] # Left and right display, and any others.
var engines := 1
var edge := .145 # Side of a display, metres.
var spacing := Page.Look.KEYS # Pixels between the buttons below a display.
## Names of the eight controls, in the order of switches.gd.
var placards := ["MAIN POWER", "AVIONICS", "ENGINE START", "PARKING BRAKE", "RADAR", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
var levers := {} # Start-up lever and its place in switches.gd.
var knobs := {"FLOOD": "Switch FLOOD", "NVG": "Switch NVG"}
var meaning := {} # Lamps whose name differs from the fault that lights them.
var lamplight := true # Lit by the lamps of optics.gd at night; a model with baked light has its own.
var sharp := false # The speed blur of the lens leaves the panel alone.
var urgent := [] # Lamps that flash.
var rocker := Vector3.ZERO # Control of the map range.
var rocker_reach := 30.0 # How near a click has to come to it, in pixels of a 720p screen.
var mirror := Vector2.ZERO # Glass of the mirrors, when the model has their frames.
var crown := Vector3.ZERO # Middle of the mirror at the top of the bow, if there is one.
var bend := Optics.BEND # How the bow that carries them curves, and how far up it they sit.
var slope := Optics.SLOPE
var panes := {} # Free-shaped glass of the model: LEFT, RIGHT and CROWN, instead of the above.
var wheels := 1.0 # Travel of the landing gear, 0 up and locked.
var caution: StandardMaterial3D
var indicators: StandardMaterial3D
var coatings: Array[ShaderMaterial] = []
var lamps := {} # Materials by lamp name.
var moving := {} # Needles, stick and throttle by name.
var glasses: Array[ShaderMaterial] = []
var balls: Array[ShaderMaterial] = []
var legends: Array[StandardMaterial3D] = []
var _rest := {} # Transform of each moving part in the model.
var _indexer: Array[StandardMaterial3D] = [null, null, null] # Fast, on speed, slow.
var _gear: Array[StandardMaterial3D] = []
var _last := Basis.IDENTITY
var _stick := Vector2.ZERO
var _lean := PackedFloat32Array([0, 0, 0, 0, 0])
var _glow := StandardMaterial3D.new()
var _tilt := {} # Lean of the other levers.


func _init(aircraft: String, panel: Control, instruments: Faces, screens: Displays) -> void:
	name = aircraft
	faces = instruments
	displays = screens
	picture = screens.see
	_glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_glow.albedo_color = Color("ffcb73")
	picture.panel = panel
	picture.nav = panel.avionics
	faces.panel = panel
	faces.see = picture
	add_child(displays)


# The texture that holds every small instrument.
func _sheet(size: Vector2i) -> SubViewport:
	var atlas := SubViewport.new()
	atlas.size = size
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	add_child(atlas)
	atlas.add_child(faces)
	return atlas


# The first node of a station is its fixed mesh; the others move.
func _mount(scene: PackedScene, station: String) -> MeshInstance3D:
	var root := scene.instantiate()
	var fixed: MeshInstance3D
	for part: MeshInstance3D in root.get_children():
		root.remove_child(part)
		part.owner = null
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var title := String(part.name)
		if part.position == Vector3.ZERO:
			fixed = part
			part.name = station
		else:
			title = title.trim_prefix("Needle ")
			moving[title] = part
			_rest[title] = part.transform
		_dress(part, station)
		add_child(part)
	root.free()
	return fixed


func _dress(part: MeshInstance3D, station: String) -> void:
	for i in part.mesh.get_surface_count():
		var source := part.mesh.surface_get_material(i) as StandardMaterial3D
		var title := source.resource_name.get_slice(".", 0) # Blender numbers its copies.
		match title:
			"Combiner":
				var glass := StandardMaterial3D.new()
				glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				glass.albedo_color = Color(.04, .25, .32, .22)
				part.set_surface_override_material(i, glass)
			"MasterCaution":
				caution = _copy(part, i)
			"MFD green":
				indicators = _copy(part, i)
			"AoaHigh":
				_indexer[2] = _copy(part, i)
			"AoaOnSpeed":
				_indexer[1] = _copy(part, i)
			"AoaLow":
				_indexer[0] = _copy(part, i)
			"Gear locked":
				_gear.append(_copy(part, i))
			"Stencil", "Scale", "Stencils":
				legends.append(_copy(part, i))
			"Cast magnesium", "Powder coat", "Instrument rubber", "Bakelite", "Opal", "Glare shield", "Instrument dial" when station == "Panel":
				var coating := ShaderMaterial.new()
				coating.shader = preload("res://flight/cockpit/viper_finish.gdshader")
				coating.set_shader_parameter("tint", source.albedo_color)
				coating.set_shader_parameter("finish_map", source.albedo_texture)
				coating.set_shader_parameter("roughness", source.roughness)
				coating.set_shader_parameter("metallic", source.metallic)
				coatings.append(coating)
				part.set_surface_override_material(i, coating)
			_ when title.begins_with("Lamp "):
				var bulb := title.trim_prefix("Lamp ")
				if not lamps.has(bulb):
					lamps[bulb] = []
				lamps[bulb].append(_copy(part, i))


## For the materials that the parts do not wear yet.
func spare_materials() -> Array[Material]:
	return [_glow]


func _copy(part: MeshInstance3D, surface: int) -> StandardMaterial3D:
	var own: StandardMaterial3D = part.mesh.surface_get_material(surface).duplicate()
	part.set_surface_override_material(surface, own)
	return own


func _face(id: String, at: Vector3, dimensions: Vector2, atlas: SubViewport, region: Rect2, lens := false) -> MeshInstance3D:
	var glass := ShaderMaterial.new()
	glass.shader = Glass
	glass.set_shader_parameter("atlas", atlas.get_texture())
	var whole := Vector2(atlas.size)
	glass.set_shader_parameter("region", Vector4(region.position.x / whole.x, region.position.y / whole.y,
		region.size.x / whole.x, region.size.y / whole.y))
	glass.set_shader_parameter("lens", lens)
	glass.set_shader_parameter("gain", 1.0 if lens else 1.25)
	glasses.append(glass)
	return _quad(id, at, dimensions, glass)


func _quad(id: String, at: Vector3, dimensions: Vector2, material: Material) -> MeshInstance3D:
	var quad := QuadMesh.new()
	quad.size = dimensions
	var part := MeshInstance3D.new()
	part.name = id
	part.mesh = quad
	part.position = at
	part.material_override = material
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part


# A window in the model keeps the frame it has there.
func _window(id: String, part: String, dimensions: Vector2, atlas: SubViewport, region: Rect2) -> MeshInstance3D:
	var window: MeshInstance3D = moving[part]
	moving.erase(part)
	var face := _face(id, Vector3.ZERO, dimensions, atlas, region)
	face.transform = window.transform * Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(0, .0003, 0))
	window.free()
	return face


func _ball(id: String, at: Vector3, across: float, standby: bool) -> void:
	var ball := ShaderMaterial.new()
	ball.shader = Ball
	ball.set_shader_parameter("standby", standby)
	if standby:
		ball.set_shader_parameter("sky", Color("6fa3c4"))
		ball.set_shader_parameter("earth", Color("4a2c1c"))
	balls.append(ball)
	_quad(id, at, Vector2.ONE * across, ball)


# The numbers on both balls, printed once.
func _print_digits() -> void:
	var sheet := SubViewport.new()
	sheet.size = Vector2i(768, 96)
	sheet.disable_3d = true
	sheet.transparent_bg = true
	sheet.gui_disable_input = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ONCE
	var print := Control.new()
	print.draw.connect(func() -> void:
		for i in 8:
			print.draw_string(faces.panel.face, Vector2(i * 96, 76), str((i + 1) * 10), HORIZONTAL_ALIGNMENT_CENTER, 96, 74))
	sheet.add_child(print)
	add_child(sheet)
	for ball in balls:
		ball.set_shader_parameter("digits", sheet.get_texture())


func suspend() -> void:
	displays.suspend()


## The parts that work as switches, in the order of switches.gd.
func controls() -> Array[Node3D]:
	var spot := Node3D.new()
	spot.name = "Range rocker"
	spot.position = rocker
	spot.set_meta("reach", rocker_reach)
	add_child(spot)
	var order: Array[Node3D] = [null, null, null, null, null, spot, moving[knobs.FLOOD], moving[knobs.NVG]]
	for title: String in levers:
		order[levers[title]] = moving["Switch " + title]
	return order


## Lean the levers, turn the knobs and make the pending switch glow.
func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	var share := 1 - exp(-dt * 22) if dt > 0 else 1.0
	for title: String in levers:
		var index: int = levers[title]
		_lean[index] = lerpf(_lean[index], -.27 if states[index] else .27, share)
		var part := "Switch " + title
		moving[part].transform = _rest[part] * Transform3D(Basis(Vector3.RIGHT, _lean[index]), Vector3.ZERO)
	_turn(knobs.FLOOD, lerpf(-2, 2, illumination))
	_turn(knobs.NVG, 1.0 if states[7] else -1.0)
	_glow.albedo_color.a = .3 + .3 * sin(Time.get_ticks_msec() * .006)
	for title: String in levers:
		moving["Switch " + title].material_overlay = _glow if levers[title] == pending else null


## Display and pushbutton under a point of the screen: x is the side, y the steps to
## turn the page, or RANGE_KEY. Vector2i(-1, 0) when neither display is there.
func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	for side in monitors.size():
		var face: Node3D = get_node(monitors[side])
		var corner := func(x: float, y: float) -> Vector2:
			return camera.unproject_position(face.global_transform * Vector3(x, y, 0))
		var half := Vector2(_edge(side), _tall(side)) * .5
		var a: Vector2 = corner.call(-half.x, half.y)
		var across: Vector2 = corner.call(half.x, half.y) - a
		var down: Vector2 = corner.call(-half.x, -half.y) - a
		var place := Transform2D(across, down, a).affine_inverse() * point
		if _reach().has_point(place):
			return Vector2i(side, _answer(side, place))
	return Vector2i(-1, 0)


# The part of a display that takes clicks, in sides of its glass: the keys below belong to it.
func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1.2)


func _edge(_side: int) -> float:
	return edge


# Most displays are square.
func _tall(side: int) -> float:
	return _edge(side)


# The steps that a click turns the page, given its place on the glass.
func _answer(side: int, place: Vector2) -> int:
	var key := clampi(roundi((place.x - .5) * 512 / spacing), -2, 2)
	return _steps(side, key, place.y > .88)


# How far a click turns the page. `key` counts from the middle button.
func _steps(_side: int, key: int, under: bool) -> int:
	return key if under and key else 1


## The edge of a display on the screen.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var face: Node3D = get_node(monitors[side])
	var half := Vector2(_edge(side), _tall(side)) * .5 + Vector2.ONE * .0015
	var line := PackedVector2Array()
	for corner in [Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1)]:
		line.append(camera.unproject_position(face.global_transform * Vector3(corner.x * half.x, corner.y * half.y, 0)))
	return line


## Everything that depends on the sortie. refresh() follows it with the light.
func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var power: bool = faces.panel.powered
	picture.gather(game, dt, spool)
	displays.refresh(power, dt, game.bay.height_at)
	_dials(power)
	_controls(dt)
	_lights(power, illumination)
	# The picture tears for a moment after a hit, and never quite settles in a dying jet.
	var since := picture.now - picture.systems.struck
	var storm := clampf(1 - since / .8, 0, 1) if since >= 0 else 0.0
	if picture.systems.condition < .3 and fposmod(picture.now * 1.7, 3) < .14:
		storm = maxf(storm, .45)
	for title in _fragile():
		get_node(title).material_override.set_shader_parameter("storm", storm if power else 0.0)


# Screens whose picture suffers with the jet.
func _fragile() -> Array:
	return monitors


func _turn(title: String, clockwise: float) -> void:
	moving[title].transform = _rest[title] * Transform3D(Basis(Vector3.UP, -clockwise), Vector3.ZERO)


func _point(title: String, degrees: float) -> void:
	_turn(title, deg_to_rad(degrees))


# A lever beyond the eight controls: up when `on`.
func _flip(title: String, on: bool, dt: float) -> void:
	_tip(title, -.27 if on else .27, dt)


func _tip(title: String, angle: float, dt: float) -> void:
	_tilt[title] = lerpf(_tilt.get(title, angle), angle, 1 - exp(-dt * 22) if dt > 0 else 1.0)
	var part := "Switch " + title
	moving[part].transform = _rest[part] * Transform3D(Basis(Vector3.RIGHT, _tilt[title]), Vector3.ZERO)


# The landing gear takes its time; the handle goes first.
func _lower(down: float, dt: float) -> void:
	wheels = move_toward(wheels, down, dt / 3.5) if dt > 0 else down
	_pull("Handle GEAR", .34 if down else -.34, dt)


# A handle on its way from one end of its slot to the other.
func _pull(part: String, angle: float, dt: float) -> void:
	_tilt[part] = lerpf(_tilt.get(part, angle), angle, 1 - exp(-dt * 9) if dt > 0 else 1.0)
	moving[part].transform = _rest[part] * Transform3D(Basis(Vector3.RIGHT, _tilt[part]), Vector3.ZERO)


func _dials(_power: bool) -> void:
	pass


func _clock() -> void:
	_turn("HOUR", picture.hour * TAU / 12)
	_turn("MINUTE", fposmod(picture.hour, 1) * TAU)
	_turn("SECOND", fposmod(roundf(picture.hour * 3600), 60) * TAU / 60)


# The first ball needs power; a standby one does not.
func _horizons(power: bool) -> void:
	var flat := Basis.from_euler(Vector3(faces.panel.pitch, 0, faces.panel.bank))
	for i in balls.size():
		var off := i == 0 and not power
		balls[i].set_shader_parameter("attitude", Basis.from_euler(Vector3(-.3, 0, .55)) if off else flat)
		balls[i].set_shader_parameter("heading", picture.heading)
		balls[i].set_shader_parameter("flag", float(off))


# The jet shows what the pilot's hands do: read the stick back from the rotation.
func _controls(dt: float) -> void:
	if dt > 0:
		var turned := _last.transposed() * picture.frame
		var wanted := Vector2(-turned.x.y / 1.65, -turned.z.y / .52) / dt
		_stick = _stick.lerp(wanted.limit_length(1), 1 - exp(-dt * 9))
		_last = picture.frame
	moving["Stick"].transform = _rest["Stick"] * Transform3D(
		Basis.from_euler(Vector3(.12 * _stick.y, 0, -.12 * _stick.x)), Vector3.ZERO)
	for title: String in moving:
		if title.begins_with("Throttle"):
			moving[title].transform = _rest[title] * Transform3D(
				Basis(Vector3.RIGHT, lerpf(.36, -.42, picture.throttle)), Vector3.ZERO)


# Whether a lamp of the model burns, given power.
func _lit(title: String) -> bool:
	return picture.systems.lit(meaning.get(title, title))


func _lights(power: bool, illumination: float) -> void:
	var jet := picture.systems
	var testing := power and displays.screens[0].awake < LAMP_TEST
	for title: String in lamps:
		var on := power and (testing or _lit(title))
		if on and title in urgent and not testing:
			on = fposmod(picture.now, .5) < .34
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.emission_energy_multiplier = 16.0 if on else .35
	caution.emission_energy_multiplier = 14.0 if power and (testing or jet.caution(picture.now)) else .5
	if indicators:
		indicators.emission_energy_multiplier = 1.4 if power else 0.0
	var speed := jet.indexer()
	for i in 3:
		if not _indexer[i]:
			continue # Some jets have no indexer.
		_indexer[i].emission_energy_multiplier = (2.6 if i == 0 else 14.0) if power and (testing or speed == i - 1) else (.08 if i == 0 else .5)
	for bulb in _gear:
		var down := power and picture.gear
		bulb.emission_energy_multiplier = 1.0 if down else .03
		bulb.albedo_color = Color("72ffa0") if down else Color("122a1c")
	var glow := 1.0
	if faces.panel.night:
		glow = .25 + 1.6 * illumination
	for legend in legends:
		legend.emission_energy_multiplier = glow
	var night: bool = faces.panel.night
	for glass in glasses:
		glass.set_shader_parameter("daylight", 0.0 if night else 1.0)
	for i in balls.size():
		balls[i].set_shader_parameter("daylight", 0.0 if night else 1.0)
		balls[i].set_shader_parameter("brightness", .35 + .4 * illumination if night else 1.0)


func refresh(local_sun: Vector3) -> void:
	for coating in coatings:
		coating.set_shader_parameter("sun_local", local_sun)
	for glass in glasses:
		glass.set_shader_parameter("sun_local", local_sun)
	faces.queue_redraw()
