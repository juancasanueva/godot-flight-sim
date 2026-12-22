extends "res://flight/cockpit/station.gd"
## A-10C pilot station: two colour displays, twin engine gauges and no radar.
const LOOK_DOWN := .11 # The panel is taller than the F-16's.
const READING := Vector2(37, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.249, -.336) # Middle of the right display.
const MIRRORS := Vector3(.315, .150, -.576) # Of the right one, under the canopy bow.
const WarthogFaces := preload("res://flight/cockpit/warthog_faces.gd")
const WarthogPage := preload("res://flight/cockpit/warthog_page.gd")
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const Stores := preload("res://flight/airframe/warthog_stores.gd")
const LIMIT := 450.0 # Never exceed, knots.
## Dial of the airspeed indicator: degrees at every hundred knots, and those between them.
const SPEED_AT := [0, 45, 120, 180, 250, 325]
const SPEED_SPAN := [45, 75, 60, 70, 75, 50]

var wheels := 1.0 # Travel of the landing gear, 0 up and locked.
var flaps := 0.0 # Degrees.
var parked := false
var _peak := 1.0
var _handle := 0.0
var _tilt := {}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, WarthogFaces.new(), Displays.new(Picture.new(Systems.new()), WarthogPage, [WarthogPage.DSMS, WarthogPage.TAD]))
	monitors = ["LeftDisplay", "RightDisplay"]
	engines = 2
	edge = .132
	spacing = WarthogPage.GAP
	placards = ["BATTERY POWER", "CICU + DISPLAYS", "ENGINE START", "PARKING BRAKE", "DATA LINK", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "CICU": 1, "START": 2, "BRAKE": 3, "JTRS": 4}
	urgent = ["FIRE L", "FIRE R", "FIRE APU"]
	rocker = Vector3(.061, -.129, -.693)
	_mount(preload("res://models/interior/warthog_front.glb"), "Panel")
	_mount(preload("res://models/interior/warthog_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/warthog_seat.glb"), "Seat")
	_mount(preload("res://models/interior/warthog_canopy.glb"), "Canopy")
	for coating in coatings:
		coating.set_shader_parameter("brow", Vector3(.225, 1, 0))
		coating.set_shader_parameter("keypad", 0.0)
		coating.set_shader_parameter("ambient", Vector3(.19, .19, .195))

	for side in 2:
		_face(monitors[side], Vector3(MONITORS.x * (side * 2 - 1), MONITORS.y, -.7405), Vector2.ONE * edge, displays,
			Rect2(512 * side, 0, 512, 512))
	var atlas := _sheet(Vector2i(1536, 1024))
	_face("Threats", Vector3(-.116, -.284, -.7492), Vector2.ONE * .072, atlas, WarthogFaces.SCOPE_FACE, true)
	_face("Course", Vector3(0, -.487, -.7445), Vector2.ONE * .088, atlas, WarthogFaces.COURSE, true)
	_face("Clock", Vector3(-.183, -.546, -.7474), Vector2.ONE * .049, atlas, WarthogFaces.CLOCK, true)
	_face("Whiskey", Vector3(.141, .084, -.6585), Vector2(.046, .028), atlas, WarthogFaces.WHISKEY)
	for item in [["Jammer", Vector3(-.032, -.250, -.7503), Vector2(.053, .0115), WarthogFaces.JAMMER],
			["Missiles", Vector3(-.032, -.268, -.7503), Vector2(.053, .0115), WarthogFaces.MISSILES],
			["Decoys", Vector3(.035, -.250, -.7503), Vector2(.057, .0115), WarthogFaces.DECOYS],
			["Keypad", Vector3(.030, -.128, -.6985), Vector2(.026, .0102), WarthogFaces.KEYPAD],
			["Radio", Vector3(-.113, -.466, -.7474), Vector2(.039, .0122), WarthogFaces.RADIO],
			["Miles", Vector3(-.054, -.447, -.7443), Vector2(.019, .0083), WarthogFaces.MILES],
			["Track", Vector3(.054, -.447, -.7443), Vector2(.019, .0083), WarthogFaces.TRACK],
			["Height", Vector3(.115, -.3715, -.7493), Vector2(.032, .0113), WarthogFaces.HEIGHT],
			["Baro", Vector3(.127, -.395, -.7493), Vector2(.0155, .006), WarthogFaces.BARO],
			["Total", Vector3(.381, -.5166, -.7494), Vector2(.0225, .0076), WarthogFaces.TOTAL],
			["FanL", Vector3(.240, -.451, -.7485), Vector2(.0155, .0076), WarthogFaces.FANS[0]],
			["FanR", Vector3(.303, -.451, -.7485), Vector2(.0155, .0076), WarthogFaces.FANS[1]]]:
		_face(item[0], item[1], item[2], atlas, item[3])
	_window("Cautions", "Screen CAUTION", Vector2(.124, .174), atlas, WarthogFaces.CAUTIONS)
	_window("Control", "Screen CDU", Vector2(.094, .068), atlas, WarthogFaces.CONTROL)
	_window("Signals", "Screen CMSC", Vector2(.110, .034), atlas, WarthogFaces.SIGNALS)
	_ball("Attitude", Vector3(0, -.354, -.7415), .098, false)
	_ball("Standby", Vector3(-.183, -.467, -.748), .050, true)
	_print_digits()
	var hud := _face("CombinerHUD", WarthogFaces.GLASS, WarthogFaces.COMBINER.size / WarthogFaces.SCALE, atlas, WarthogFaces.COMBINER)
	hud.rotation.x = WarthogFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	_load(game.jet)
	parked = game.panel.switches.cold
	var down := float(game.effects.gear_down)
	wheels = move_toward(wheels, down, dt / 3.5) if dt > 0 else down
	flaps = move_toward(flaps, 20 * down, dt * 5) if dt > 0 else 20 * down
	_handle = lerpf(_handle, .34 if down else -.34, 1 - exp(-dt * 9) if dt > 0 else 1.0)
	super(game, dt, spool, illumination)


# What hangs from the wings, as chosen in the loadout.
func _load(jet: Node3D) -> void:
	var found := PackedInt32Array()
	for i in Stores.KIT.parts.size():
		var pylon: Node3D = jet.get_node_or_null(Stores.KIT.parts[i])
		if not pylon:
			found.append(Stores.DEFAULT[i])
			continue
		var code := Stores.EMPTY
		if pylon.visible:
			for store in pylon.get_children():
				if store.visible:
					code = store.get_meta("store_code", Stores.EMPTY)
		found.append(code)
	picture.stations = found


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	var armed: bool = picture.nav.armed
	var watching := displays.screens.any(func(screen) -> bool: return screen.page == screen.pod_page)
	_flip("MASTER", armed, dt)
	_flip("GUN", armed and picture.weapon == "GUN", dt)
	_flip("LASER", armed and picture.weapon != "GUN", dt)
	_flip("TGP", watching and states[1], dt)
	moving["Handle GEAR"].transform = _rest["Handle GEAR"] * Transform3D(Basis(Vector3.RIGHT, _handle), Vector3.ZERO)


func _flip(title: String, on: bool, dt: float) -> void:
	_tilt[title] = lerpf(_tilt.get(title, .27), -.27 if on else .27, 1 - exp(-dt * 22) if dt > 0 else 1.0)
	var part := "Switch " + title
	moving[part].transform = _rest[part] * Transform3D(Basis(Vector3.RIGHT, _tilt[title]), Vector3.ZERO)


# The five buttons under the glass go straight to a page; the rest of it turns the page.
func _steps(side: int, key: int, under: bool) -> int:
	return key + 2 - displays.screens[side].page if under else 1


func _fragile() -> Array:
	return monitors + ["Control"]


func _lit(title: String) -> bool:
	var nav := picture.nav
	match title:
		"GUN READY": return nav.armed and picture.weapon == "GUN"
		"NOSEWHEEL STEERING": return picture.gear and picture.speed < 35 and faces.panel.clearance_ft < 30
		"CANOPY UNLOCKED": return parked and picture.systems.core[1] < 40
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
		"EGI": return true
		"STEERPT": return not nav.route.is_empty()
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	var sheet := faces as WarthogFaces
	sheet.testing = power and displays.screens[0].awake < LAMP_TEST
	sheet.notes = {"SEAT NOT ARMED": parked, "ANTI-SKID": parked}
	super(power, illumination)


# --- Dials: degrees clockwise from the top, as printed by warthog_front.py --------------

func _point(title: String, degrees: float) -> void:
	_turn(title, deg_to_rad(degrees))


static func speed_angle(knots: float) -> float:
	var i := clampi(int(knots / 100), 0, 5)
	return SPEED_AT[i] + (minf(knots, 550) - i * 100) * SPEED_SPAN[i] / 100


## `rate` in thousands of feet per minute; level is at nine o'clock.
static func climb_angle(rate: float) -> float:
	var a := minf(absf(rate), 6)
	var turn := a * 42 if a < 1 else (42 + (a - 1) * 38 if a < 2 else (80 + (a - 2) * 30 if a < 4 else 140 + (a - 4) * 17.5))
	return 270 + signf(rate) * turn


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	_point("SPEED", speed_angle(panel.speed_kt))
	_point("SPEED LIMIT", speed_angle(LIMIT))
	_point("CLIMB", climb_angle(panel.climb * .19685))
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("ALPHA", 270 - clampf(jet.alpha, 0, 30) * 8.6 if power else 270.0)
	_point("FLAPS", 90 + flaps * 3)
	for i in 2:
		var side: String = "LR"[i]
		_point("CORE " + side, jet.core[i] * 3.05)
		_point("CORE %s FINE" % side, jet.core[i] * 36)
		_point("FAN " + side, jet.fan[i] * 3.05)
		_point("ITT " + side, 215 + jet.itt[i] * .245)
		_point("ITT %s FINE" % side, jet.itt[i] * 3.6)
		_point("FLOW " + side, jet.supply[i] * .066)
		_point("OIL " + side, 215 + jet.pressure[i] * 2.9)
		_point("HYD " + side, 215 + jet.hydraulic[i] * .0725)
		_point("FUEL " + side, 180 + (jet.tanks[i] * .028 if power else 0.0) * (1 if i == 0 else -1))
	_point("APU RPM", 215 + jet.apu * 2.45)
	_point("APU TEMP", 215 + jet.apu_heat * .29)
	_turn("SLIP", clampf(picture.slip * .5, -.16, .16))
	_peak = maxf(_peak, jet.load)
	_point("G", 248 + clampf(jet.load, -4, 9) * 22.9)
	_point("G PEAK", 248 + clampf(_peak, -4, 9) * 22.9)
	_horizons(power)
	_steer(power)


# The bars across the ball lead to the steerpoint: fly toward them.
func _steer(power: bool) -> void:
	var route := picture.nav.route
	var on := power and not route.is_empty()
	moving["STEER"].visible = on
	moving["GLIDE"].visible = on
	if not on:
		return
	var line := route[0] - Vector2(picture.position.x, picture.position.z)
	var off := wrapf(atan2(line.x, -line.y) - picture.heading, -PI, PI)
	_turn("STEER", clampf(off * .8, -.33, .33))
	_turn("GLIDE", clampf(asin(clampf((picture.frame * picture.path).y, -1, 1)) * 1.2, -.33, .33))
