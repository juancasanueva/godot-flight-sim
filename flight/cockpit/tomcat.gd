extends "res://flight/cockpit/crafted_station.gd"
## F-14A pilot station: round glass over the air combat panel, the vertical and horizontal
## displays, white panel with round dials, and three mirrors set into the deep canopy bow.
const LOOK_DOWN := .21
const READING := Vector2(41, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.428)
const MIRRORS := Vector3(.418, -.115, -.400) # The panes of the model say the rest.
const Systems := preload("res://flight/cockpit/tomcat_systems.gd")
const TomcatFaces := preload("res://flight/cockpit/tomcat_faces.gd")
const TomcatPage := preload("res://flight/cockpit/tomcat_page.gd")
## The panel leans back about this line, as in tomcat_front.py.
const HINGE := Vector3(0, -.440, -.760)
const BACKWARD := deg_to_rad(10)

# --- Printed scales: the reading, and degrees clockwise from the top -----------------------
const CLIMB := [[-6, 90], [-4, 125], [-2, 165], [-1, 202], [-.5, 240], [0, 270], [.5, 300], [1, 338], [2, 375], [4, 415], [6, 450]]
const KNOTS := [[0, 0], [80, 9], [100, 24], [120, 45], [150, 72], [200, 104], [250, 130], [300, 153], [400, 193], [500, 229], [600, 262], [700, 293], [800, 322], [850, 336]]
const MACH := [[0, 40], [.4, 75], [.7, 130], [1, 187], [1.2, 215], [1.4, 240], [1.6, 262], [1.8, 280], [2.0, 297], [2.4, 322]]
const RADAR := [[0, 0], [100, 45], [200, 82], [300, 120], [400, 152], [600, 186], [800, 214], [1000, 238], [2000, 264], [3000, 285], [4000, 302], [5000, 320]]
const MILK := Color("b9bbc4") # Unlit glass of the large warning lights.
const PHOSPHOR := Vector3(.10, 1.0, .16)
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cockpit enamel", "Navy enamel", "Worn navy", "Unit frame", "Inner wall", "Side panels", "Khaki", "Olive drab", "Cadmium",
		"Guards", "Rescue", "Vermilion wheels", "Orange band", "Yellow tags", "Worn enamel", "Throttle enamel"],
	"casting": ["Bow enamel", "Anodized sill", "Phosphate", "Seat castings", "Floor"],
	"black": ["Powder coat", "Parkerized", "Console", "Turned bezel", "Bakelite", "Legend caps"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Worn cushion", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Canvas seal", "Canvas piping",
		"Boot cloth", "Braided sleeve"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass"],
	"plain": ["Stencil", "Scale", "Stencils", "Instrument dial", "Engraving", "Knobs", "Ivory grips", "White keys", "Channel card",
		"Lamp glass", "Phosphor", "Arc green"],
}
const ON_THE_SIDES := ["GEAR STATE", "SURFACES", "CAUTION", "UHF SET", "ROUNDS", "LEAD"]
const MODES := {"Key TO": "TO", "Key CRUISE": "CRUISE", "Key AA": "AA", "Key AG": "AG", "Key LDG": "LDG"}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, TomcatFaces.new(), Displays.new(Picture.new(Systems.new()), TomcatPage,
		[TomcatPage.VDI, TomcatPage.NAV]), "tomcat")
	monitors = ["VerticalDisplay", "HorizontalDisplay"]
	engines = 2
	sharp = true
	placards = ["MASTER GENERATOR", "DISPLAY POWER", "ENGINE CRANK", "PARKING BRAKE", "AWG-9 RADAR", "COURSE + RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3}
	urgent = ["SAM", "WHEELS", "HOT TRIG"]
	rocker = on_panel(103, 569, 706).origin
	rocker_reach = 14
	paints = MADE
	edge_light = Color("ff5a48") # Its letters are lit red.
	tubes = ["Screen VDI", "Screen HSD", "Screen THREAT"]
	bulbs = ["Screen CAUTION", "Screen ADVISORY L", "Screen ADVISORY R", "Screen UHF", "Screen VHF", "Screen UHF SET"]
	for title: String in ON_THE_SIDES:
		sheet_of["Screen " + title] = "sides"
	combiner = Color(.08, .30, .24, .22)
	_mount(preload("res://models/interior/tomcat_front.glb"), "Panel")
	_mount(preload("res://models/interior/tomcat_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/tomcat_seat.glb"), "Seat")
	_mount(preload("res://models/interior/tomcat_canopy.glb"), "Canopy")
	for title in ["COMPASS", "CARD"]:
		Craft.even_light(moving[title])
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var atlas := _sheet(Vector2i(2048, 1056))
	for side in 2:
		var tube: String = ["VDI", "HSD"][side]
		var glass: ShaderMaterial = _window(monitors[side], "Screen " + tube, _glass(tube), displays, Rect2(512 * side, 0, 512, 512)).material_override
		glass.set_shader_parameter("phosphor", 1.0)
		glass.set_shader_parameter("phosphor_tint", PHOSPHOR)
		displays.screens[side].low = side == Displays.RIGHT
	for item in [["THREAT", TomcatFaces.SCOPE_FACE], ["FUEL", TomcatFaces.FUEL], ["HYDRAULIC", TomcatFaces.HYDRAULIC],
			["RPM", TomcatFaces.TAPES[0]], ["TIT", TomcatFaces.TAPES[1]], ["FUEL FLOW", TomcatFaces.TAPES[2]],
			["GEAR STATE", TomcatFaces.GEAR], ["SURFACES", TomcatFaces.SURFACES], ["CAUTION", TomcatFaces.CAUTIONS],
			["ADVISORY L", TomcatFaces.ADVICE_LEFT], ["ADVISORY R", TomcatFaces.ADVICE_RIGHT], ["ALPHA", TomcatFaces.ALPHA_TAPE],
			["SWEEP", TomcatFaces.SWEEP], ["TURN", TomcatFaces.TURN], ["STATIONS L", TomcatFaces.STATIONS[0]],
			["STATIONS R", TomcatFaces.STATIONS[1]], ["UHF", TomcatFaces.RADIOS[0]], ["VHF", TomcatFaces.RADIOS[1]],
			["UHF SET", TomcatFaces.RADIOS[2]], ["ALTITUDE", TomcatFaces.HEIGHT], ["BARO", TomcatFaces.BARO],
			["DISTANCE", TomcatFaces.DISTANCE], ["ROUNDS", TomcatFaces.ROUNDS], ["LEAD", TomcatFaces.LEAD]]:
		_window(item[0].capitalize(), "Screen " + item[0], _glass(item[0]), atlas, item[1])
	_gyro("Standby", "STANDBY", true)
	_print_digits()
	var hud := _face("CombinerHUD", TomcatFaces.GLASS, TomcatFaces.COMBINER.size / TomcatFaces.SCALE, atlas, TomcatFaces.COMBINER)
	hud.rotation.x = TomcatFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Lamps at rest have to look dead, whatever the sun does.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0
			if not title.ends_with("FIRE"): # Those two are of white glass.
				bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
				bulb.albedo_color = bulb.albedo_color.darkened(.8)
	for sign in _indexer:
		sign.metallic_specular = 0
		sign.albedo_color = sign.albedo_color.darkened(.8)
	caution.metallic_specular = 0


## Place on the leaning panel of a point that tomcat_front.py gives in millimetres to the
## right, down and forward, for a quad that faces the pilot.
static func on_panel(right: float, down: float, ahead: float) -> Transform3D:
	var tip := Basis(Vector3.RIGHT, -BACKWARD)
	return Transform3D(tip, HINGE + tip * (Vector3(right, -down, -ahead) * .001 - HINGE))


func _edge(side: int) -> float:
	return .158 if side == Displays.RIGHT else .155


func _tall(side: int) -> float:
	return .203 if side == Displays.RIGHT else .156


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1) # The buttons are on the console.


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
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_pull("Handle HOOK", .5 if jet.hook else 0.0, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_turn("Switch RADAR", .8 if states[4] else -.8)
	moving["Switch RADAR"].material_overlay = _glow if pending == 4 else null
	_turn("Switch RANGE", picture.nav.km * .1)
	_flip("ARM", picture.nav.armed, dt)
	# The chosen button of each row stands on its corner.
	var doing := TomcatFaces.mode(picture) if faces.panel.powered else ""
	for title: String in MODES:
		_turn(title, PI / 4 if MODES[title] == doing else 0.0)
	var steer := "DEST" if not picture.nav.route.is_empty() else "TACAN"
	for title in ["TACAN", "DEST", "AWL", "VEC", "MAN"]:
		_turn("Key %s STEER" % title, PI / 4 if title == steer and doing else 0.0)


func _lit(title: String) -> bool:
	var panel := faces.panel
	var jet: Systems = picture.systems
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	var ground := panel.clearance_ft < 12 and picture.gear
	match title:
		"LOW ALT": return panel.low
		"WHEELS": return wheels < 1 and panel.speed_kt < 180 and panel.clearance_ft < 1500
		"BRAKES": return ground and jet.parked
		"NWS ENGA": return ground and panel.speed_kt < 60
		"AUTO THROT", "ACLS/AP", "AAA": return false
		"SAM": return picture.warning > 1
		"AI": return picture.contacts.any(func(contact) -> bool: return contact.hunting)
		"SEAM LOCK": return fighting and picture.target != null and picture.weapon == "AIM-9X"
		"COLLISION": return fighting and picture.target != null and picture.weapon != "AIM-9X"
		"HOT TRIG": return fighting and (picture.shoot or picture.weapon == "GUN")
		"GUN RATE HIGH": return fighting and picture.weapon == "GUN"
		"GUN RATE LOW": return not _lit("GUN RATE HIGH")
		"SW COOL ON": return fighting and picture.weapon == "AIM-9X"
		"SW COOL OFF": return not _lit("SW COOL ON")
		"MSL PREP ON": return fighting and picture.weapon == "AIM-120"
		"MSL PREP OFF": return not _lit("MSL PREP ON")
		"NORM": return true
		"BRSIT": return false
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as TomcatFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	# There are many lights here: those at rest have to look dead.
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.emission_energy_multiplier = bulb.emission_energy_multiplier if bulb.emission_energy_multiplier > 1 else .08
	for sign in _indexer:
		if sign.emission_energy_multiplier < 1:
			sign.emission_energy_multiplier = .04
	# White glass has to turn its own colour, or daylight washes the glow out.
	for title in ["L FIRE", "R FIRE"]:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.albedo_color = Color("7a0d08") if bulb.emission_energy_multiplier > 1 else MILK
	var calling := caution.emission_energy_multiplier > 1
	caution.albedo_color = Color("a8640c") if calling else MILK
	if not calling:
		caution.emission_energy_multiplier = .04


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	_point("CLIMB", TomcatFaces.read(CLIMB, clampf(panel.climb * .19685, -6, 6)))
	_point("SPEED", TomcatFaces.read(KNOTS, panel.speed_kt))
	_point("MACH", TomcatFaces.read(MACH, jet.mach))
	_point("RADALT", TomcatFaces.read(RADAR, panel.clearance_ft) if power else -20.0)
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("LOAD", 255 + clampf(jet.load, -5, 10) * 22.5)
	for i in 2:
		var side: String = "LR"[i]
		_point("OIL " + side, 158 + clampf(jet.pressure[i], 0, 100) * 2.3)
		_point("NOZZLE " + side, 270 + clampf(jet.nozzles[i], 0, 100) * .05 * 48)
	_turn("CARD", -picture.heading)
	var home: Vector2 = faces._tacan()
	_turn("TACAN", _toward(home) if home != Vector2.INF else 0.0)
	var goal := home
	if picture.target:
		goal = Vector2(picture.target.place.x, picture.target.place.z)
	elif not picture.nav.route.is_empty():
		goal = picture.nav.route[0]
	_turn("TARGET", _toward(goal) if goal != Vector2.INF else 0.0)
	_turn("COMPASS", -picture.heading)
	_clock()
	_horizons(true) # Its only ball is the standby one.


# Bearing of a point on the ground from the nose, clockwise.
func _toward(point: Vector2) -> float:
	var line := point - Vector2(picture.position.x, picture.position.z)
	return atan2(line.x, -line.y) - picture.heading
