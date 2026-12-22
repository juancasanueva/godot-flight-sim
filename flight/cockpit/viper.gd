extends Node3D
## F-16C pilot stations. Authoring origin is the eye, not the aircraft pivot.
const AIRCRAFT := ["Falcon", "Barak"]
const LOOK_DOWN := .05  # Keep the forward sightline just above screen center.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const Displays := preload("res://flight/cockpit/viper_displays.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Glass := preload("res://flight/cockpit/viper_glass.gdshader")
const Ball := preload("res://flight/cockpit/viper_ball.gdshader")
const LEVERS := {"BATT": 0, "AVIO": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
const LAMP_TEST := 1.6 # Seconds that every lamp stays lit after power up.
## Lamps whose name differs from the fault that lights them.
const MEANING := {"OBST": "LOW", "TF FAIL": "SINK", "OVERHEAT": "ENG FIRE", "EQUIP": "FAULT"}
const DIAL := PI * 1.4833 # Sweep of the engine dials; they start at the lower left.
const START := -PI * .75

var picture := Picture.new()
var faces := Faces.new()
var displays := Displays.new(picture)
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


func _init(aircraft: String, panel: Control) -> void:
	name = aircraft
	_glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_glow.albedo_color = Color("ffcb73")
	picture.panel = panel
	picture.nav = panel.avionics
	_mount(preload("res://models/interior/viper_front.glb"), "Panel")
	_mount(preload("res://models/interior/viper_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/viper_seat.glb"), "Seat")

	add_child(displays)
	_face("Radar", Vector3(-.235, -.396, -.738), Vector2(.145, .145), displays, Rect2(0, 0, 512, 512))
	_face("Map", Vector3(.235, -.396, -.738), Vector2(.145, .145), displays, Rect2(512, 0, 512, 512))
	var atlas := SubViewport.new()
	atlas.size = Vector2i(1024, 1024)
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	add_child(atlas)
	faces.panel = panel
	faces.see = picture
	atlas.add_child(faces)
	_face("Data", Vector3(.211, -.186, -.743), Vector2(.126, .044), atlas, Faces.DATA)
	_face("Airspeed", Vector3(-.06, -.46, -.738), Vector2.ONE * .102, atlas, Faces.AIRSPEED, true)
	_face("Altitude", Vector3(.06, -.46, -.738), Vector2.ONE * .102, atlas, Faces.ALTITUDE, true)
	_face("Compass", Vector3(0, -.701, -.738), Vector2.ONE * .086, atlas, Faces.COMPASS, true)
	_face("Threats", Vector3(-.196, -.235, -.754), Vector2.ONE * .1, atlas, Faces.THREATS, true)
	_face("FuelFlow", Vector3(.276, -.2695, -.7562), Vector2(.0395, .0169), atlas, Faces.FLOW)
	_face("Alpha", Vector3(-.093, -.58, -.7442), Vector2(.039, .078), atlas, Faces.ALPHA)
	_face("Climb", Vector3(.093, -.58, -.7442), Vector2(.039, .078), atlas, Faces.CLIMB)
	_dispenser(atlas)
	_ball("Attitude", Vector3(0, -.58, -.7375), .089, false)
	_ball("Standby", Vector3(.198, -.254, -.7525), .065, true)
	_print_digits()
	# Keep the symbology in front of the raked glass and behind its rim.
	var hud := _face("CombinerHUD", Vector3(0, 0, -.78), Vector2(.229, .244), atlas, Faces.HUD)
	hud.rotation.x = -atan(110.0 / 248.0)
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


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
		var title := source.resource_name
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


# The window on the sloping console keeps the frame it has in the model.
func _dispenser(atlas: SubViewport) -> void:
	var window: MeshInstance3D = moving["Screen CMDS"]
	moving.erase("Screen CMDS")
	var face := _face("Dispenser", Vector3.ZERO, Vector2(.118, .0126), atlas, Faces.DISPENSER)
	face.transform = window.transform * Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(0, .0003, 0))
	window.free()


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
	var rocker := Node3D.new()
	rocker.name = "Range rocker"
	rocker.position = Vector3(-.076, -.301, -.677)
	add_child(rocker)
	var parts: Array[Node3D] = []
	for title in ["BATT", "AVIO", "START", "BRAKE", "RADAR", "", "FLOOD", "NVG"]:
		parts.append(moving["Switch " + title] if title else rocker)
	return parts


## Lean the levers, turn the knobs and make the pending switch glow.
func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	var share := 1 - exp(-dt * 22) if dt > 0 else 1.0
	for title: String in LEVERS:
		var index: int = LEVERS[title]
		_lean[index] = lerpf(_lean[index], -.27 if states[index] else .27, share)
		var part := "Switch " + title
		moving[part].transform = _rest[part] * Transform3D(Basis(Vector3.RIGHT, _lean[index]), Vector3.ZERO)
	_turn("Switch FLOOD", lerpf(-2, 2, illumination))
	_turn("Switch NVG", 1.0 if states[7] else -1.0)
	_glow.albedo_color.a = .3 + .3 * sin(Time.get_ticks_msec() * .006)
	for title: String in LEVERS:
		moving["Switch " + title].material_overlay = _glow if LEVERS[title] == pending else null


## Display and pushbutton under a point of the screen: x is the side, y the steps to
## turn the page. Vector2i(-1, 0) when neither display is there.
func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	for side in 2:
		var face: Node3D = get_node(["Radar", "Map"][side])
		var corner := func(x: float, y: float) -> Vector2:
			return camera.unproject_position(face.global_transform * Vector3(x, y, 0))
		var a: Vector2 = corner.call(-.0725, .0725)
		var across: Vector2 = corner.call(.0725, .0725) - a
		var down: Vector2 = corner.call(-.0725, -.0725) - a
		var place := Transform2D(across, down, a).affine_inverse() * point
		# The keys below the glass belong to it too.
		if place.x > 0 and place.x < 1 and place.y > 0 and place.y < 1.2:
			var key := clampi(roundi((place.x - .5) * 512 / 82.4), -2, 2)
			return Vector2i(side, key if place.y > .88 and key else 1)
	return Vector2i(-1, 0)


## The edge of a display on the screen.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var face: Node3D = get_node(["Radar", "Map"][side])
	var edge := PackedVector2Array()
	for corner in [Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1)]:
		edge.append(camera.unproject_position(face.global_transform * Vector3(corner.x * .074, corner.y * .074, 0)))
	return edge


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
	for title in ["Radar", "Map", "Data"]:
		get_node(title).material_override.set_shader_parameter("storm", storm if power else 0.0)


func _needle(title: String, share: float) -> void:
	_turn(title, START + DIAL * clampf(share, 0, 1.02))


func _turn(title: String, clockwise: float) -> void:
	moving[title].transform = _rest[title] * Transform3D(Basis(Vector3.UP, -clockwise), Vector3.ZERO)


func _dials(power: bool) -> void:
	var jet := picture.systems
	_needle("OIL", jet.oil / 80)
	_needle("NOZ", jet.nozzle / 100)
	_needle("RPM", jet.rpm / 110)
	_needle("FTIT", jet.ftit / 1200)
	const TRAY := 4.52 / DIAL # The side console dials sweep 259 degrees.
	_needle("FUEL", jet.fuel / 8000 * TRAY if power else 0.0)
	var pressure := 3.1 / 8 * smoothstep(5, 50, jet.rpm) * TRAY
	_needle("A", pressure * lerpf(.2, 1, smoothstep(.1, .5, jet.condition)))
	_needle("B", pressure)
	_turn("HOUR", picture.hour * TAU / 12)
	_turn("MINUTE", fposmod(picture.hour, 1) * TAU)
	_turn("SECOND", fposmod(roundf(picture.hour * 3600), 60) * TAU / 60)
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
	moving["Throttle"].transform = _rest["Throttle"] * Transform3D(
		Basis(Vector3.RIGHT, lerpf(.36, -.42, picture.throttle)), Vector3.ZERO)


func _lights(power: bool, illumination: float) -> void:
	var jet := picture.systems
	var testing := power and displays.screens[0].awake < LAMP_TEST
	for title: String in lamps:
		var on := power and (testing or jet.lit(MEANING.get(title, title)))
		if on and title in ["ENG FIRE", "OBST", "TF FAIL"] and not testing:
			on = fposmod(picture.now, .5) < .34
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.emission_energy_multiplier = 16.0 if on else .35
	caution.emission_energy_multiplier = 14.0 if power and (testing or jet.caution(picture.now)) else .5
	indicators.emission_energy_multiplier = 1.4 if power else 0.0
	var speed := jet.indexer()
	for i in 3:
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
