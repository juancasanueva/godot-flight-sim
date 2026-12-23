extends "res://flight/cockpit/f15.gd"
## F-15E pilot station: the up-front controller between two green displays, a colour display
## below it, and the round canopy bow with its three mirrors.
const LOOK_DOWN := .13
const READING := Vector2(36, -.42) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.214, -.284) # Middle of the right display.
const MIRRORS := Vector3(.3473, .0562, -.5775) # Of the right one, on the shoulder of the bow.
const StrikeFaces := preload("res://flight/cockpit/strike_faces.gd")
const StrikePage := preload("res://flight/cockpit/strike_page.gd")
const CENTRE := 2 # The colour display, low in the middle.
const ROWS := [153, 172, 191, 210, 229, 248] # Lines of the up-front controller, in mm below the eye.
const KNOTS := [[0, 0], [100, 60], [150, 105], [200, 150], [300, 205], [400, 245], [500, 275], [600, 300], [700, 322], [800, 342]]


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, StrikeFaces.new(), Displays.new(Picture.new(Systems.new()), StrikePage,
		[StrikePage.ADI, StrikePage.HSI, StrikePage.TSD]))
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	engines = 2
	edge = .144
	mirror = Vector2(.050, .188)
	crown = Vector3(0, .224, -.599)
	bend = Vector2(.430, .430)
	slope = .637
	placards = ["EMERGENCY GENERATOR", "UP-FRONT CONTROLLER", "JET FUEL STARTER", "BRAKE HOLD", "RADAR", "MAP RANGE", "STORM FLOOD", "NIGHT VISION"]
	levers = {"BATT": 0, "START": 2, "BRAKE": 3}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE", "SAM", "LOW ALT"]
	rocker = Vector3(.040, -.377, -.722)
	rocker_reach = 8 # The keys beside it have work of their own.
	_mount(preload("res://models/interior/strike_front.glb"), "Panel")
	_mount(preload("res://models/interior/strike_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/strike_seat.glb"), "Seat")
	_mount(preload("res://models/interior/strike_canopy.glb"), "Canopy")
	for bulb: StandardMaterial3D in lamps["SHOOT"]:
		bulb.albedo_color = bulb.albedo_color.darkened(.6) # Large and close: at rest they must not look lit.
	for coating in coatings:
		coating.set_shader_parameter("brow", Vector3(.115, .11, .6))
		coating.set_shader_parameter("keypad", 0.0)
		coating.set_shader_parameter("ambient", Vector3(.46, .47, .50))

	var atlas := _sheet(Vector2i(1536, 1024))
	for side in 3:
		var at := Vector3(MONITORS.x * (side * 2 - 1), MONITORS.y, -.7255)
		if side == CENTRE:
			at = Vector3(0, -.456, -.7275)
		var glass: ShaderMaterial = _face(monitors[side], at, Vector2.ONE * _edge(side), displays, Rect2(512 * side, 0, 512, 512)).material_override
		var screen: StrikePage = displays.screens[side]
		screen.mono = side != CENTRE
		screen.advises = side == Displays.RIGHT
		screen.mirror = atlas.get_texture()
		screen.mirror_region = StrikeFaces.PANE
		glass.set_shader_parameter("phosphor", float(screen.mono))
	for i in ROWS.size():
		_face("Upfront %d" % i, Vector3(0, -ROWS[i] * .001, -.7013), Vector2(.143, .0118), atlas, StrikeFaces.line_of(i))
	_face("Engines", Vector3(.200, -.462, -.7322), Vector2(.096, .076), atlas, StrikeFaces.ENGINE)
	_face("Fuel", Vector3(.298, -.477, -.7302), Vector2(.058, .023), atlas, StrikeFaces.COUNTERS)
	_face("Height", Vector3(-.152, -.4174, -.7325), Vector2(.022, .0074), atlas, StrikeFaces.HEIGHT)
	_face("Baro", Vector3(-.152, -.4346, -.7325), Vector2(.014, .0052), atlas, StrikeFaces.BARO)
	_window("Cautions", "Screen CAUTION", Vector2(.058, .104), atlas, StrikeFaces.CAUTIONS)
	_ball("Standby", Vector3(-.204, -.424, -.7325), .044, true)
	_print_digits()
	var hud := _face("CombinerHUD", StrikeFaces.GLASS, StrikeFaces.PANE.size / StrikeFaces.SCALE, atlas, StrikeFaces.PANE)
	hud.rotation.x = StrikeFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


func _edge(side: int) -> float:
	return .120 if side == CENTRE else edge


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-.19, -.21, 1.38, 1.42)


func _answer(side: int, place: Vector2) -> int:
	var screen: StrikePage = displays.screens[side]
	var page := screen.answer(place)
	return RANGE_KEY if page == StrikePage.RANGE_KEY else page - screen.page


func _fragile() -> Array:
	return monitors + ["Engines"]


func _lit(title: String) -> bool:
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	match title:
		"GO": return picture.systems.condition >= 1
		"EMIS LMT": return not picture.nav.radar
		"INST": return not fighting and picture.gear
		"NAV": return not fighting and not picture.gear
		"LASER ARMED": return fighting and picture.weapon.begins_with("AGM")
		"SHOOT": return picture.target != null and (not picture.shoot or fposmod(picture.now, .5) < .34) # LOCK is steady.
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as StrikeFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)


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
