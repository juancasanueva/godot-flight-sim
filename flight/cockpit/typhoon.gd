extends "res://flight/cockpit/crafted_station.gd"
## Eurofighter Typhoon pilot station: the wide head-up display on its two arms, three displays with
## live window keys around them, the data window and the engine figures between those, the warning
## panel at the right knee, the stick in the middle and the throttles at the left.
const LOOK_DOWN := .15
const READING := Vector2(50, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.3) # Middle of the three displays.
const TyphoonSystems := preload("res://flight/cockpit/typhoon_systems.gd")
const TyphoonFaces := preload("res://flight/cockpit/typhoon_faces.gd")
const TyphoonPage := preload("res://flight/cockpit/typhoon_page.gd")
const Keys := preload("res://flight/cockpit/typhoon_keys.gd")
const TUBES := ["LEFT", "RIGHT", "CENTRE"]
const FLAPS := 20.0 # Degrees when the gear is down.
const EDGES := .165 # The keys around a display, in sides of its glass.
const BURN := 4.0 # Brighter lamps would lose their color.
const FRONT := .0038 # The words on those keys stand this far in front of the glass, metres.
## Pages on the ground and in the air. The jet changes them by itself at take-off and after the
## landing, unless the pilot has chosen another one.
const PHASES := [[TyphoonPage.CUE, TyphoonPage.POWER, TyphoonPage.CHART], [TyphoonPage.ATTACK, TyphoonPage.STORES, TyphoonPage.CHART]]
## Words that shine whenever the jet has power; the other lamps report something.
const LEGENDS := ["HOOK", "FCS", "LADDER", "EMGY", "JETT", "KEYS", "REV", "AGE", "APU"]
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Orange band", "Guards",
		"Yellow tags", "Worn enamel", "Unit frame", "Primer", "Pane edge", "Cadmium"],
	"casting": ["Anodized sill", "Seat castings", "Floor", "Combiner posts"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"waffle": ["Satin nylon"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve", "Bristles"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Scale", "Engraving", "Knobs", "White keys", "Channel card", "Flood lens", "Vermilion glass", "Phosphor", "Cautions"],
}

var _phase := 0
var _legends := Keys.new()


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, TyphoonFaces.new(), Displays.new(Picture.new(TyphoonSystems.new()), TyphoonPage, PHASES[0]), "typhoon")
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	engines = 2
	edge = .1588
	sharp = true
	placards = ["BATTERY", "AVIONICS MASTER", "APU START", "PARKING BRAKE", "CAPTOR RADAR", "MAP RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	rocker = Vector3(-.096, -.340, -.660) # The upper left key of the display in the middle.
	rocker_reach = 9
	paints = MADE
	floodlight = Color(.80, 1.0, .92)
	edge_light = Color("b8ffcf")
	tubes = ["Screen DWP", "Screen DATA", "Screen STANDBY", "Screen ENTRY", "Screen TACAN"]
	for tube: String in TUBES:
		tubes.append("Screen " + tube)
	sheet_of = {"Screen DWP": "sides"}
	combiner = Color(.16, .22, .16, .07)
	_mount(preload("res://models/interior/typhoon_front.glb"), "Panel")
	_mount(preload("res://models/interior/typhoon_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/typhoon_seat.glb"), "Seat")
	_mount(preload("res://models/interior/typhoon_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()
	(displays.screens[2] as TyphoonPage).central = true
	var words := _legend_sheet()
	for side in TUBES.size():
		var glass := _window(monitors[side], "Screen " + TUBES[side], _glass(TUBES[side]), displays, Rect2(512 * side, 0, 512, 512))
		for part in 3:
			var at: Vector2 = [Vector2(-96, 4), Vector2(96, 4), Vector2(0, 97)][part]
			var region := Keys.place(side, part)
			_ink("Keys %d %d" % [side, part], glass, at, FRONT, region.size / Keys.SCALE, words, region)
	_instruments()


# The windows of the smaller instruments, and the ink over those parts that have none.
func _instruments() -> void:
	var atlas := _sheet(TyphoonFaces.SHEET)
	var data := _window("DataWindow", "Screen DATA", _glass("DATA"), atlas, TyphoonFaces.MESSAGES)
	var standby := _window("StandbyDisplay", "Screen STANDBY", _glass("STANDBY"), atlas, TyphoonFaces.BACKUP)
	var entry := _window("EntryWindow", "Screen ENTRY", _glass("ENTRY"), atlas, TyphoonFaces.ENTRY)
	var radio := _window("Tacan", "Screen TACAN", _glass("TACAN"), atlas, TyphoonFaces.TACAN)
	_window("WarningPanel", "Screen DWP", _glass("DWP"), atlas, TyphoonFaces.WARNINGS)
	# Millimetres to the right and down from the window that lies in the same plane, and in front of it.
	for item in [
			["Figures", data, Vector2(3.5, 82), -.0008, Vector2(143, 80), TyphoonFaces.FIGURES],
			["HudKeys", data, Vector2(0, -55), .0104, Vector2(143, 19), TyphoonFaces.GLARE],
			["ShieldKeys", standby, Vector2(-332.2, 13), -.0084, Vector2(88.9, 61), TyphoonFaces.PLATES],
			["LowHeight", standby, Vector2(141, 33), -.0108, Vector2(26, 9.6), TyphoonFaces.LOW_HEIGHT],
			["Corner", entry, Vector2(6.5, -56.5), -.0008, Vector2(47, 33), TyphoonFaces.CORNER],
			["Net", radio, Vector2(-8, 32), .0005, Vector2(18, 25), TyphoonFaces.NET],
			["Squawk", radio, Vector2(30, 100), .0005, Vector2(17, 78), TyphoonFaces.SQUAWK]]:
		_ink(item[0], item[1], item[2], item[3], item[4], atlas, item[5])
	var hud := _face("CombinerHUD", TyphoonFaces.PLATE, TyphoonFaces.ARCH.size / TyphoonFaces.SCALE, atlas, TyphoonFaces.ARCH)
	hud.rotation.x = TyphoonFaces.TIP
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Letters alone, in the plane of a window or in front of it. Sizes in millimetres.
func _ink(id: String, window: Node3D, at: Vector2, front: float, size: Vector2, atlas: SubViewport, region: Rect2) -> void:
	var strip := _face(id, Vector3.ZERO, size * .001, atlas, region)
	strip.transform = window.transform * Transform3D(Basis(), Vector3(at.x * .001, -at.y * .001, front))
	strip.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	strip.material_override.render_priority = 1


func _legend_sheet() -> SubViewport:
	var sheet := SubViewport.new()
	sheet.size = Keys.SHEET
	sheet.disable_3d = true
	sheet.transparent_bg = true
	sheet.gui_disable_input = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ONCE
	_legends.screens = displays.screens
	sheet.add_child(_legends)
	add_child(sheet)
	return sheet


# Captions stay dark until they burn.
func _dim() -> void:
	var dark := func(bulb: StandardMaterial3D) -> void:
		bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
		bulb.emission = Color.from_hsv(bulb.albedo_color.h, minf(bulb.albedo_color.s * 1.5, 1), .5)
		bulb.albedo_color = bulb.albedo_color.darkened(.8)
	for title: String in lamps:
		lamps[title].map(dark)
	dark.call(caution)
	_indexer.map(dark)


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-EDGES, -EDGES, 1 + 2 * EDGES, 1 + 2 * EDGES)


# Its displays lean away from the pilot, so the keys at their corners need the true perspective.
func _place(camera: Camera3D, side: int, point: Vector2) -> Vector2:
	var glass: Node3D = get_node(monitors[side])
	var from := glass.to_local(camera.project_ray_origin(point))
	var way := glass.to_local(camera.project_ray_origin(point) + camera.project_ray_normal(point)) - from
	var far := -from.z / way.z
	if far < 0: # Behind the pilot who looks back.
		return Vector2.INF
	var at := from + way * far
	return Vector2(.5 + at.x / edge, .5 - at.y / edge)


func _answer(side: int, place: Vector2) -> int:
	return _asked((displays.screens[side] as TyphoonPage).answer(place))


func _fragile() -> Array:
	return monitors + ["DataWindow", "StandbyDisplay"]


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: TyphoonSystems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, FLAPS * down, dt * 9 if dt > 0 else FLAPS)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	_change_pages()
	super(game, dt, spool, illumination)
	_legends.refresh()


# From one phase of the flight to the next: only the pages that the pilot has left alone. The deck
# of the carrier lies 72 feet above the water, so the speed tells whether the jet flies.
func _change_pages() -> void:
	var panel := faces.panel
	var phase := _phase
	if panel.speed_kt < 90:
		if panel.clearance_ft < (100 if wheels > 0 else 15):
			phase = 0
	elif panel.clearance_ft > 60:
		phase = 1
	if phase == _phase or displays._borrowed >= 0: # A missile gives the display back first.
		return
	for side in displays.screens.size():
		if displays.screens[side].page == PHASES[_phase][side]:
			displays.screens[side].page = PHASES[phase][side]
	_phase = phase


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	match title:
		"READY": return picture.nav.armed and picture.weapon != ""
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as TyphoonFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			if title in LEGENDS:
				bulb.emission_energy_multiplier = (1.2 if faces.panel.night else 2.4) if power else 0.0
			else:
				_calm(bulb)
	_calm(caution)
	# The three lights of the angle of attack are for the approach.
	for bulb in _indexer:
		_calm(bulb, picture.gear or (faces as TyphoonFaces).testing)


func _calm(bulb: StandardMaterial3D, wanted := true) -> void:
	bulb.emission_energy_multiplier = minf(bulb.emission_energy_multiplier, BURN) if wanted and bulb.emission_energy_multiplier > 1 else .06
