extends "res://flight/cockpit/f15.gd"
## F-15E pilot station: the up-front controller between two green displays, a colour display
## below it, wide glass in dark arms, and the round canopy bow with its three mirrors.
const LOOK_DOWN := .2 # The panel is deep, and the horizon stands high on the glass.
const READING := Vector2(40, -.55) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.212, -.352) # Middle of the right display.
const MIRRORS := Vector3(.3462, -.0553, -.4591) # The panes of the model say the rest.
const StrikeFaces := preload("res://flight/cockpit/strike_faces.gd")
const StrikePage := preload("res://flight/cockpit/strike_page.gd")
const CENTRE := 2 # The colour display, low in the middle.
const KNOTS := [[0, 0], [100, 60], [150, 105], [200, 150], [300, 205], [400, 245], [500, 275], [600, 300], [700, 322], [800, 342]]
## What each paint of the models is made of, as in craft.gd.
const CAPS := ["SHOOT", "LOW ALT", "TF FAIL", "CAN UNLKD", "BURN L", "BURN R"] # Lights that burn all over, not just their letters.
const PHOSPHOR := Vector3(.10, 1.0, .16)
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Cadmium", "Maroon", "Khaki",
		"Olive drab", "Orange band", "Guards", "Oxygen green", "Pane edge", "Pink frame", "Primer", "Worn enamel", "Yellow tags", "Unit frame"],
	"casting": ["Anodized sill", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Compass case"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Tan grips", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Worn cushion", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Bristles", "Braided sleeve", "Dark strands"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Canopy nuts", "Brass", "Gunmetal", "Mirror backing", "Bronze rim"],
	"plain": ["Stencil", "Scale", "Stencils", "Instrument dial", "Engraving", "Knobs", "Opal", "White keys", "Channel card", "Lamp glass",
		"Camera lens", "Phosphor", "Arc green"],
}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, StrikeFaces.new(), Displays.new(Picture.new(Systems.new()), StrikePage,
		[StrikePage.ADI, StrikePage.HSI, StrikePage.TSD]), "strike")
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	engines = 2
	sharp = true
	placards = ["EMERGENCY GENERATOR", "UP-FRONT CONTROLLER", "JET FUEL STARTER", "BRAKE HOLD", "RADAR", "MAP RANGE", "STORM FLOOD", "NIGHT VISION"]
	levers = {"BATT": 0, "START": 2, "BRAKE": 3}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE", "SAM", "LOW ALT"]
	rocker = Vector3(.0402, -.4577, -.6707)
	rocker_reach = 8 # The keys beside it have work of their own.
	paints = MADE
	floodlight = Color(.82, .98, 1.0)
	edge_light = Color("b4ffd2")
	tubes = ["Screen LEFT", "Screen RIGHT", "Screen CENTRE", "Screen ENGINES", "Screen ROW0", "Screen ROW1", "Screen ROW2", "Screen ROW3",
		"Screen ROW4", "Screen ROW5"]
	bulbs = ["Screen CAUTION"]
	combiner = Color(.10, .17, .16, .09)
	_mount(preload("res://models/interior/strike_front.glb"), "Panel")
	_mount(preload("res://models/interior/strike_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/strike_seat.glb"), "Seat")
	_mount(preload("res://models/interior/strike_canopy.glb"), "Canopy")
	Craft.even_light(moving["COMPASS"])
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var atlas := _sheet(Vector2i(1536, 1024))
	for side in 3:
		var tube: String = ["LEFT", "RIGHT", "CENTRE"][side]
		var glass: ShaderMaterial = _window(monitors[side], "Screen " + tube, _glass(tube), displays, Rect2(512 * side, 0, 512, 512)).material_override
		var screen: StrikePage = displays.screens[side]
		screen.mono = side != CENTRE
		screen.advises = side == Displays.RIGHT
		screen.mirror = atlas.get_texture()
		screen.mirror_region = StrikeFaces.PANE
		glass.set_shader_parameter("phosphor", float(screen.mono))
		glass.set_shader_parameter("phosphor_tint", PHOSPHOR)
	for i in 6:
		_window("Upfront %d" % i, "Screen ROW%d" % i, _glass("ROW%d" % i), atlas, StrikeFaces.line_of(i))
	for item in [["Engines", "ENGINES", StrikeFaces.ENGINE], ["Fuel", "COUNTERS", StrikeFaces.COUNTERS], ["Height", "HEIGHT", StrikeFaces.HEIGHT],
			["Baro", "BARO", StrikeFaces.BARO], ["Cautions", "CAUTION", StrikeFaces.WARNINGS]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	_gyro("Standby", "STANDBY", true)
	_print_digits()
	var hud := _face("CombinerHUD", StrikeFaces.SPOT, StrikeFaces.PANE.size / StrikeFaces.SCALE, atlas, StrikeFaces.PANE)
	hud.rotation.x = StrikeFaces.RAKE
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .25 if title == "SHOOT" else .5)
			if title == "GEAR UNSAFE": # The clear wheel of the gear handle.
				bulb.emission = Color(.24, .012, .004)
			else:
				bulb.albedo_color = bulb.albedo_color.darkened(.8)
	caution.emission = Color.from_hsv(caution.albedo_color.h, caution.albedo_color.s, .5)
	caution.albedo_color = caution.albedo_color.darkened(.8)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("NVG", not states[7], dt) # A lever on this console, no knob.


func _edge(side: int) -> float:
	return .130 if side == CENTRE else .153


func _tall(side: int) -> float:
	return .131 if side == CENTRE else .155


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-.15, -.15, 1.3, 1.3)


func _answer(side: int, place: Vector2) -> int:
	var screen: StrikePage = displays.screens[side]
	var page := screen.answer(place)
	return RANGE_KEY if page == StrikePage.RANGE_KEY else page - screen.page


func _fragile() -> Array:
	return monitors + ["Engines"]


func _lit(title: String) -> bool:
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	match title:
		"EMIS LMT": return not picture.nav.radar
		"INST": return not fighting and picture.gear
		"NAV": return not fighting and not picture.gear
		"LASER ARMED": return fighting and picture.weapon.begins_with("AGM")
		"SHOOT": return picture.target != null and (not picture.shoot or fposmod(picture.now, .5) < .34) # LOCK is steady.
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as StrikeFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	for title: String in CAPS:
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .02


# --- Dials: degrees clockwise from the top, as printed by strike_front.py ---------------

static func speed_angle(knots: float) -> float:
	for i in range(1, KNOTS.size()):
		if knots <= KNOTS[i][0]:
			return remap(knots, KNOTS[i - 1][0], KNOTS[i][0], KNOTS[i - 1][1], KNOTS[i][1])
	return KNOTS[-1][1]


func _dials(_power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	_point("SPEED", speed_angle(panel.speed_kt))
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("ALPHA", 270 - clampf(jet.units(), 0, 45) * 7.6)
	_point("CLIMB", 270 + clampf(panel.climb * .19685, -6.2, 6.2) * 27.5)
	_point("HYD UTIL", 130 + jet.utility * .06)
	for i in 2:
		_point("HYD PC%d" % (i + 1), 130 + jet.hydraulic[i] * .06)
	_point("FUEL", 240 + jet.internal() * .017142857)
	# Full stick authority when slow, less as the jet gets fast.
	_point("PITCH RATIO", 270 + 225 * clampf(1.1 - jet.mach * .7, .3, 1))
	_cabin()
	_turn("COMPASS", -picture.heading)
	_clock()
	_horizons(true) # Its only ball is the standby one.
