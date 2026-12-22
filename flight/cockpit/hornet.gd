extends "res://flight/cockpit/station.gd"
## F/A-18F pilot station: three displays with keys all around, a touchscreen under the
## head-up display, and an engine display instead of gauges.
const LOOK_DOWN := .10
const READING := Vector2(36, -.42) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.187, -.273) # Middle of the right display.
const MIRRORS := Vector3(.389, -.052, -.5610) # Of the right one, down the side of the bow.
const HornetFaces := preload("res://flight/cockpit/hornet_faces.gd")
const HornetPage := preload("res://flight/cockpit/hornet_page.gd")
const Systems := preload("res://flight/cockpit/hornet_systems.gd")
const CENTRE := 2 # The third display, low in the middle.

var hook := 0.0 # Travel, 1 when down.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, HornetFaces.new(), Displays.new(Picture.new(Systems.new()), HornetPage,
		[HornetPage.STORES, HornetPage.RDR, HornetPage.HSI]))
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	engines = 2
	edge = .127
	mirror = Vector2(.060, .192)
	crown = Vector3(0, .230, -.5980)
	placards = ["BATTERY", "DISPLAYS", "ENGINE CRANK", "PARKING BRAKE", "RADAR", "MAP SCALE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "START": 2, "BRAKE": 3}
	urgent = ["FIRE L", "FIRE R", "MISSILE", "SHOOT"]
	rocker = Vector3(-.024, -.395, -.722)
	_mount(preload("res://models/interior/hornet_front.glb"), "Panel")
	_mount(preload("res://models/interior/hornet_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/hornet_seat.glb"), "Seat")
	_mount(preload("res://models/interior/hornet_canopy.glb"), "Canopy")
	for coating in coatings:
		coating.set_shader_parameter("brow", Vector3(.115, .11, .6))
		coating.set_shader_parameter("keypad", 0.0)
		coating.set_shader_parameter("ambient", Vector3(.46, .47, .50))

	for side in 3:
		var at := Vector3(MONITORS.x * (side * 2 - 1), MONITORS.y, -.7285)
		if side == CENTRE:
			at = Vector3(0, -.483, -.7305)
		_face(monitors[side], at, Vector2.ONE * _edge(side), displays, Rect2(512 * side, 0, 512, 512))
	var atlas := _sheet(Vector2i(1536, 1024))
	_face("Touchscreen", Vector3(.009, -.220, -.7305), Vector2(.134, .104), atlas, HornetFaces.TOUCH)
	_face("Engines", Vector3(-.187, -.460, -.7325), Vector2(.115, .089), atlas, HornetFaces.ENGINE)
	_face("Threats", Vector3(.252, -.442, -.7350), Vector2.ONE * .062, atlas, HornetFaces.SCOPE_FACE, true)
	_face("Height", Vector3(.208, -.513, -.7355), Vector2(.024, .009), atlas, HornetFaces.HEIGHT)
	_face("Baro", Vector3(.208, -.531, -.7355), Vector2(.017, .006), atlas, HornetFaces.BARO)
	_window("Cautions", "Screen CAUTION", Vector2(.074, .052), atlas, HornetFaces.CAUTIONS)
	_ball("Standby", Vector3(.159, -.442, -.7345), .058, true)
	_print_digits()
	var hud := _face("CombinerHUD", HornetFaces.GLASS, HornetFaces.COMBINER.size / HornetFaces.SCALE, atlas, HornetFaces.COMBINER)
	hud.rotation.x = HornetFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


func _edge(side: int) -> float:
	return .155 if side == CENTRE else edge


func controls() -> Array[Node3D]:
	var order := super()
	order[1] = moving["Switch DDI"]
	order[4] = moving["Switch RADAR"]
	return order


# The keys all around a display belong to it.
func _reach() -> Rect2:
	return Rect2(-.17, -.17, 1.34, 1.34)


func _answer(side: int, place: Vector2) -> int:
	var screen: Page = displays.screens[side]
	return (screen as HornetPage).answer(place) - screen.page


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	# HALF for the runway and the catapult, FULL for the approach.
	var wanted := 0.0 if not down else (30.0 if faces.panel.clearance_ft < 30 else 40.0)
	var share := dt * 9 if dt > 0 else 60.0
	jet.flaps = move_toward(jet.flaps, wanted, share)
	var trap: bool = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	hook = move_toward(hook, float(trap), dt / 1.6 if dt > 0 else 1.0)
	jet.wheels = wheels
	jet.hook = trap
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_pull("Handle HOOK", .34 if trap else -.34, dt)
	_tip("FLAP", -.3 if wanted < 5 else (0.0 if wanted < 35 else .3), dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_turn("Switch DDI", .9 if states[1] else -.9)
	_turn("Switch RADAR", .8 if states[4] else -.8)
	for index in [1, 4]:
		moving["Switch DDI" if index == 1 else "Switch RADAR"].material_overlay = _glow if pending == index else null
	_flip("ARM", picture.nav.armed, dt)
	_flip("DISPENSER", states[1], dt)


func _fragile() -> Array:
	return monitors + ["Touchscreen", "Engines"]


func _lit(title: String) -> bool:
	var jet: Systems = picture.systems
	var threat := picture.warning
	var deck: String = faces.panel.deck_status
	match title:
		"GO": return jet.condition >= 1
		"NO GO": return jet.condition < 1
		"SPD BRK": return picture.throttle < .15 and picture.speed > 115 and not picture.gear
		"LAUNCH": return deck in ["CATAPULT", "LAUNCH"]
		"XMIT", "JAM ON": return threat > 0
		"STBY", "REC": return threat == 0
		"DCOY ON", "DPLY": return threat > 1
		"MISSILE": return threat > 1
		"AI": return picture.contacts.any(func(contact) -> bool: return contact.hunting)
		"READY": return jet.burning
		"A/A": return picture.nav.armed and picture.weapon != "" and not picture.weapon.begins_with("AGM")
		"A/G": return picture.nav.armed and picture.weapon.begins_with("AGM")
		"NOSE", "LEFT", "RIGHT": return wheels >= 1
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
		"HALF": return absf(jet.flaps - 30) < 1
		"FULL": return absf(jet.flaps - 40) < 1
		"FLAPS": return jet.flaps > 1 and absf(jet.flaps - 30) >= 1 and absf(jet.flaps - 40) >= 1
		"HOOK": return hook > 0 and hook < 1
		"LOCK": return picture.target != null
		"SHOOT", "STROBE": return picture.shoot
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	var sheet := faces as HornetFaces
	var jet: Systems = picture.systems
	sheet.testing = power and displays.screens[0].awake < LAMP_TEST
	sheet.notes = {"CK SEAT": jet.parked, "APU ACC": jet.parked and jet.apu < 5 and jet.core[1] < 40}
	super(power, illumination)
	# The indexer beside the head-up display only works on an approach.
	if not sheet.testing and not (picture.gear and faces.panel.clearance_ft > 30):
		for bulb in _indexer:
			bulb.emission_energy_multiplier = .2


# --- Dials: degrees clockwise from the top, as printed by hornet_front.py ---------------

## The slow end of the airspeed dial is stretched.
static func speed_angle(knots: float) -> float:
	return knots * .36 if knots < 100 else (36 + (knots - 100) * .54 if knots < 400 else 198 + (minf(knots, 820) - 400) * .35)


## `rate` in thousands of feet per minute; level is at nine o'clock.
static func climb_angle(rate: float) -> float:
	return 270 + clampf(rate, -6.2, 6.2) * 27.5


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	_point("SPEED", speed_angle(panel.speed_kt))
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("CLIMB", climb_angle(panel.climb * .19685))
	_point("BRAKE PRESSURE", -120 + 3 * 60)
	for i in 2:
		_point("HYD " + "LR"[i], 215 + jet.hydraulic[i] * .058)
	# The cabin holds the pressure of 8000 feet from there up to 23000.
	var height := maxf(0, panel.altitude_ft * .001)
	_point("CABIN", 210 + 6 * (height if height < 8 else (8.0 if height < 23 else 8 + (height - 23) * .45)))
	_turn("COMPASS", -picture.heading)
	_clock()
	_horizons(power)
