extends "res://flight/cockpit/crafted_station.gd"
## Su-15TM pilot station: a black panel of round dials between turquoise walls, the radar scope deep
## in its rubber hood, a sight that hangs from the crown of a round bow with a mirror before it,
## an oval windscreen, and thirty small windows with the words of the jet.
const LOOK_DOWN := .06 # Shows the mirror on the crown.
const READING := Vector2(54, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.30)
const Systems := preload("res://flight/cockpit/flagon_systems.gd")
const FlagonFaces := preload("res://flight/cockpit/flagon_faces.gd")
const Scope := preload("res://flight/cockpit/flagon_page.gd")
const Tubes := preload("res://flight/cockpit/fulcrum_displays.gd")
const Aim := preload("res://flight/gunnery/sight.gd")

# --- Printed scales: the reading, and degrees clockwise from the top. As in flagon_front.py. ---
const KMH := [[0, 0], [200, 25], [300, 50], [400, 80], [600, 107], [800, 134], [1000, 162], [1200, 192], [1400, 222], [1600, 247], [1800, 272],
	[2000, 296], [2200, 322], [2500, 360]]
const MACH := [[.4, 211], [.6, 247], [.8, 273], [1, 297], [1.2, 321], [1.4, 350], [1.6, 375], [1.8, 402], [2, 430], [2.2, 462], [2.5, 513]]
const CLIMB := [[-200, 130], [-100, 160], [-50, 190], [-20, 218], [0, 270], [20, 322], [50, 350], [100, 380], [200, 410]]
const RADAR := [[0, 244], [20, 278], [40, 306], [60, 340], [80, 362], [100, 384], [200, 423], [300, 450], [400, 468], [500, 480], [600, 490]]
const DANGER := 60.0 # Metres at which МАЛАЯ ВЫСОТА comes on; the bug of the radio altimeter stands there.
const HANDS_OFF := 1.2 # Seconds without a hand on the stick before the autopilot holds the jet.
const ZONE := 2.5 # Degrees of its knob for each degree of the antenna.
const CHOICES := {"": 42.0, "GUN": 118.0} # The knob РОД ВООР; missiles stand at УРВ.
const MISSILES := 80.0
const GROUND := 118.0
const PHOSPHOR := Vector3(.20, 1.0, .34)
const PALE := Color("85877f") # The small windows at rest.
const SUNLIT := .35 # Windows brighter than this are white glass behind dark words.
const DEEP := .72 # How much darker coloured lamps are at rest.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cockpit enamel", "Side panels", "Olive drab", "Valve", "Cadmium", "Guards", "Rescue", "Yellow tags", "Vermilion", "Vermilion wheels",
		"Orange band", "Worn enamel", "Unit frame", "Black enamel", "Scuffs", "Cast magnesium", "Primer", "Inner wall", "Navy enamel"],
	"casting": ["Bow enamel", "Anodized sill", "Phosphate", "Seat castings", "Floor", "Seat frame"],
	"black": ["Powder coat", "Parkerized", "Turned bezel", "Bakelite", "Console", "Legend caps"],
	"moulded": ["Instrument rubber", "Rubber", "Shroud", "Glare shield"],
	"hide": ["Padding", "Leather", "Head pads"],
	"cloth": ["Braided sleeve", "Cork grip", "Trim", "Canvas seal", "Boot cloth"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Scale", "Stencils", "Scale red", "Instrument dial", "Engraving", "Knobs", "Ivory grips", "Print on lights", "Phosphor",
		"Lamp glass", "Lens", "White keys", "Unlit red", "Scale blue", "Arc green"],
}

var _white := {} # Names of the windows with white glass.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FlagonFaces.new(), Tubes.new(Picture.new(Systems.new()), [Scope], [Rect2(0, 0, 512, 512)], Vector2i(512, 512)), "flagon")
	monitors = ["RadarScope"]
	engines = 2
	sharp = true
	placards = ["BATTERY", "CONVERTER", "ENGINE START", "PARKING BRAKE", "TAIFUN RADAR", "RADAR RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	urgent = ["FIRE L", "FIRE R", "SPO FL", "SPO FR", "SPO RL", "SPO RR"]
	rocker_reach = 14
	paints = MADE
	edge_light = Color("ff6a4a") # Red lamps stand around every dial.
	floodlight = Color(1.35, .62, .42)
	tubes = ["Screen SCOPE"]
	sheet_of = {"Screen RADIO": "sides", "Screen NAVSET": "sides"}
	combiner = Color(.16, .20, .20, .10)
	_mount(preload("res://models/interior/flagon_front.glb"), "Panel")
	_mount(preload("res://models/interior/flagon_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/flagon_seat.glb"), "Seat")
	_mount(preload("res://models/interior/flagon_canopy.glb"), "Canopy")
	Craft.even_light(moving["CARD"])
	panes["CROWN"] = moving["Pane CROWN"]
	moving.erase("Pane CROWN")
	rocker = moving["Switch RANGE"].position
	_dim()

	var atlas := _sheet(FlagonFaces.SHEET)
	var scope: ShaderMaterial = _window(monitors[0], "Screen SCOPE", _glass("SCOPE"), displays, Rect2(0, 0, 512, 512)).material_override
	scope.set_shader_parameter("phosphor", 1.0)
	scope.set_shader_parameter("phosphor_tint", PHOSPHOR)
	scope.set_shader_parameter("phosphor_rest", Vector3(.0014, .0026, .0018))
	for item in [["ATTITUDE", FlagonFaces.ATTITUDE], ["FUEL", FlagonFaces.FUEL], ["BREATH", FlagonFaces.BREATH], ["DISTANCE", FlagonFaces.DISTANCE],
			["RADIO", FlagonFaces.RADIO], ["NAVSET", FlagonFaces.NAVSET]]:
		_window(item[0].capitalize(), "Screen " + item[0], _glass(item[0]), atlas, item[1])
	var sight := _face("CombinerHUD", FlagonFaces.PLATE, FlagonFaces.SIGHT.size / FlagonFaces.FINE, atlas, FlagonFaces.SIGHT)
	sight.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	sight.material_override.render_priority = 2


# Lamps at rest have to look dead, whatever the sun does.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0
			if bulb.albedo_color.v > SUNLIT and bulb.albedo_color.s < .2:
				_white[title] = true
			else:
				bulb.albedo_color = bulb.albedo_color.darkened(DEEP)
	caution.metallic_specular = 0


func _edge(_side: int) -> float:
	return .1004


func _tall(_side: int) -> float:
	return .0964


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1)


# No keys: a click goes on to the next page.
func _answer(_side: int, _place: Vector2) -> int:
	return 1


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, jet.FLAPS * down, dt * 9 if dt > 0 else jet.FLAPS)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.carried = game.runway.rolling or game.effects.trim.on_deck
	jet.brakes = game.plane.braking # As pose() of trim.gd opens them.
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_aim(game) # With the weapon that is selected now.


# The ring of the sight lies where the bullets of half a second ago are now, seen from the seat.
func _aim(game: Node) -> void:
	var plane: RefCounted = game.plane
	var sight: Aim = game.cannon.sight
	var lead := Vector3.FORWARD
	if picture.nav.armed and picture.weapon == "GUN":
		if not sight.samples.is_empty():
			var bullets: Vector3 = sight.place(game.cannon.rounds.elapsed, Aim.PIPPER_AGE)
			lead = (plane.attitude().transposed() * (bullets - plane.position)).normalized()
	elif FlagonFaces.depression(picture):
		lead = lead.rotated(Vector3.RIGHT, -FlagonFaces.depression(picture) * .001)
	(faces as FlagonFaces).lead = lead


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	(picture.systems as Systems).braked = states[3]
	_tip("RANGE", clampf(remap(picture.nav.km, 5, 40, .30, -.30), -.30, .30), dt)
	_point("Switch WEAPON", CHOICES.get(picture.weapon if picture.nav.armed else "", GROUND if picture.strikes else MISSILES))
	_point("Switch ZONE", clampf(rad_to_deg(picture.target.bearing), -30, 30) * ZONE if picture.target else 0.0)


func _fragile() -> Array:
	return monitors + ["CombinerHUD"]


func _lit(title: String) -> bool:
	var panel := faces.panel
	var jet: Systems = picture.systems
	var sheet := faces as FlagonFaces
	var nav := picture.nav
	var ready := nav.armed and picture.weapon != ""
	var goal := FlagonFaces.Sight.Page.goal(picture)
	if title.begins_with("SPO "):
		return sheet.hunters().any(func(contact) -> bool: return FlagonFaces.quarter(contact.bearing) == title)
	if title.begins_with("TANK "):
		return jet.empty(title.trim_prefix("TANK "))
	if title.begins_with("STORE "):
		return _hangs(int(title.trim_prefix("STORE ")))
	if title.begins_with("ENGINE "):
		return jet.core[0 if title.ends_with("L") else 1] > jet.RUNNING
	if title.begins_with("AB "):
		return jet.reheat(picture.throttle, 0 if title.ends_with("L") else 1)
	match title:
		"RAMPS": return jet.wedge() > 12
		"AIRBRAKE": return jet.brakes
		"BRAKED": return jet.braked
		"AUTOPILOT": return jet.idle_stick > HANDS_OFF and not jet.carried
		"TRIM": return absf(jet.alpha - jet.lift) < 1.5 or jet.carried
		"COURSE": return goal != Vector2.INF and absf(FlagonFaces.Sight.steer(picture).x) < 3
		"LOW": return panel.clearance_ft * .3048 < DANGER and not jet.carried
		"MARKER": return picture.gear and goal != Vector2.INF and absf(FlagonFaces.Sight.Page.way_to(picture, goal).y - 4000) < 260
		"SET": return nav.radar
		"EMIT": return nav.radar and not jet.parked
		"SEARCH": return nav.radar and picture.target == null
		"CAPTURE", "LOCK": return nav.radar and picture.target != null
		"ILLUMINATE": return picture.shot != null and picture.target != null
		"IFF": return nav.radar and picture.target == null and fposmod(picture.now, 2.4) < .3
		"RECEIVER": return picture.warning > 0
		"MISSILE": return picture.warning > 1 and fposmod(picture.now, .4) < .24
		"PPU": return ready and picture.weapon == "GUN"
		"URVV": return ready and picture.weapon.begins_with("AIM") and picture.target != null
		"GEAR UP", "FLAPS UP": return (jet.wheels if title == "GEAR UP" else jet.flaps) <= 0
		"GEAR MOVES": return jet.wheels > 0 and jet.wheels < 1
		"EXTEND": return jet.wheels < 1 and picture.indicated < 95 and panel.clearance_ft < 1300 and not jet.carried
		"NOSE WHEEL": return jet.carried and picture.speed < 30
		"BLC": return jet.flaps > 1 and jet.rpm > 70
		"FLAPS 15", "FLAPS HALF": return jet.flaps >= 1 and jet.flaps < jet.FLAPS
		"FLAPS DOWN": return jet.flaps >= jet.FLAPS
		"PUMP 1", "PUMP 2", "PUMP 3": return not jet.empty(title.right(1))
		"STARTING": return jet.apu > 5
		"CONVERTER": return true
	return super(title)


# Whether something still hangs at one of the six pylons: long missiles outside, short ones at the
# next, and the gun pods below the belly.
func _hangs(place: int) -> bool:
	var kind: String = ["AIM-120", "AIM-9X", "GUN", "GUN", "AIM-9X", "AIM-120"][place - 1]
	for item in picture.weapons:
		if item.name == kind:
			return item.carried and (item.count < 0 or item.count > (0 if place < 4 else 1))
	return false


func _lights(power: bool, illumination: float) -> void:
	(faces as FlagonFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	# There are many lights here: those at rest have to look dead.
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			var burns := bulb.emission_energy_multiplier > 1
			if title in _white: # White glass has to turn its own colour, or daylight washes the glow out.
				bulb.albedo_color = bulb.emission.darkened(.35) if burns else PALE
				bulb.emission_energy_multiplier = 3.0 if burns else 0.0
			elif not burns:
				bulb.emission_energy_multiplier = .06
	if caution.emission_energy_multiplier < 1:
		caution.emission_energy_multiplier = .08


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	var kmh := picture.indicated * 3.6
	var high := maxf(picture.position.y, 0)
	_point("SPEED", FlagonFaces.read(KMH, clampf(kmh, 0, 2500)))
	_point("MACH", FlagonFaces.read(MACH, clampf(jet.mach, .4, 2.5)))
	_point("ALTITUDE", fposmod(high, 1000) * .36)
	_point("KILOMETRES", clampf(high * .001, 0, 30) * 12)
	_point("CLIMB", FlagonFaces.read(CLIMB, clampf(panel.climb, -200, 200)))
	_point("TURN", clampf(rad_to_deg(9.81 * tan(clampf(panel.bank, -1.2, 1.2)) / maxf(picture.speed, 60)) * 5, -44, 44) if power else 0.0)
	_turn("BANK", -panel.bank if power else .5)
	for title in ["SLIP", "BALL"]:
		_point(title, clampf(picture.slip * 20, -9, 9))
	_point("RADIO", FlagonFaces.read(RADAR, clampf(panel.clearance_ft * .3048, 0, 600)) if power else 232.0)
	_point("BUG", FlagonFaces.read(RADAR, DANGER))
	_point("LOAD", clampf(jet.load, -3, 10) * 23.2)
	_point("PEAK", 6.2 * 23.2)
	_point("BUS", 245 + (28.0 if power else 0.0) * 6.2)
	for i in 2:
		var side: String = " " + "LR"[i]
		_point("LOW" + side, 35 + clampf(jet.fan[i], 0, 110) * 3.23)
		_point("HIGH" + side, 35 + clampf(jet.core[i], 0, 110) * 3.23)
		_point("HEAT" + side, (186 - (clampf(jet.egt[i] * .01, 3, 9) - 3) * 37.3) * (1 if i == 0 else -1))
		_short("FUEL" + side, i, .8 + 7.4 * smoothstep(30, 100, jet.core[i]), 10)
		_short("OIL" + side, i, jet.squeezed(jet.pressure[i]), 8)
		_short("HYDRAULIC %d" % (i + 1), i, jet.squeezed(jet.hydraulic[i]) * .01, 3)
		_short("BRAKE" + side, i, jet.BRAKING if jet.braked else 0.0, 24)
		_short("AIR %d" % (i + 1), i, 1.5, 2)
	_point("PRESSURE", 270 + minf(clampf(high * .001 - 2, 0, 12) * .045, .3) * 300)
	_point("AMPS", -110 + (150.0 if power else 0.0) * .55)
	_point("VOLTS", -120 + (28.0 if power else 0.0) * 8)
	_point("OXYGEN", -164 + 14.2 * 15) # In the bottles, of twenty.
	_point("FLOW", 292 + clampf(high * .001, 0, 11) / 11 * 136 * .8)
	_steer()
	_clock()


# The two needles of a double gauge turn about opposite corners of their dial.
func _short(title: String, side: int, value: float, most: float) -> void:
	var share := clampf(value / most, 0, 1) * 90
	_point(title, 180 - share if side == 0 else 270 + share)


# The card, the thin pointer to the next point and the broad one to the airfield.
func _steer() -> void:
	_turn("CARD", -picture.heading)
	var home := FlagonFaces.Sight.Page.goal(picture)
	_turn("ROUTE", _toward(home) if home != Vector2.INF else 0.0)
	var field := Vector2.INF
	for strip in picture.nav.runways():
		var middle: Vector2 = (strip[0] + strip[1]) * .5
		var own := Vector2(picture.position.x, picture.position.z)
		if field == Vector2.INF or middle.distance_to(own) < field.distance_to(own):
			field = middle
	_turn("FIELD", _toward(field) if field != Vector2.INF else 0.0)


# Bearing of a point on the ground from the nose, clockwise.
func _toward(point: Vector2) -> float:
	var line := point - Vector2(picture.position.x, picture.position.z)
	return atan2(line.x, -line.y) - picture.heading
