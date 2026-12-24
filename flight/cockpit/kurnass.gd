extends "res://flight/cockpit/crafted_station.gd"
## F-4E front cockpit: the radar scope under its hood, the gunsight over it, round dials on grey
## and black panels, the warning receiver at the right and three large mirrors in the bow.
const LOOK_DOWN := .19
const READING := Vector2(46, -.56) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.27)
const Systems := preload("res://flight/cockpit/kurnass_systems.gd")
const KurnassFaces := preload("res://flight/cockpit/kurnass_faces.gd")
const Scope := preload("res://flight/cockpit/kurnass_page.gd")
const Receiver := preload("res://flight/cockpit/kurnass_pages/receiver.gd")
const Tubes := preload("res://flight/cockpit/fulcrum_displays.gd") # Two of different kinds.
const Sight := preload("res://flight/gunnery/sight.gd")
const Rounds := preload("res://flight/gunnery/rounds.gd")
enum { SCOPE, WARNING }

# --- Printed scales: the reading, and degrees clockwise from the top -------------------------
const CLIMB := [[-6, 90], [-4, 125], [-2, 165], [-1, 202], [-.5, 240], [0, 270], [.5, 300], [1, 338], [2, 375], [4, 415], [6, 450]]
const KNOTS := [[0, 0], [80, 14], [100, 34], [120, 54], [150, 80], [200, 128], [250, 160], [300, 186], [400, 226], [500, 258], [600, 284], [700, 306], [800, 325], [850, 334], [1000, 357], [1200, 383], [1600, 425]]
const RADAR := [[0, 0], [50, 47], [100, 75], [150, 100], [200, 122], [300, 155], [500, 195], [1000, 235], [1500, 255], [2000, 270], [3000, 300], [5000, 330]]
const FLOW := [[0, 0], [1, 68], [2, 135], [3, 222], [4, 248], [6, 275], [8, 297], [10, 317], [12, 337]]
const SONIC := 661.0 # Knots at Mach 1 on the scale of the airspeed needle.
const LANE := .0105 # How far the course bar goes to each side, metres.
const PHOSPHOR := Vector3(.08, 1.0, .14)
const PALE := Color("6c6f6a") # White glass of a lamp at rest.
const GREY_LEGEND := Color("4c5650") # On the keys of the warning receiver, until they light up.
const WHITE_GLASS := ["GUN", "LO", "LI", "CTR", "RI", "RO", "SHOOT"]
const RED_GLASS := ["L FIRE", "R FIRE"]
const STORES := {"GUN": ["GUN"], "AGM-65": ["LI", "RI"]} # Station lights by weapon.
const KNOB := {"OFF": -82.0, "CAGE": -30.0, "A/G": 0.0, "A/A": 26.0} # Of the sight.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cockpit enamel", "Navy enamel", "Unit frame", "Inner wall", "Side panels", "Olive drab", "Cadmium", "Guards", "Rescue",
		"Vermilion wheels", "Orange band", "Yellow tags", "Worn enamel", "Window seal"],
	"casting": ["Bow enamel", "Anodized sill", "Phosphate", "Seat castings", "Floor"],
	"black": ["Powder coat", "Parkerized", "Console", "Turned bezel", "Bakelite", "Legend caps", "Glare shield"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Canvas seal", "Canvas piping", "Boot cloth", "Braided sleeve"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass"],
	"plain": ["Stencil", "Scale", "Stencils", "Scale blue", "Scale red", "Scale yellow", "Instrument dial", "Engraving", "Knobs", "Ivory grips",
		"White keys", "Channel card", "Lamp glass", "Phosphor", "Arc green", "Glass edge", "Print on lights"],
}
const ON_THE_SIDES := ["GEAR STATE", "SURFACES", "CAUTION", "UHF SET", "TACAN SET", "NAV SET"]

var _before := Basis.IDENTITY # Attitude of the last frame,
var _rate := Vector3.ZERO # and how fast it changes: radians per second about each axis.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, KurnassFaces.new(), Tubes.new(Picture.new(Systems.new()), [Scope, Receiver],
		[Rect2(0, 0, 512, 512), Rect2(512, 0, 512, 512)], Vector2i(1024, 512)), "kurnass")
	monitors = ["RadarScope", "WarningScope"]
	engines = 2
	sharp = true
	placards = ["GENERATORS", "INSTRUMENT POWER", "ENGINE START", "PARKING BRAKE", "APQ-120 RADAR", "RADAR RANGE", "PANEL LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3}
	urgent = ["RWR LAUNCH", "WHEELS", "PULL UP", "SHOOT"]
	rocker_reach = 16
	paints = MADE
	edge_light = Color("ff6a4a") # Its letters are lit red.
	tubes = ["Screen SCOPE", "Screen THREAT", "Screen RELEASE"]
	bulbs = ["Screen CAUTION", "Screen RANGE"]
	for title: String in ON_THE_SIDES:
		sheet_of["Screen " + title] = "sides"
	combiner = Color(.10, .24, .22, .13)
	_mount(preload("res://models/interior/kurnass_front.glb"), "Panel")
	_mount(preload("res://models/interior/kurnass_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/kurnass_seat.glb"), "Seat")
	_mount(preload("res://models/interior/kurnass_canopy.glb"), "Canopy")
	rocker = moving["Switch RANGE"].position
	for title in ["COMPASS", "CARD", "MACH"]:
		Craft.even_light(moving[title])
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var atlas := _sheet(KurnassFaces.SHEET)
	for side in 2:
		var tube: String = ["SCOPE", "THREAT"][side]
		var glass: ShaderMaterial = _window(monitors[side], "Screen " + tube, _glass(tube), displays, Rect2(512 * side, 0, 512, 512)).material_override
		glass.set_shader_parameter("phosphor", 1.0 if side == SCOPE else 0.0)
		glass.set_shader_parameter("phosphor_tint", PHOSPHOR)
		glass.set_shader_parameter("phosphor_rest", Vector3(.0012, .0022, .002))
	for item in [["FUEL", KurnassFaces.FUEL], ["CAUTION", KurnassFaces.CAUTIONS], ["GEAR STATE", KurnassFaces.GEAR],
			["SURFACES", KurnassFaces.SURFACES], ["TURN", KurnassFaces.TURN], ["ALTITUDE", KurnassFaces.HEIGHT], ["TAS", KurnassFaces.TAS],
			["MILS", KurnassFaces.MILS], ["ROUNDS", KurnassFaces.ROUNDS], ["BARO", KurnassFaces.BARO], ["MILES", KurnassFaces.MILES],
			["COURSE", KurnassFaces.COURSE], ["RELEASE", KurnassFaces.RELEASE], ["UHF SET", KurnassFaces.UHF],
			["TACAN SET", KurnassFaces.TACAN], ["NAV SET", KurnassFaces.NAV], ["RANGE", KurnassFaces.REACH]]:
		_window(item[0].capitalize(), "Screen " + item[0], _glass(item[0]), atlas, item[1])
	var ball := _gyro("Attitude", "ATTITUDE", false)
	for gyro: ShaderMaterial in [ball, _gyro("Standby", "STANDBY", true)]:
		gyro.set_shader_parameter("sky", Color("aeaca2")) # Both are grey over black.
		gyro.set_shader_parameter("earth", Color("171717"))
		gyro.set_shader_parameter("wings", Color("e8e8de"))
	_print_digits()
	var sight := _face("CombinerHUD", KurnassFaces.PLATE, KurnassFaces.SIGHT.size / KurnassFaces.SCALE, atlas, KurnassFaces.SIGHT)
	sight.rotation.x = KurnassFaces.TIP
	sight.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	sight.material_override.render_priority = 2


# Lamps at rest have to look dead, whatever the sun does.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0
			if title in WHITE_GLASS:
				bulb.albedo_color = PALE
			elif title not in RED_GLASS:
				bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
				bulb.albedo_color = GREY_LEGEND if title.begins_with("RWR ") else bulb.albedo_color.darkened(.8)
	for sign in _indexer:
		sign.metallic_specular = 0
		sign.albedo_color = sign.albedo_color.darkened(.8)
	caution.metallic_specular = 0


func _edge(side: int) -> float:
	return .115 if side == SCOPE else .077


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1) # Neither scope has keys below it.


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
	jet.flaps = move_toward(jet.flaps, jet.FLAPS * down, dt * 9 if dt > 0 else jet.FLAPS)
	jet.wheels = wheels
	jet.hook = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.brake = game.plane.throttle < .2 and game.plane.speed > 90 # As pose() of trim.gd opens it.
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	_aim(game.plane, dt)
	super(game, dt, spool, illumination)
	_pull("Handle HOOK", .4 if jet.hook else 0.0, dt)
	_pull("Handle FLAPS", .3 if down else -.3, dt)


# The sight computes its lead: the dot lies where the bullets of half a second ago are now, as
# the ring of sight.gd does.
func _aim(plane: RefCounted, dt: float) -> void:
	var now: Basis = plane.attitude()
	if dt > 0:
		var turned := (_before.transposed() * now).get_rotation_quaternion()
		# get_axis() has no unit length for so small a turn; twice the vector part is the turn itself.
		var rate := Vector3(turned.x, turned.y, turned.z) * signf(turned.w) * 2 / dt
		_rate = _rate.lerp(rate.limit_length(2), 1 - exp(-dt * 8))
	_before = now
	var lead := Vector3.FORWARD
	if KurnassFaces.mode(picture) == "A/A" and picture.weapon == "GUN":
		const AGE := Sight.PIPPER_AGE
		var turn := _rate.length()
		var fired := Basis(_rate / turn, -turn * AGE) * Vector3.FORWARD if turn > 1e-4 else Vector3.FORWARD
		var pull := _rate.cross(Vector3.FORWARD * plane.speed) + now.transposed() * (Vector3.UP * 9.81)
		lead = (fired * Rounds.MUZZLE_SPEED * AGE - pull * AGE * AGE * .5).normalized()
	elif KurnassFaces.depression(picture):
		lead = lead.rotated(Vector3.RIGHT, -KurnassFaces.depression(picture) * .001)
	(faces as KurnassFaces).lead = lead


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("RADAR", states[4], dt)
	_flip("ARM", picture.nav.armed, dt)
	moving["Switch RADAR"].material_overlay = _glow if pending == 4 else null
	_turn("Switch RANGE", KurnassFaces.RANGES.find(picture.nav.km) * .7 - 1.0)
	_point("Switch SIGHT", KNOB[KurnassFaces.mode(picture)])
	_point("Switch WEAPON", 82.0 if picture.weapon.begins_with("AGM") else 0.0)


func _lit(title: String) -> bool:
	var panel := faces.panel
	var nav := picture.nav
	var hunted := picture.contacts.any(func(contact) -> bool: return contact.hunting)
	if title.begins_with("RDR ") or title.begins_with("HEAT "):
		var round_ := title.unicode_at(title.length() - 1) - (49 if title.begins_with("RDR") else 76)
		return picture.weapon == ("AIM-120" if title.begins_with("RDR") else "AIM-9X") and _carried() > (round_ if round_ < 4 else 1)
	if title in WHITE_GLASS and title != "SHOOT":
		return title in STORES.get(picture.weapon, [])
	if title.ends_with(" ARM") and title != "HEAD ARM":
		return nav.armed and title.trim_suffix(" ARM") in STORES.get(picture.weapon, [])
	match title:
		"LOW ALT": return panel.low
		"WHEELS": return wheels < 1 and panel.speed_kt < 200 and panel.clearance_ft < 1500
		"IN RANGE": return picture.target != null and picture.target.distance < picture.reach
		"HOLD ALT": return picture.target != null and picture.target.distance > picture.reach and panel.altitude_ft > 32000 \
			and picture.target.place.y > picture.position.y + 2440
		"SHOOT": return picture.shoot
		"PULL UP": return super("SINK")
		"HEAD RADAR": return picture.weapon == "AIM-120"
		"HEAD HEAT": return picture.weapon == "AIM-9X"
		"HEAD GUN": return picture.weapon == "GUN"
		"HEAD ARM": return nav.armed
		"NAV": return not nav.route.is_empty()
		"TAC": return nav.route.is_empty()
		"TGT": return picture.target != null
		"ILS": return panel.deck_status == "APPROACH"
		"RWR POWER", "RWR SYSTEM": return true
		"RWR OPEN": return displays.screens[WARNING].page == Receiver.OPEN
		"RWR SEARCH": return picture.contacts.any(func(contact) -> bool: return contact.kind == Picture.HOSTILE and contact.speed > 0)
		"RWR ACT/PWR", "RWR H": return hunted
		"RWR LAUNCH": return picture.warning > 1
		"CL TK", "DISENGAGED", "DL", "MAN", "UHF", "VOR", "RWR ALTITUDE", "RWR TGT SEP", "RWR UNKNOWN": return false
	return super(title)


# Rounds of the selected weapon that are left.
func _carried() -> int:
	for item in picture.weapons:
		if item.selected:
			return item.count if item.count >= 0 else 99
	return 0


func _lights(power: bool, illumination: float) -> void:
	(faces as KurnassFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	# There are many lights here: those at rest have to look dead.
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			var burns := bulb.emission_energy_multiplier > 1
			if title in WHITE_GLASS:
				# White glass has to turn its own colour, or daylight washes the glow out.
				bulb.albedo_color = bulb.emission.darkened(.45) if burns else PALE
				bulb.emission_energy_multiplier = (14.0 if title == "SHOOT" else 5.0) if burns else 0.0
			elif not burns:
				bulb.emission_energy_multiplier = .08
	for sign in _indexer:
		if sign.emission_energy_multiplier < 1:
			sign.emission_energy_multiplier = .04
	if caution.emission_energy_multiplier < 1:
		caution.emission_energy_multiplier = .08


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	var fast := KurnassFaces.read(KNOTS, panel.speed_kt)
	_point("SPEED", fast)
	_point("MACH", fast - KurnassFaces.read(KNOTS, jet.mach * SONIC)) # The card brings its number under the needle.
	_point("CLIMB", KurnassFaces.read(CLIMB, clampf(panel.climb * .19685, -6, 6)))
	_point("RADALT", KurnassFaces.read(RADAR, panel.clearance_ft) if power and panel.clearance_ft < 5000 else -14.0)
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("ALPHA", 270 - 8.9 * jet.units())
	_point("LOAD", 256 + clampf(jet.load, -4, 10) * 21)
	for i in 2:
		var side: String = " " + "LR"[i]
		_point("FLOW" + side, KurnassFaces.read(FLOW, jet.supply[i] * .001))
		_point("RPM" + side, 17 + clampf(jet.core[i], 0, 110) * 2.5)
		_point("UNITS" + side, fposmod(jet.core[i], 10) * 36)
		_point("EGT" + side, 110 + clampf(jet.egt[i], 0, 1200) * .229)
		_point("TENS" + side, fposmod(jet.egt[i], 100) * 3.6)
		_point("NOZZLE" + side, 75 - clampf(jet.nozzles[i], 0, 100) * 1.5)
		_point("OIL" + side, 100 + clampf(jet.pressure[i], 0, 100) * 3.2)
		_point("HYDRAULIC" + side, 90 + clampf(jet.circuits()[i], 0, 5000) * .062)
		_point("BOOST" + side, 90 + 63 * 3.1 * smoothstep(20, 60, jet.core[i]))
	_point("PNEUMATIC", 190 + 6.4 * 30)
	_point("TRIM", 270 + clampf(jet.alpha * -4, -60, 60))
	_point("OXYGEN", 240 + 20 * 8.4)
	_point("CABIN", 125 + 5.8 * clampf(panel.altitude_ft * .001, 0, 8 + maxf(0, panel.altitude_ft * .001 - 23) * .4))
	_steer()
	_turn("COMPASS", -picture.heading)
	_clock()
	_horizons(power)


# The card with the pointers over it: the station, and the course to the next point, or to the
# nearest runway along its own line.
func _steer() -> void:
	_turn("CARD", -picture.heading)
	var home := (faces as KurnassFaces).station()
	_turn("TACAN", _toward(home) if home != Vector2.INF else 0.0)
	var course := 0.0
	var off := 0.0
	if picture.target:
		course = picture.target.bearing
	elif not picture.nav.route.is_empty():
		course = _toward(picture.nav.route[0])
	elif home != Vector2.INF:
		for strip in picture.nav.runways():
			if ((strip[0] + strip[1]) * .5).distance_to(home) < 1:
				var way := (strip[1] - strip[0]).normalized() as Vector2
				if way.dot(Vector2.UP.rotated(_toward(home) + picture.heading)) < 0:
					way = -way
				course = atan2(way.x, -way.y) - picture.heading
				off = wrapf(_toward(home) - course, -PI, PI)
	_turn("TARGET", course)
	_turn("DEVIATION", course)
	var bar: Node3D = moving["DEVIATION"]
	bar.transform = bar.transform.translated_local(Vector3(clampf(off / .18, -1, 1) * LANE, 0, 0))
	_turn("LOS", picture.target.bearing if picture.target else 0.0)


# Bearing of a point on the ground from the nose, clockwise.
func _toward(point: Vector2) -> float:
	var line := point - Vector2(picture.position.x, picture.position.z)
	return atan2(line.x, -line.y) - picture.heading
