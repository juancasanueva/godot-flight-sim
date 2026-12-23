extends "res://flight/cockpit/crafted_station.gd"
## A-10C pilot station: two colour displays, twin engine gauges, a small head-up display
## under a keypad, a tapering bow with three mirrors set into it, and no radar.
const LOOK_DOWN := .09 # Shows all of the mirror at the crown, and the panel down to the engine gauges.
const READING := Vector2(37, -.42) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.237, -.272) # Middle of the right display.
const MIRRORS := Vector3(.24, .113, -.54) # The panes of the model say the rest.
const WarthogFaces := preload("res://flight/cockpit/warthog_faces.gd")
const WarthogPage := preload("res://flight/cockpit/warthog_page.gd")
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const Stores := preload("res://flight/airframe/warthog_stores.gd")
const LIMIT := 450.0 # Never exceed, knots.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Cadmium", "Maroon",
		"Olive knob", "Orange band", "Orange keys", "Guards", "Ladder tag", "Oxygen green", "Pane edge"],
	"casting": ["Anodized sill", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Molded grip", "Tan grips", "Shroud", "Legend caps", "Switch boots", "Smoked glass"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Worn cushion", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Quilt"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Canopy nuts", "Brass", "Gunmetal", "Mirror backing"],
	"plain": ["Stencil", "Scale", "Stencils", "Instrument dial", "Engraving", "Knobs", "Opal", "White keys", "Cream keys", "Channel card",
		"Lamp glass", "Camera lens", "Camera light", "Arc green", "Arc amber", "Arc red", "Steering bars", "Phosphor"],
}

# --- Printed scales: the reading, and degrees clockwise from the top, as in warthog_front.py --
const KNOTS := [[0, 0], [100, 45], [200, 116], [300, 187], [400, 246], [500, 315], [550, 340]]
const CLIMB := [[0, 0], [1, 44], [2, 84], [4, 130], [6, 170]] # Thousands of feet per minute, from nine o'clock.
const ITT := [[0, 108], [100, 122], [200, 149], [300, 177], [400, 201], [500, 229], [600, 255], [700, 279], [800, 301], [900, 323], [1000, 360], [1100, 386]]
const CORE := [[0, 0], [10, 23], [20, 47], [30, 74], [40, 98], [50, 124], [60, 155], [70, 188], [80, 220], [90, 249], [100, 282], [110, 310]]
const FAN := [[0, 48], [25, 86], [50, 128], [75, 167], [80, 207], [85, 248], [90, 281], [95, 319], [100, 360], [105, 374]]
const FLOW := [[0, 147], [5, 179], [10, 215], [15, 247], [20, 276], [25, 304], [30, 330], [35, 362], [40, 390], [45, 420], [50, 444]] # Hundreds of pounds per hour.
const OIL := [[0, 128], [20, 180], [40, 238], [60, 303], [80, 355], [100, 400]]
const APU := [[0, 88], [20, 129], [40, 176], [60, 222], [80, 254], [100, 287], [120, 325]]
const APU_HEAT := [[0, 88], [100, 129], [200, 160], [300, 185], [400, 213], [500, 235], [600, 256], [700, 275], [800, 292], [900, 307], [1000, 331]]

var flaps := 0.0 # Degrees.
var parked := false
var _peak := 1.0


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, WarthogFaces.new(),
		Displays.new(Picture.new(Systems.new()), WarthogPage, [WarthogPage.DSMS, WarthogPage.TAD]), "warthog")
	monitors = ["LeftDisplay", "RightDisplay"]
	engines = 2
	edge = .126
	spacing = WarthogPage.GAP
	sharp = true
	placards = ["BATTERY POWER", "CICU + DISPLAYS", "ENGINE START", "PARKING BRAKE", "DATA LINK", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "CICU": 1, "START": 2, "BRAKE": 3, "JTRS": 4}
	urgent = ["FIRE L", "FIRE R", "FIRE APU"]
	rocker = Vector3(-.1014, -.1207, -.7165) # STEER, at the left of the keypad.
	rocker_reach = 14
	paints = MADE
	floodlight = Color(.80, 1.0, .84)
	edge_light = Color("a4ffb8")
	tubes = ["Screen LEFT", "Screen RIGHT", "Screen THREATS", "Screen JAMMER", "Screen MISSILES", "Screen DECOYS", "Screen CLOCK",
		"Screen CMSC", "Screen CDU"]
	bulbs = ["Screen CAUTION"]
	sheet_of = {"Screen CMSC": "sides", "Screen CDU": "sides", "Screen CAUTION": "sides", "Screen WHISKEY": "canopy"}
	combiner = Color(.10, .17, .16, .10)
	_mount(preload("res://models/interior/warthog_front.glb"), "Panel")
	_mount(preload("res://models/interior/warthog_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/warthog_seat.glb"), "Seat")
	_mount(preload("res://models/interior/warthog_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()
	for side in 2:
		var tube: String = ["LEFT", "RIGHT"][side]
		_window(monitors[side], "Screen " + tube, _glass(tube), displays, Rect2(512 * side, 0, 512, 512))
	var atlas := _sheet(WarthogFaces.SHEET)
	for item in [["Threats", "THREATS", WarthogFaces.SCOPE_FACE], ["Course", "COURSE", WarthogFaces.COURSE], ["Clock", "CLOCK", WarthogFaces.CLOCK],
			["Whiskey", "WHISKEY", WarthogFaces.WHISKEY], ["Jammer", "JAMMER", WarthogFaces.JAMMER], ["Missiles", "MISSILES", WarthogFaces.MISSILES],
			["Decoys", "DECOYS", WarthogFaces.DECOYS], ["Radio", "RADIO", WarthogFaces.RADIO], ["Miles", "MILES", WarthogFaces.MILES],
			["Track", "TRACK", WarthogFaces.TRACK], ["Height", "HEIGHT", WarthogFaces.HEIGHT], ["Baro", "BARO", WarthogFaces.BARO],
			["Knots", "KNOTS", WarthogFaces.KNOTS], ["Total", "TOTAL", WarthogFaces.TOTAL], ["Cautions", "CAUTION", WarthogFaces.CAUTIONS],
			["Control", "CDU", WarthogFaces.CONTROL], ["Signals", "CMSC", WarthogFaces.SIGNALS]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	for title in ["Threats", "Course", "Clock"]:
		get_node(title).material_override.set_shader_parameter("lens", true)
	for title in ["Attitude", "Standby"]:
		var ball := _gyro(title, title.to_upper(), title == "Standby")
		ball.set_shader_parameter("sky", Color("d9dbd4"))
		ball.set_shader_parameter("earth", Color("1a1a1b"))
		ball.set_shader_parameter("mark_above", Color("202223"))
		ball.set_shader_parameter("wings", Color("f0f0e6"))
	_print_digits()
	var hud := _face("CombinerHUD", WarthogFaces.PANE, WarthogFaces.COMBINER.size / WarthogFaces.SCALE, atlas, WarthogFaces.COMBINER)
	hud.rotation.x = WarthogFaces.RAKE
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn; the red of a fire handle lies over its white words.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
			if title in urgent:
				bulb.albedo_color = Color.BLACK
				bulb.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			elif title == "GEAR UNSAFE": # The clear wheel of the gear handle.
				bulb.emission = Color(.24, .012, .004)
			else:
				bulb.albedo_color = bulb.albedo_color.darkened(.8)
	caution.emission = Color.from_hsv(caution.albedo_color.h, caution.albedo_color.s, .5)
	caution.albedo_color = caution.albedo_color.darkened(.8)


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	_load(game.jet)
	parked = game.panel.switches.cold
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	flaps = move_toward(flaps, 20 * down, dt * 5) if dt > 0 else 20 * down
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


static func speed_angle(knots: float) -> float:
	return WarthogFaces.read(KNOTS, knots)


## `rate` in thousands of feet per minute; level is at nine o'clock.
static func climb_angle(rate: float) -> float:
	return 270 + signf(rate) * WarthogFaces.read(CLIMB, absf(rate))


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	_point("SPEED", speed_angle(panel.speed_kt))
	_point("SPEED LIMIT", speed_angle(LIMIT))
	_point("CLIMB", climb_angle(panel.climb * .19685))
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("ALPHA", 270 - clampf(jet.alpha, 0, 30) * 9 if power else 270.0)
	_point("FLAPS", 90 + flaps * 3)
	for i in 2:
		var side: String = "LR"[i]
		_point("CORE " + side, WarthogFaces.read(CORE, jet.core[i]))
		_point("CORE %s FINE" % side, jet.core[i] * 36)
		_point("FAN " + side, WarthogFaces.read(FAN, jet.fan[i]))
		_point("ITT " + side, WarthogFaces.read(ITT, jet.itt[i]))
		_point("ITT %s FINE" % side, jet.itt[i] * 3.6)
		_point("FLOW " + side, WarthogFaces.read(FLOW, jet.supply[i] * .01))
		_point("OIL " + side, WarthogFaces.read(OIL, jet.pressure[i]))
		_point("HYD " + side, 215 + jet.hydraulic[i] * .0725)
		_point("FUEL " + side, 180 + (jet.tanks[i] * .03 if power else 0.0) * (1 if i == 0 else -1))
	_point("APU RPM", WarthogFaces.read(APU, jet.apu))
	_point("APU TEMP", WarthogFaces.read(APU_HEAT, jet.apu_heat))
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
