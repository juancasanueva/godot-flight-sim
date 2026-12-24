extends "res://flight/cockpit/crafted_station.gd"
## F-22A pilot station: the head-up display in its black arch, the keypad between two small
## displays, three large ones below and one on the pedestal, the stick at the right and the
## throttles at the left. The canopy has no frame, and there are no mirrors.
const LOOK_DOWN := .31 # The three large displays stand below the keypad.
const READING := Vector2(44, -.52) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.372) # Middle of the main display.
const RaptorSystems := preload("res://flight/cockpit/raptor_systems.gd")
const RaptorFaces := preload("res://flight/cockpit/raptor_faces.gd")
const RaptorPage := preload("res://flight/cockpit/raptor_page.gd")
const TUBES := ["LEFT", "RIGHT", "MAIN", "CENTRE"]
const MAIN := 2 # The large one.
const FLAPS := 20.0 # Degrees when the gear is down.
const EDGES := .155 # The keys around a display, in sides of its glass.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Orange band", "Guards",
		"Yellow tags", "Worn enamel", "Unit frame", "Primer", "Pane edge"],
	"casting": ["Anodized sill", "Seat castings", "Floor", "Combiner posts"],
	"black": ["Powder coat", "Glare shield", "Bakelite", "Console", "Black enamel", "Grab bars"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"fleece": ["Worn cushion"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve", "Seal cloth"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Scale", "Engraving", "Knobs", "White keys", "Channel card", "Flood lens", "Arc green", "Phosphor"],
}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, RaptorFaces.new(), Displays.new(Picture.new(RaptorSystems.new()), RaptorPage,
		[RaptorPage.POWER, RaptorPage.FUEL, RaptorPage.SIT, RaptorPage.STORES]), "raptor")
	monitors = ["LeftDisplay", "RightDisplay", "MainDisplay", "CentreDisplay"]
	engines = 2
	sharp = true
	placards = ["BATTERY", "CNI AND DISPLAYS", "APU START", "PARKING BRAKE", "APG-77 RADAR", "MAP RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE"]
	rocker = Vector3(.095, -.2128, -.558) # The arrows of the keypad at the lower right.
	rocker_reach = 9
	paints = MADE
	floodlight = Color(.80, 1.0, .96)
	edge_light = Color("8dffd0")
	tubes = ["Screen COMM", "Screen UPPER LEFT", "Screen UPPER RIGHT"]
	for i in 6:
		tubes.append("Screen ROW%d" % i)
	for tube: String in TUBES:
		tubes.append("Screen " + tube)
	sheet_of = {"Screen COMM": "sides"}
	combiner = Color(.10, .20, .17, .10)
	_mount(preload("res://models/interior/raptor_front.glb"), "Panel")
	_mount(preload("res://models/interior/raptor_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/raptor_seat.glb"), "Seat")
	_mount(preload("res://models/interior/raptor_canopy.glb"), "Canopy")
	_dim()
	(displays.screens[MAIN] as RaptorPage).enlarge()
	for side in TUBES.size():
		_window(monitors[side], "Screen " + TUBES[side], _glass(TUBES[side]), displays, Rect2(512 * side, 0, 512, 512))
	var atlas := _sheet(RaptorFaces.SHEET)
	for i in 6:
		_window("Upfront %d" % i, "Screen ROW%d" % i, _glass("ROW%d" % i), atlas, RaptorFaces.line_of(i))
	for item in [["CrewDisplay", "UPPER LEFT", RaptorFaces.CREW], ["StandbyDisplay", "UPPER RIGHT", RaptorFaces.BACKUP], ["Radio", "COMM", RaptorFaces.RADIO]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	var hud := _face("CombinerHUD", RaptorFaces.PLATE, RaptorFaces.ARCH.size / RaptorFaces.SCALE, atlas, RaptorFaces.ARCH)
	hud.rotation.x = RaptorFaces.TIP
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn.
func _dim() -> void:
	var dark := func(bulb: StandardMaterial3D) -> void:
		bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
		bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
		bulb.albedo_color = bulb.albedo_color.darkened(.8)
	for title: String in lamps:
		lamps[title].map(dark)
	for bulb: StandardMaterial3D in lamps["GEAR UNSAFE"]:
		bulb.emission = Color(.24, .012, .004) # A brighter red looks orange.
	dark.call(caution)


func _edge(side: int) -> float:
	return .2032 if side == MAIN else .1588


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-EDGES, -EDGES, 1 + 2 * EDGES, 1 + 2 * EDGES)


func _answer(side: int, place: Vector2) -> int:
	var screen: RaptorPage = displays.screens[side]
	var page := screen.answer(place)
	return RANGE_KEY if page == RaptorPage.RANGE_KEY else page - screen.page


func _fragile() -> Array:
	return monitors + ["CrewDisplay", "StandbyDisplay"]


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: RaptorSystems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, FLAPS * down, dt * 9 if dt > 0 else FLAPS)
	jet.wheels = wheels
	jet.hook = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_pull("Handle HOOK", .34 if jet.hook else -.34, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	match title:
		"READY": return picture.nav.armed and picture.weapon != ""
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as RaptorFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .06
	if caution.emission_energy_multiplier < 1:
		caution.emission_energy_multiplier = .06
