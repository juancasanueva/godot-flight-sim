extends "res://flight/cockpit/crafted_station.gd"
## YF-23 pilot station: two displays with keys all around, the up-front controller between them
## under a wide glass, a flat screen on the pedestal, and a round bow with two mirrors.
const LOOK_DOWN := .2
const READING := Vector2(44, -.56) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.229, -.350) # Middle of the right display.
const WidowSystems := preload("res://flight/cockpit/widow_systems.gd")
const WidowFaces := preload("res://flight/cockpit/widow_faces.gd")
const WidowPage := preload("res://flight/cockpit/widow_page.gd")
const TUBES := ["LEFT", "RIGHT", "CENTRE"]
const CENTRE := 2 # The flat screen, low on the pedestal.
const FLAPS := 20.0 # Degrees when the gear is down.
const CAPS := ["SHOOT", "LOW ALT", "SAM"] # Lights that burn all over, not just their letters.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Maroon", "Khaki",
		"Orange band", "Guards", "Oxygen green", "Pane edge", "Primer", "Worn enamel", "Yellow tags", "Unit frame", "Bow enamel", "Cadmium", "Olive drab"],
	"casting": ["Anodized sill", "Seat castings", "Floor", "Scuffs"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Tan grips", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"fleece": ["Worn cushion"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve", "Dark strands", "Satin nylon"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Canopy nuts", "Brass", "Gunmetal", "Mirror backing"],
	"plain": ["Stencil", "Scale", "Stencils", "Instrument dial", "Engraving", "Knobs", "White keys", "Channel card", "Lamp glass", "Phosphor", "Arc green", "Opal"],
}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, WidowFaces.new(), Displays.new(Picture.new(WidowSystems.new()), WidowPage,
		[WidowPage.ADI, WidowPage.HSI, WidowPage.TSD]), "widow")
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	engines = 2
	sharp = true
	placards = ["BATTERY", "AVIONICS POWER", "APU START", "PARKING BRAKE", "RADAR", "MAP RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE", "SAM", "LOW ALT"]
	rocker = Vector3(.090, -.589, -.643) # RNG and MAP, at the right of the flat screen.
	rocker_reach = 14
	paints = MADE
	floodlight = Color(.80, 1.0, .92)
	edge_light = Color("a8ffc8")
	tubes = ["Screen ENGINES", "Screen RADIO"]
	for i in 6:
		tubes.append("Screen ROW%d" % i)
	for tube: String in TUBES:
		tubes.append("Screen " + tube)
	sheet_of = {"Screen RADIO": "sides"}
	combiner = Color(.10, .17, .16, .09)
	_mount(preload("res://models/interior/widow_front.glb"), "Panel")
	_mount(preload("res://models/interior/widow_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/widow_seat.glb"), "Seat")
	_mount(preload("res://models/interior/widow_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var atlas := _sheet(WidowFaces.SHEET)
	(displays.screens[CENTRE] as WidowPage).flatten()
	for side in TUBES.size():
		var screen: WidowPage = displays.screens[side]
		screen.mirror = atlas.get_texture()
		screen.mirror_region = WidowFaces.PANE
		var region := Rect2(512 * side, 0, 512, 512)
		if side == CENTRE:
			region = Rect2(region.position + WidowPage.Signs.FRAME.position, WidowPage.Signs.FRAME.size)
		_window(monitors[side], "Screen " + TUBES[side], _glass(TUBES[side]), displays, region)
	(displays.screens[Displays.LEFT] as WidowPage).advises = true
	for i in 6:
		_window("Upfront %d" % i, "Screen ROW%d" % i, _glass("ROW%d" % i), atlas, WidowFaces.row_of(i))
	_window("Engines", "Screen ENGINES", _glass("ENGINES"), atlas, WidowFaces.MONITOR)
	_window("Radio", "Screen RADIO", _glass("RADIO"), atlas, WidowFaces.RADIO)
	_gyro("Standby", "STANDBY", true)
	_print_digits()
	var hud := _face("CombinerHUD", WidowFaces.PLACE, WidowFaces.PANE.size / WidowFaces.SCALE, atlas, WidowFaces.PANE)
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
	for bulb: StandardMaterial3D in lamps["SHOOT"]:
		bulb.emission *= .5
	for bulb: StandardMaterial3D in lamps["GEAR UNSAFE"]:
		bulb.emission = Color(.24, .012, .004) # A brighter red looks orange.
	dark.call(caution)


func _edge(side: int) -> float:
	return .151 if side == CENTRE else .153


func _tall(side: int) -> float:
	return .113 if side == CENTRE else .155


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-.15, -.15, 1.3, 1.3)


func _answer(side: int, place: Vector2) -> int:
	return _asked((displays.screens[side] as WidowPage).answer(place))


func _fragile() -> Array:
	return monitors + ["Engines"]


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: WidowSystems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, FLAPS * down, dt * 9 if dt > 0 else FLAPS)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_turn("Switch UFC", .9 if states[1] else -.9)
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	var jet: WidowSystems = picture.systems
	var ground := picture.weapon.begins_with("AGM")
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	match title:
		"LOW ALT": return jet.lit("MINIMUM")
		"SAM": return picture.warning > 1
		"A/A": return fighting and not ground
		"A/G": return fighting and ground
		"NAV": return not fighting and not picture.gear
		"INST": return not fighting and picture.gear
		"SHOOT": return picture.target != null and (not picture.shoot or fposmod(picture.now, .5) < .34) # LOCK is steady.
		"NOSE", "LEFT", "RIGHT": return wheels >= 1
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
		"APU READY": return jet.apu > 90
		"EPU": return jet.lit("L GEN") and jet.lit("R GEN")
		"OXY FLOW": return fposmod(picture.now, 4) < 1.7 # As the pilot breathes.
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	super(power, illumination)
	for title: String in CAPS:
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .02
	if caution.emission_energy_multiplier < 1:
		caution.emission_energy_multiplier = .06


func _dials(_power: bool) -> void:
	_clock()
	_horizons(true) # Its only ball is the standby one.
