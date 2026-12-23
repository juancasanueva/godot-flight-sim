extends "res://flight/cockpit/station.gd"
## F-15E pilot station: the up-front controller between two green displays, a colour display
## below it, and the round canopy bow with its three mirrors.
const LOOK_DOWN := .13
const READING := Vector2(36, -.42) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.214, -.284) # Middle of the right display.
const MIRRORS := Vector3(.3473, .0562, -.5775) # Of the right one, on the shoulder of the bow.
const StrikeFaces := preload("res://flight/cockpit/strike_faces.gd")
const StrikePage := preload("res://flight/cockpit/strike_page.gd")
const Systems := preload("res://flight/cockpit/strike_systems.gd")
const CENTRE := 2 # The colour display, low in the middle.
const ROWS := [153, 172, 191, 210, 229, 248] # Lines of the up-front controller, in mm below the eye.
const FLAPS := 30.0 # Degrees when down.
const PULL := .018 # Metres that the starter handle comes out.
const KNOTS := [[0, 0], [100, 60], [150, 105], [200, 150], [300, 205], [400, 245], [500, 275], [600, 300], [700, 322], [800, 342]]

var _drawn := 0.0 # How far the starter handle is out.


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


func controls() -> Array[Node3D]:
	var order := super()
	order[1] = moving["Switch UFC"]
	order[4] = moving["Switch RADAR"]
	return order


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-.19, -.21, 1.38, 1.42)


func _answer(side: int, place: Vector2) -> int:
	var screen: StrikePage = displays.screens[side]
	var page := screen.answer(place)
	return RANGE_KEY if page == StrikePage.RANGE_KEY else page - screen.page


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, FLAPS * down, dt * 9 if dt > 0 else FLAPS)
	var trap: bool = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.wheels = wheels
	jet.hook = trap
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_flip("HOOK", not trap, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_turn("Switch UFC", .9 if states[1] else -.9)
	_turn("Switch RADAR", .8 if states[4] else -.8)
	for index in [1, 4]:
		moving["Switch UFC" if index == 1 else "Switch RADAR"].material_overlay = _glow if pending == index else null
	# The starter is a handle on a cable: pull it, do not tilt it.
	_drawn = lerpf(_drawn, float(states[2]), 1 - exp(-dt * 12) if dt > 0 else 1.0)
	moving["Switch START"].transform = _rest["Switch START"] * Transform3D(Basis.IDENTITY, Vector3(0, PULL * _drawn, 0))
	_flip("ARM", picture.nav.armed, dt)


func _fragile() -> Array:
	return monitors + ["Engines"]


func _lit(title: String) -> bool:
	var jet: Systems = picture.systems
	var ground := picture.weapon.begins_with("AGM")
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	match title:
		"GO": return jet.condition >= 1
		"EMIS LMT": return not picture.nav.radar
		"LOW ALT": return jet.lit("MINIMUM")
		"SAM": return picture.warning > 1
		"AI": return picture.contacts.any(func(contact) -> bool: return contact.hunting)
		"CAN UNLKD": return jet.parked and jet.core[1] < 40
		"A/A": return fighting and not ground
		"A/G": return fighting and ground
		"INST": return not fighting and picture.gear
		"NAV": return not fighting and not picture.gear
		"LASER ARMED": return fighting and ground
		"NOSE", "LEFT", "RIGHT": return wheels >= 1
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
		"FLAP": return jet.flaps >= FLAPS
		"FLAP MOVING": return jet.flaps > 0 and jet.flaps < FLAPS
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
	# The cabin holds the pressure of 8000 feet from there up to 23000.
	var height := maxf(0, panel.altitude_ft * .001)
	_point("CABIN", 180 + 5.8 * (height if height < 8 else (8.0 if height < 23 else 8 + (height - 23) * .45)))
	_turn("COMPASS", -picture.heading)
	_clock()
	_horizons(true) # Its only ball is the standby one.
