extends "res://flight/cockpit/crafted_station.gd"
## MiG-21bis pilot station: a turquoise panel of round dials with a white stripe down its middle, the
## radar scope deep in its rubber hood, a black gunsight between two riveted wings, a keyhole
## windscreen behind the round bow, and the periscope in the roof of the hood.
const LOOK_DOWN := .04 # Shows the mirror in the roof and most of the radar scope.
const READING := Vector2(56, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.30)
const Systems := preload("res://flight/cockpit/fishbed_systems.gd")
const FishbedFaces := preload("res://flight/cockpit/fishbed_faces.gd")
const Scope := preload("res://flight/cockpit/fishbed_page.gd")
const Tubes := preload("res://flight/cockpit/fulcrum_displays.gd")
const Flagon := preload("res://flight/cockpit/flagon_faces.gd")
const Aim := preload("res://flight/gunnery/sight.gd")
const Stores := preload("res://flight/airframe/fishbed_stores.gd")

# --- Printed scales: the reading, and degrees clockwise from the top. As in fishbed_front.py. ---
const MACH := [[.6, 8], [.8, 42], [1, 70], [1.2, 95], [1.4, 121], [1.6, 149], [1.8, 180], [2, 207], [2.2, 232], [2.4, 258], [2.6, 286], [2.8, 315], [3, 344]]
const CLIMB := [[-100, 150], [-50, 182], [-20, 215], [0, 270], [20, 325], [50, 358], [100, 390]]
const RADAR := [[0, 248], [20, 275], [40, 308], [60, 338], [80, 360], [100, 380], [200, 410], [300, 432], [400, 455], [600, 478]]
const TURNS := [[0, 60], [20, 112], [40, 168], [60, 228], [80, 290], [100, 352], [110, 385]]
const HEAT := [[3, 238], [4, 262], [5, 292], [6, 338], [7, 388], [8, 441], [9, 474]] # Hundreds of degrees.
const LITRES := [[0, 205], [1, 252], [2, 305], [3, 360], [4, 412], [5, 462], [6, 512]] # Thousands.
const LOAD := [[-5, 272], [-4, 285], [-2, 322], [0, 360], [2, 400], [4, 443], [6, 490], [8, 540], [10, 584]]
const ANGLE := [[-10, 155], [0, 205], [10, 262], [20, 318], [30, 365], [35, 388]]
const DANGER := 60.0 # Metres at which ОПАСНАЯ ВЫСОТА comes on; the bug of the radio altimeter stands there.
const CONE := Vector2(1.5, 2.05) # Mach numbers between which the cone of the inlet comes out.
const GEARING := Vector2(450, 1100) # Speeds, km/h, between which the tailplane loses its travel.
const TOO_NEAR := 700.0 # Metres to the target at which ВЫХОД says to break away.
const SEEKERS := ["AIM-9X", "AIM-120"]
## The selector of the weapon: one sector for the missiles, others for bombs, rockets and the gun.
const CHOICES := {"": 86.0, "GUN": -28.0, "AIM-9X": 106.0, "AIM-120": 142.0, "AGM-65": 36.0, "GBU-24": -90.0, "AGM-88": 198.0}
const SOFT := ["AZIMUTH", "RANGE", "IFF ON", "IFF REPLY"] # Small lamps that burn most of the time.
const DEEP := .55 # How much darker lamps are at rest.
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


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FishbedFaces.new(), Tubes.new(Picture.new(Systems.new()), [Scope], [Rect2(0, 0, 512, 512)], Vector2i(512, 512)), "fishbed")
	monitors = ["RadarScope"]
	sharp = true
	wide = 66.0 # Of the pictures after which the cockpit was measured.
	placards = ["BATTERY", "INVERTERS", "ENGINE START", "NOSEWHEEL BRAKE", "RP-22 RADAR", "RADAR RANGE", "COCKPIT LIGHT", "NIGHT VISION"]
	levers = {"BATTERY": 0, "GENERATOR": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	knobs = {"FLOOD": "Switch LIGHTS", "NVG": "Switch LAMPS"}
	urgent = ["FIRE", "STALL", "BREAK", "SPO FL", "SPO FR", "SPO RL", "SPO RR"]
	rocker_reach = 14
	sheet_of = {"Screen CHANNEL": "sides"}
	paints = MADE
	edge_light = Color("ff4034") # Red lamps stand around every dial.
	floodlight = Color(2.3, .36, .32)
	tubes = ["Screen SCOPE"]
	combiner = Color(.20, .17, .26, .12)
	_mount(preload("res://models/interior/fishbed_front.glb"), "Panel")
	_mount(preload("res://models/interior/fishbed_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/fishbed_seat.glb"), "Seat")
	_mount(preload("res://models/interior/fishbed_canopy.glb"), "Canopy")
	Craft.even_light(moving["CARD"])
	panes["CROWN"] = moving["Pane CROWN"]
	moving.erase("Pane CROWN")
	rocker = moving["Switch RANGE"].position
	caution = StandardMaterial3D.new() # This jet has no master caution.
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0
			bulb.albedo_color = bulb.albedo_color.darkened(DEEP)

	var atlas := _sheet(FishbedFaces.SHEET)
	_window(monitors[0], "Screen SCOPE", _glass("SCOPE"), displays, Rect2(0, 0, 512, 512))
	_window("Attitude", "Screen ATTITUDE", _glass("ATTITUDE"), atlas, FishbedFaces.ATTITUDE)
	_window("Distance", "Screen DISTANCE", _glass("DISTANCE"), atlas, FishbedFaces.DISTANCE)
	_window("Channel", "Screen CHANNEL", _glass("CHANNEL"), atlas, FishbedFaces.CHANNEL)
	var sight := _face("CombinerHUD", FishbedFaces.PLATE, FishbedFaces.SIGHT.size / FishbedFaces.FINE, atlas, FishbedFaces.SIGHT)
	sight.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	sight.material_override.render_priority = 2


func _edge(_side: int) -> float:
	return .118


func _tall(_side: int) -> float:
	return .114


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1)


# No keys: a click goes on to the next page.
func _answer(_side: int, _place: Vector2) -> int:
	return 1


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	_lower(float(game.effects.gear_down), dt)
	_load(game.jet)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.carried = game.runway.rolling or game.effects.trim.on_deck
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_aim(game) # With the weapon that is selected now.


# What hangs from the five pylons, as chosen in the loadout.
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
	var litres := 0.0
	for i in found.size():
		litres += _litres(i)
	(picture.systems as Systems).hang(litres)


# Litres that the tank on a pylon holds; 0 for anything else.
func _litres(station: int) -> float:
	match picture.stations[station]:
		Stores.TANK: return 490.0
		Stores.TANK800: return 800.0 if station == 2 else 0.0 # A bomb under the wing.
	return 0.0


# The dot of the sight lies where the bullets of half a second ago are now, seen from the seat.
func _aim(game: Node) -> void:
	var plane: RefCounted = game.plane
	var sight: Aim = game.cannon.sight
	var lead := Vector3.FORWARD
	if picture.nav.armed and picture.weapon == "GUN":
		if not sight.samples.is_empty():
			var bullets: Vector3 = sight.place(game.cannon.rounds.elapsed, Aim.PIPPER_AGE)
			lead = (plane.attitude().transposed() * (bullets - plane.position)).normalized()
	elif FishbedFaces.depression(picture):
		lead = lead.rotated(Vector3.RIGHT, -FishbedFaces.depression(picture) * .001)
	(faces as FishbedFaces).lead = lead


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	(picture.systems as Systems).braked = states[3]
	_tip("RANGE", .30 if Scope.Trace.reach(picture.nav.km) > 15 else -.30, dt)
	_flip("GROUND", not picture.strikes, dt)
	_point("Switch WEAPON", CHOICES.get(picture.weapon if picture.nav.armed else "", CHOICES["AGM-65"]))


func _fragile() -> Array:
	return monitors + ["CombinerHUD"]


func _lit(title: String) -> bool:
	var panel := faces.panel
	var jet: Systems = picture.systems
	var nav := picture.nav
	var ready := nav.armed and picture.weapon != ""
	var goal := FishbedFaces.Sight.Page.goal(picture)
	var rockets := [Stores.UB16, Stores.UB32]
	if title.begins_with("SPO "):
		return (faces as FishbedFaces).hunters().any(func(contact) -> bool: return Flagon.quarter(contact.bearing) == title)
	if title.begins_with("GEAR "):
		return jet.wheels >= 1
	if title.begins_with("GROUP "):
		return jet.empty(title)
	if title.begins_with("POD "): # Their four stations stand at zero.
		return _under(int(title.trim_prefix("POD "))) in rockets
	if title.begins_with("PYLON "):
		return _under(int(title.trim_prefix("PYLON "))) != Stores.EMPTY
	if title.begins_with("STORE "):
		return ready and _rails() >= int(title.trim_prefix("STORE "))
	match title:
		"LOW": return panel.clearance_ft * .3048 < DANGER and not jet.carried
		"GYRO", "CAGED": return displays.screens[0].awake < 6 # They need a moment to run up.
		"MARKER": return picture.gear and goal != Vector2.INF and absf(FishbedFaces.Sight.Page.way_to(picture, goal).y - 4000) < 260
		"CONE OUT": return jet.mach > CONE.x
		"TAIL": return picture.indicated * 3.6 < GEARING.x
		"TRIM": return absf(jet.alpha - jet.lift) < 1.5 or jet.carried
		"FREQUENCY": return ready and picture.weapon == "AIM-120" and nav.radar
		"GUN": return ready and picture.weapons.any(func(item) -> bool: return item.name == "GUN" and item.carried and item.count != 0)
		"SQUAWK", "IFF REPLY": return fposmod(picture.now, 4.8) < .5
		"SIGHT SCALE", "IFF ON": return true
		"AZIMUTH", "RANGE": return goal != Vector2.INF # Its beacon is heard.
		"CAPTURE": return nav.radar and picture.target != null
		"BREAK": return ready and picture.target != null and picture.target.distance < TOO_NEAR
		"LAUNCH": return ready and picture.shoot and picture.weapon in SEEKERS
		"BELLY TANK": return _litres(2) > 0
		"WING TANKS": return jet.outside <= 0 and _litres(0) + _litres(4) > 0
		"EXTERNAL": return jet.outside <= 0 and jet.hung > 0
		"TANK DROP": return jet.outside <= 0 and jet.hung > 0 and fposmod(picture.now, 1) < .5
		"IGNITION": return jet.rpm > 5 and jet.rpm < 50
		"AFTERBURNER": return jet.reheat(picture.throttle)
		"SECOND BURNER": return jet.second(picture.throttle, picture.position.y)
		"NOZZLE": return jet.nozzle > 70
		"FLAPS": return jet.wheels >= 1
		"AIRBRAKE": return picture.braking
	return super(title)


# The store on the pylon of a lamp: 1 and 2 are the inner ones, left and right, and 3 and 4 the outer ones.
func _under(lamp: int) -> int:
	return picture.stations[[1, 3, 0, 4][lamp - 1]] if picture.stations.size() == 5 else Stores.EMPTY


# Missiles of the selected kind that still hang.
func _rails() -> int:
	for item in picture.weapons:
		if item.selected and item.name != "GUN":
			return 3 if item.count < 0 else item.count if item.carried else 0
	return 0


func _lights(power: bool, illumination: float) -> void:
	super(power, illumination)
	for title: String in lamps: # Those at rest have to look dead, whatever the sun does.
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .04
			elif title in SOFT:
				bulb.emission_energy_multiplier = 1.4


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	var kmh := picture.indicated * 3.6
	var high := maxf(picture.position.y, 0)
	_point("SPEED", clampf(kmh, 0, 2500) * .36)
	_point("MACH", FishbedFaces.read(MACH, clampf(jet.mach, .6, 3)))
	_point("ALTITUDE", fposmod(high, 1000) * .36)
	_point("KILOMETRES", clampf(high * .001, 0, 30) * 12)
	_point("RADIO", FishbedFaces.read(RADAR, clampf(panel.clearance_ft * .3048, 0, 600)) if power else 236.0)
	_point("BUG", FishbedFaces.read(RADAR, DANGER))
	_point("CLIMB", FishbedFaces.read(CLIMB, clampf(panel.climb, -100, 100)))
	_point("TURN", clampf(rad_to_deg(9.81 * tan(clampf(panel.bank, -1.2, 1.2)) / maxf(picture.speed, 60)) * 5, -40, 40) if power else 0.0)
	_turn("BANK", -panel.bank if power else .5)
	for title in ["SLIP", "BALL"]:
		_point(title, clampf(picture.slip * 20, -9, 9))
	_point("GFORCE", FishbedFaces.read(LOAD, clampf(jet.load, -5, 10)))
	_point("PEAK", FishbedFaces.read(LOAD, 6.4))
	_point("ALPHA", FishbedFaces.read(ANGLE, clampf(jet.alpha, -10, 35)) if power else 205.0)
	_point("RPM 1", FishbedFaces.read(TURNS, clampf(jet.fan, 0, 110)))
	_point("RPM 2", FishbedFaces.read(TURNS, clampf(jet.rpm, 0, 110)))
	_point("HEAT", FishbedFaces.read(HEAT, clampf(jet.ftit * .01, 3, 9)))
	_point("FUEL", FishbedFaces.read(LITRES, clampf((jet.fuel + jet.outside) * .001, 0, 6)) if power else 205.0)
	_point("HYDRAULIC 1", 180 - 30 * clampf(jet.hydraulic[0] * .01, 0, 3))
	_point("HYDRAULIC 2", 270 + 30 * clampf(jet.hydraulic[1] * .01, 0, 3))
	_point("OIL", 232 + clampf(jet.oil, 0, 8) * 32)
	_point("CONE", 180 + clampf(remap(jet.mach, CONE.x, CONE.y, 0, 10), 0, 10) * 28.8)
	_point("GEARING", 240 + clampf(remap(kmh, GEARING.x, GEARING.y, 0, 10), 0, 10) * 26)
	_point("BUS", 238 + (28.0 if power else 0.0) * 6.2)
	_point("AMPERE", -130 + 4 * 26.0) # Ten of them for every mark.
	_point("CABIN", 230 + (high * .001 if high < 2000 else minf(2 + (high * .001 - 2) * .32, 8)) * 13)
	var squeezed := 9.0 if jet.braked and jet.carried else 0.0
	_point("BRAKE L", 190 + squeezed * 9.4)
	_point("BRAKE R", 170 - squeezed * 9.4)
	_ranging(power)
	_steer(power)
	_walls(power, high)
	_clock()


# The curved scale of the sight and the voltmeter beside it, which shows how well the seeker hears its target.
func _ranging(power: bool) -> void:
	var far := 1.0
	var heard := .28
	if picture.target and power:
		far = remap(picture.target.distance, 400, 2000, 0, 1) if picture.weapon == "GUN" else picture.target.distance / 9000
		heard = clampf(1.1 - absf(picture.target.bearing) * 2 - picture.target.distance / 24000, .28, .95)
	_point("DISTANCE", -22 + 44 * clampf(far, 0, 1))
	_point("SIGHT", -50 + (heard if power else 0.0) * 100)


# The card, the pointer to the next point and the one to the airfield; on the horizon, the bars that lead there.
func _steer(power: bool) -> void:
	_turn("CARD", -picture.heading)
	var home := FishbedFaces.Sight.Page.goal(picture)
	_turn("ROUTE", _toward(home) if home != Vector2.INF else 0.0)
	var field := Vector2.INF
	for strip in picture.nav.runways():
		var middle: Vector2 = (strip[0] + strip[1]) * .5
		var own := Vector2(picture.position.x, picture.position.z)
		if field == Vector2.INF or middle.distance_to(own) < field.distance_to(own):
			field = middle
	_turn("FIELD", _toward(field) if field != Vector2.INF else 0.0)
	var way := FishbedFaces.Sight.steer(picture) if power else Vector2.INF
	if way == Vector2.INF:
		way = Vector2.ZERO
	for title in ["COURSE", "LOCALIZER"]: # They hang from above, so the bar goes left when its needle turns clockwise.
		_point(title, -clampf(way.x * .8, -16, 16))
	for title in ["SINK", "GLIDE"]: # And these stand out from the left side.
		_point(title, -clampf(way.y * 1.2, -16, 16))


# Bearing of a point on the ground from the nose, clockwise.
func _toward(point: Vector2) -> float:
	var line := point - Vector2(picture.position.x, picture.position.z)
	return atan2(line.x, -line.y) - picture.heading


# Needles of the consoles: the scales as in fishbed_sides.py, the bottles nearly full.
func _walls(power: bool, _high: float) -> void:
	var jet: Systems = picture.systems
	_point("OXYGEN", -95 + 1.2 * 132)
	_point("FEED", -140 + 6 * (9.0 if jet.rpm > 5 else 0.0)) # Oxygen that helps to light the engine.
	_point("SUIT", -135 + 13.5 * (9.0 if power else 0.0))
	_point("BRAKES", -120 + 20 * (9.0 if jet.braked and jet.carried else 0.0))
	_point("AIR", -165 + 124)
	_point("RESERVE", 165 - 118)
