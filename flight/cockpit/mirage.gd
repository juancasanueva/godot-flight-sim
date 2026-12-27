extends "res://flight/cockpit/crafted_station.gd"
## Mirage 2000 pilot station: a three-cornered panel under the straight edges of the shield, the
## head-up display on two dark arms with its grey box in front, the square radar display below it,
## round dials with white print, the green words of the armament panel, the scope of the warning
## receiver, white sills, and a round bow with one wide mirror.
const LOOK_DOWN := .21
const READING := Vector2(46, -.58) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.50)
const Systems := preload("res://flight/cockpit/mirage_systems.gd")
const MirageFaces := preload("res://flight/cockpit/mirage_faces.gd")
const Radar := preload("res://flight/cockpit/mirage_page.gd")
const Serval := preload("res://flight/cockpit/mirage_pages/serval.gd")
const Tubes := preload("res://flight/cockpit/fulcrum_displays.gd") # Two of different kinds.
enum { RADAR, SERVAL }

# --- Printed scales: the reading, and degrees clockwise from the top -------------------------
const KNOTS := [[0, 0], [50, 20], [100, 50], [150, 88], [200, 121], [300, 174], [400, 232], [500, 272], [600, 305], [700, 331], [800, 353]]
const CLIMB := [[-6, 90], [-4, 134], [-2, 180], [-1, 222], [-.5, 246], [0, 270], [.5, 294], [1, 318], [2, 360], [4, 406], [6, 450]]
const SONIC := 661.0 # Knots at Mach 1 on the scale of the airspeed needle.
const ALPHA_STEP := .0022 # The orange mark climbs this far for each degree, metres.
const TO_ROUTE := 158.0 # Where the small pointer of the navigation indicator says NAV,
const TO_BEACON := 180.0 # and where it says TAC.
const HANDS_OFF := 1.2 # Seconds without a hand on the stick before the autopilot holds the jet.
const PHOSPHOR := Vector3(.22, 1.0, .40)
const DEEP := .8 # How much darker lamps are at rest.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cockpit enamel", "Navy enamel", "Unit frame", "Inner wall", "Side panels", "Olive drab", "Cadmium", "Guards", "Rescue",
		"Vermilion wheels", "Orange band", "Yellow tags", "Worn enamel", "Black enamel", "Primer", "Scuffs"],
	"casting": ["Bow enamel", "Anodized sill", "Phosphate", "Seat castings", "Floor"],
	"black": ["Powder coat", "Parkerized", "Console", "Turned bezel", "Bakelite", "Legend caps", "Glare shield"],
	"moulded": ["Instrument rubber", "Rubber", "Shroud"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Canvas seal", "Canvas piping", "Boot cloth", "Braided sleeve",
		"Satin nylon"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Scale", "Stencils", "Scale blue", "Scale red", "Instrument dial", "Engraving", "Knobs", "Ivory grips",
		"White keys", "Lamp glass", "Phosphor", "Arc green", "Glass edge", "Print on lights", "Lens", "Vermilion glass", "Unlit red", "Glazed cover"],
}
const ON_THE_SIDES := ["PANNES", "TRAIN", "GOUVERNES", "RADIO", "PCN", "ILS", "TACAN"]


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, MirageFaces.new(), Tubes.new(Picture.new(Systems.new()), [Radar, Serval],
		[Rect2(0, 0, 512, 512), Rect2(512, 0, 512, 512)], Vector2i(1024, 512)), "mirage")
	monitors = ["RadarDisplay", "WarningScope"]
	engines = 1
	sharp = true
	placards = ["BATTERY", "CONVERTER", "ENGINE START", "PARKING BRAKE", "RDI RADAR", "RADAR RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3}
	urgent = ["PANNE", "FEU SEC", "FEU PC", "CM D2M"]
	rocker_reach = 14
	paints = MADE
	edge_light = Color("ff7450") # Its letters are lit red.
	floodlight = Color(1.1, 1.5, 1.35)
	tubes = ["Screen VTB"]
	bulbs = ["Screen SERVAL", "Screen PANNES", "Screen TRAIN", "Screen FREQ", "Screen PCA 1", "Screen PCA 2", "Screen FLOW", "Screen PPA",
		"Screen RADIO", "Screen PCN", "Screen ILS", "Screen TACAN"]
	for title: String in ON_THE_SIDES:
		sheet_of["Screen " + title] = "sides"
	combiner = Color(.12, .22, .24, .10)
	_mount(preload("res://models/interior/mirage_front.glb"), "Panel")
	_mount(preload("res://models/interior/mirage_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/mirage_seat.glb"), "Seat")
	_mount(preload("res://models/interior/mirage_canopy.glb"), "Canopy")
	for title in ["CARD", "MACH"]:
		Craft.even_light(moving[title])
	panes["CROWN"] = moving["Pane CROWN"]
	moving.erase("Pane CROWN")
	_dim()

	var atlas := _sheet(MirageFaces.SHEET)
	var radar := _window(monitors[RADAR], "Screen VTB", _glass("VTB"), displays, Rect2(0, 0, 512, 512))
	rocker = radar.transform * Vector3(.0746, -.002, .024) # The toggle Z beside the display.
	radar.material_override.set_shader_parameter("phosphor", 1.0)
	radar.material_override.set_shader_parameter("phosphor_tint", PHOSPHOR)
	radar.material_override.set_shader_parameter("phosphor_rest", Vector3(.0016, .0022, .0032))
	_window(monitors[SERVAL], "Screen SERVAL", _glass("SERVAL"), displays, Rect2(512, 0, 512, 512)).material_override.set_shader_parameter("lens", true)
	for item in [["PCA 1", MirageFaces.PCA[0]], ["PCA 2", MirageFaces.PCA[1]], ["TAPE G", MirageFaces.TAPES[0]], ["TAPE D", MirageFaces.TAPES[1]],
			["ALTITUDE", MirageFaces.HEIGHT], ["BARO", MirageFaces.BARO], ["FREQ", MirageFaces.FREQ], ["DISTANCE", MirageFaces.DISTANCE],
			["RPM", MirageFaces.RPM], ["FLOW", MirageFaces.BURN], ["CONTENTS", MirageFaces.CONTENTS], ["PPA", MirageFaces.PPA],
			["PANNES", MirageFaces.PANNES], ["TRAIN", MirageFaces.TRAIN], ["GOUVERNES", MirageFaces.GOUVERNES], ["RADIO", MirageFaces.RADIO],
			["PCN", MirageFaces.PCN], ["ILS", MirageFaces.ILS], ["TACAN", MirageFaces.TACAN]]:
		_window(item[0].capitalize(), "Screen " + item[0], _glass(item[0]), atlas, item[1])
	# The columns of fuel stand in deep slots; they take the light of the counter above them.
	var counter: ShaderMaterial = get_node("Contents").material_override
	for title in ["Tape G", "Tape D"]:
		for place in ["sheet_middle", "sheet_right", "sheet_up"]:
			get_node(title).material_override.set_shader_parameter(place, counter.get_shader_parameter(place))
	var ball := _gyro("Attitude", "ATTITUDE", false)
	ball.set_shader_parameter("sky", Color("9fb0bd"))
	ball.set_shader_parameter("earth", Color("17191c"))
	ball.set_shader_parameter("globe", true)
	var spare := _gyro("Standby", "STANDBY", true)
	spare.set_shader_parameter("sky", Color("7ea0bb"))
	spare.set_shader_parameter("earth", Color("17191b"))
	for gyro: ShaderMaterial in [ball, spare]:
		gyro.set_shader_parameter("wings", Color("f0ece0"))
	_print_digits()
	_print_courses(ball)
	var sight := _face("CombinerHUD", MirageFaces.PLATE, MirageFaces.SIGHT.size / MirageFaces.SCALE, atlas, MirageFaces.SIGHT)
	sight.rotation.x = MirageFaces.TIP
	sight.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	sight.material_override.render_priority = 2


# The names of twelve courses on the attitude ball, printed once.
func _print_courses(ball: ShaderMaterial) -> void:
	var sheet := SubViewport.new()
	sheet.size = Vector2i(1152, 96)
	sheet.disable_3d = true
	sheet.transparent_bg = true
	sheet.gui_disable_input = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ONCE
	var names := Control.new()
	names.draw.connect(func() -> void:
		for i in 12:
			names.draw_string(faces.panel.face, Vector2(i * 96, 76), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), HORIZONTAL_ALIGNMENT_CENTER, 96, 74))
	sheet.add_child(names)
	add_child(sheet)
	ball.set_shader_parameter("courses", sheet.get_texture())


# Lamps at rest have to look dead, whatever the sun does.
func _dim() -> void:
	for bulb_list: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in bulb_list:
			bulb.metallic_specular = 0
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
			bulb.albedo_color = bulb.albedo_color.darkened(DEEP)


func _edge(side: int) -> float:
	return .1264 if side == RADAR else .0864


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1)


# No keys: a click goes on to the next page.
func _answer(_side: int, _place: Vector2) -> int:
	return 1


func controls() -> Array[Node3D]:
	var order := super()
	order[4] = moving["Switch RADAR"]
	return order


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.carried = game.runway.rolling or game.effects.trim.on_deck
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_flip("LIGHTS", down > 0, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	(picture.systems as Systems).braked = states[3]
	_turn("Switch RADAR", .9 if states[4] else -.7)
	moving["Switch RADAR"].material_overlay = _glow if pending == 4 else null
	_flip("NVG", states[7], dt)
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	var panel := faces.panel
	var jet: Systems = picture.systems
	var hunted := picture.contacts.any(func(contact) -> bool: return contact.hunting)
	var home := panel.deck_status == "APPROACH"
	var alone := jet.held > HANDS_OFF and not jet.carried
	if title.begins_with("PCA S"):
		return MirageFaces.MODES[int(title.right(1)) - 1] == (faces as MirageFaces).mode()
	if title.begins_with("PCA P"):
		var key := int(title.right(1)) - 1
		return key < picture.weapons.size() and picture.weapons[key].selected and picture.weapons[key].carried
	if title.begins_with("TANK "):
		return jet.empty(title.trim_prefix("TANK "))
	match title:
		"PANNE": return jet.grave()
		"AP PA": return alone
		"AP ALT": return alone and absf(panel.climb) < 1.5
		"AP LOC", "AP GLIDE": return home
		"CM V": return true
		"CM BR", "CM DA": return hunted
		"CM D2M": return picture.warning > 1
		"CM LL", "LL LL": return picture.flares > 0
		"LL EM": return picture.chaff > 0
		"LL IR": return picture.flares > 0 and picture.warning > 1
		"PPA MIS": return picture.reach > 0 and (faces as MirageFaces).chosen() != ""
		"PC": return jet.reheat(picture.throttle)
		"DEMAR": return jet.rpm > 1 and jet.rpm < jet.GENERATOR
		"FEU SEC", "FEU PC": return jet.burning
		"ALPHA": return true
	return false


func _lights(power: bool, illumination: float) -> void:
	(faces as MirageFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	# There are many lights here: those at rest have to look dead.
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .08
	if caution.emission_energy_multiplier < 1:
		caution.emission_energy_multiplier = .08


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	var fast := MirageFaces.read(KNOTS, panel.speed_kt)
	_point("SPEED", fast)
	_point("MACH", fast - MirageFaces.read(KNOTS, jet.mach * SONIC)) # The card brings its number under the needle.
	_point("CLIMB", MirageFaces.read(CLIMB, clampf(panel.climb * .19685, -6, 6)))
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_slide("ALPHA", Vector3(0, 0, -clampf(jet.alpha, 0, 30) * ALPHA_STEP))
	_point("LOAD", 210 + clampf(jet.load, -3, 10) * 24)
	_point("RPM", 227 + clampf(jet.rpm, 0, 108) * 2.42)
	_point("EGT", 273 + clampf(jet.ftit * .01, 0, 10.6) * 19.2)
	_point("HYDRAULIC 1", 214 + clampf(jet.hydraulic[0], 0, 320) * .352)
	_point("HYDRAULIC 2", 146 - clampf(jet.hydraulic[1], 0, 320) * .352)
	var high := panel.altitude_ft * .001
	_point("CABIN", 225 + 5.4 * clampf(high, 0, 8 + maxf(0, high - 23) * .4))
	_point("OXYGEN", -130 + 26 * 8.4)
	_steer(power)
	_clock()
	_horizons(power)


# The card, and over it the thin pointer to the next point and the broad one to the beacon.
func _steer(power: bool) -> void:
	var home := (faces as MirageFaces).station()
	var goal: Vector2 = home if picture.nav.route.is_empty() else picture.nav.route[0]
	_turn("CARD", -picture.heading)
	_turn("ROUTE", _toward(goal) if goal != Vector2.INF else 0.0)
	_turn("TACAN", _toward(home) if home != Vector2.INF else 0.0)
	_point("MODE", TO_BEACON if picture.nav.route.is_empty() else TO_ROUTE)
	moving["FLAG"].visible = not power or home == Vector2.INF


func _slide(title: String, way: Vector3) -> void:
	moving[title].transform = _rest[title].translated_local(way)


# Bearing of a point on the ground from the nose, clockwise.
func _toward(point: Vector2) -> float:
	var line := point - Vector2(picture.position.x, picture.position.z)
	return atan2(line.x, -line.y) - picture.heading
