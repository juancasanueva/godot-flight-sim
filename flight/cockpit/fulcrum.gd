extends "res://flight/cockpit/station.gd"
## MiG-29 pilot station: round dials on turquoise enamel, a narrow head-up display between two
## posts with its repeater beside it, a column of annunciators, and a plain round bow with
## three mirrors that follow its curve.
const LOOK_DOWN := .15 # Shows the mirror on the crown and the upper row of dials.
const READING := Vector2(50, -.47) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.42)
const MIRRORS := Vector3(.35, .05, -.44) # The panes of the model say the rest.
const Systems := preload("res://flight/cockpit/fulcrum_systems.gd")
const FulcrumFaces := preload("res://flight/cockpit/fulcrum_faces.gd")
const Tubes := preload("res://flight/cockpit/fulcrum_displays.gd")
const TUBE := Vector2(.126, .096) # Glass of the repeater, metres,
const SMALL := Vector2(.047, .028) # and of the ЭКРАН.
## The panel leans back about this line, as in fulcrum_front.py.
const HINGE := Vector3(0, -.113, -.670)
const BACKWARD := deg_to_rad(9.6)
const Craft := preload("res://flight/cockpit/craft.gd")
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Knobs", "Guards", "Orange guard", "Rescue", "Rescue red",
		"Orange keys", "Brown guards", "Blue guards", "Green button", "Oxygen green", "Map case", "Safe band", "Vermilion",
		"Cadmium", "Opal", "Rescue yellow", "Phosphate"],
	"casting": ["Bow enamel", "Channel enamel", "Groove", "Anodized sill", "Seat frame", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Console", "Sealant", "Faded sealant"],
	"hide": ["Leather", "Padding", "Sage cushion", "Headrest", "Rolled cushion edge", "Cushion crease"],
	"cloth": ["Harness webbing", "Lacing"],
	"metal": ["Brushed steel", "Gunmetal", "Nickel", "Machined edges", "Valve"],
	"plain": ["Stencil", "Scale", "Stencils", "Rescue stencil", "Instrument dial", "Primer", "Engraving"],
}
const SHEETS := {"Panel": "front", "Consoles": "sides", "Seat": "seat", "Canopy": "canopy"}
const LETTERS := ["Stencil", "Scale", "Stencils"]
const LAMPS := Color(1.0, .78, .52) # Of the floodlights,
const EDGE_LIGHT := Color("ff9a3c") # and of the lamps behind the letters.
## Windows with a picture that glows, and those whose bright colours are lamps. Daylight
## shows all others, as printed faces.
const TUBES := ["Screen REPEATER", "Screen EKRAN", "Screen RADIO"]
const BULBS := ["Screen TELLTALES", "Screen MODE LIGHTS", "Screen GEAR", "Screen THREAT"]
const NEAR := .86 # The annunciators stand this much closer to the eye, and are smaller for it.

# --- Printed scales: the reading, and degrees clockwise from the top -----------------------
const KMH := [[0, 0], [100, 22], [200, 55], [300, 88], [400, 121], [500, 155], [600, 192], [700, 229], [800, 265], [900, 302], [1000, 360]]
const RADAR := [[0, 0], [20, 30], [40, 62], [60, 92], [80, 120], [100, 148], [300, 182], [500, 216], [700, 250], [900, 284], [1000, 300]]
const CLIMB := [[-300, 92], [-200, 110], [-100, 165], [-50, 195], [-20, 225], [0, 270], [20, 315], [50, 345], [100, 375], [200, 430], [300, 448]]
## The knob РЕЖИМЫ for what the sight does.
const CHOICES := {"ЗЕМЛЯ": -122.0, "НАВ": -92.0, "МРШ": -92.0, "ПОС": -92.0, "СНП": -58.0, "АТК": -58.0, "ОПТ": 66.0}
const HEAT_SEEKER := -20.0 # And for a close fight, whatever else it does.

var craft := Craft.new("fulcrum")
var _letters: Array[ShaderMaterial] = []
var _lettered := -1.0


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FulcrumFaces.new(), Tubes.new(Picture.new(Systems.new())))
	monitors = ["Repeater", "Ekran"]
	engines = 2
	lamplight = false
	placards = ["BATTERY", "CONVERTER", "ENGINE START", "PARKING BRAKE", "N019 RADAR", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	add_child(craft)
	_mount(preload("res://models/interior/fulcrum_front.glb"), "Panel")
	_mount(preload("res://models/interior/fulcrum_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/fulcrum_seat.glb"), "Seat")
	_mount(preload("res://models/interior/fulcrum_canopy.glb"), "Canopy")
	rocker = moving["Switch RANGE"].position
	rocker_reach = 14
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	for bulbs: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in bulbs:
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .4 if bulb == caution else .75)
			bulb.albedo_color = bulb.albedo_color.darkened(.45 if bulb == caution else .72)
	for side in 2:
		var glass := _window(monitors[side], ["Screen REPEATER", "Screen EKRAN"][side], [TUBE, SMALL][side], displays, Tubes.PLACES[side])
		glass.material_override.set_shader_parameter("phosphor", 1.0)
	var atlas := _sheet(Vector2i(2048, 1128))
	for item in [["ATTITUDE", Vector2(86, 86), FulcrumFaces.ATTITUDE], ["COURSE", Vector2(102, 100), FulcrumFaces.COURSE],
			["FUEL", Vector2(29.6, 105), FulcrumFaces.FUEL], ["THREAT", Vector2(70, 72), FulcrumFaces.THREAT],
			["OXYGEN", Vector2(47, 33), FulcrumFaces.OXYGEN], ["PRESSURE", Vector2(49, 33), FulcrumFaces.PRESSURE],
			["RAMPS", Vector2(38, 34), FulcrumFaces.RAMPS], ["GEAR", Vector2(54, 46), FulcrumFaces.GEAR],
			["CARTS", Vector2(14, 18), FulcrumFaces.CARTS], ["FLAG", Vector2(8, 10), FulcrumFaces.FLAG],
			["BARO", Vector2(15, 6.4), FulcrumFaces.BARO], ["RADIO", Vector2(40, 12), FulcrumFaces.RADIO],
			["TELLTALES", Vector2(68, 280.8) * NEAR, FulcrumFaces.TELLTALES], ["MODE LIGHTS", Vector2(34, 70.2) * NEAR, FulcrumFaces.MODES]]:
		_window(item[0].capitalize(), "Screen " + item[0], item[1] * .001, atlas, item[2])
	get_node("Attitude").material_override.set_shader_parameter("lens", true)
	var up := Vector3(0, cos(FulcrumFaces.LEAN), sin(FulcrumFaces.LEAN))
	var hud := _face("CombinerHUD", FulcrumFaces.GLASS + up * FulcrumFaces.LIFT / FulcrumFaces.SCALE,
		FulcrumFaces.FRAME.size / FulcrumFaces.SCALE, atlas, FulcrumFaces.FRAME)
	hud.rotation.x = FulcrumFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


## Place on the leaning panel of a point that fulcrum_front.py gives in millimetres to the
## right, down and forward, for a quad that faces the pilot.
static func on_panel(right: float, down: float, ahead: float) -> Transform3D:
	var tip := Basis(Vector3.RIGHT, -BACKWARD)
	return Transform3D(tip, HINGE + tip * (Vector3(right, -down, -ahead) * .001 - HINGE))


func _dress(part: MeshInstance3D, station: String) -> void:
	super(part, station)
	var sheet: String = SHEETS[station]
	for i in part.mesh.get_surface_count():
		var source := part.mesh.surface_get_material(i) as StandardMaterial3D
		var title := source.resource_name.get_slice(".", 0)
		if title == "Gauge glass":
			part.set_surface_override_material(i, craft.glaze())
			continue
		if title.begins_with("Print "):
			title = title.trim_prefix("Print ")
			if title.begins_with("Lamp "):
				var bulb := title.trim_prefix("Lamp ")
				if not lamps.has(bulb):
					lamps[bulb] = []
				lamps[bulb].append(_copy(part, i))
				craft.light_letters(lamps[bulb][-1], sheet)
				continue
			var words := craft.letter(source, sheet)
			part.set_surface_override_material(i, words)
			if title in LETTERS:
				_glow_with(words)
			continue
		for finish: String in MADE:
			if title in MADE[finish]:
				var made := craft.dress(source, sheet, finish, part.name != station)
				part.set_surface_override_material(i, made)
				if title in LETTERS:
					_glow_with(made)
	coatings.clear()
	legends.clear()


func _window(id: String, part: String, dimensions: Vector2, atlas: SubViewport, region: Rect2) -> MeshInstance3D:
	var shape: Mesh = moving[part].mesh
	var face := super(id, part, dimensions, atlas, region)
	var printed := part not in TUBES
	craft.light_window(face.material_override, "sides" if part == "Screen RADIO" else "front", shape, printed, part in BULBS)
	if printed:
		_glow_with(face.material_override)
	return face


func _glow_with(made: ShaderMaterial) -> void:
	if made not in _letters:
		made.set_shader_parameter("glow_tint", EDGE_LIGHT)
		_letters.append(made)


func suspend() -> void:
	super()
	craft.suspend()


func _edge(side: int) -> float:
	return TUBE.x if side == Tubes.REPEATER else SMALL.x


func _tall(side: int) -> float:
	return TUBE.y if side == Tubes.REPEATER else SMALL.y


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
	jet.stick = _stick
	super(game, dt, spool, illumination)
	var pit: Node3D = get_parent()
	var night: float = game.weather.night_amount
	craft.fly(pit.global_transform, pit.eye, game.weather, LAMPS * (illumination * night * .34), dt)
	var dusk := maxf(night, 1 - smoothstep(.12, .45, game.weather.direction.y))
	var glow := dusk * illumination * .55
	if not is_equal_approx(glow, _lettered):
		_lettered = glow
		for made in _letters:
			made.set_shader_parameter("glow", glow)
	_flip("LIGHTS", down > 0, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_point("Switch RANGE", picture.nav.km * 7)
	_flip("ARM", picture.nav.armed, dt)
	var doing := FulcrumFaces.Sight.mode(picture)
	var close: bool = picture.nav.armed and picture.weapon == "AIM-9X"
	_point("Switch MODE", HEAT_SEEKER if close else CHOICES[doing])


func _fragile() -> Array:
	return monitors + ["CombinerHUD"]


func _lit(title: String) -> bool:
	var panel := faces.panel
	var jet: Systems = picture.systems
	var sheet := faces as FulcrumFaces
	var goal := FulcrumFaces.Sight.Page.goal(picture)
	if title.begins_with("TANK "):
		var tank := title.trim_prefix("TANK ")
		return tank != "P" and jet.empty(tank)
	if title.begins_with("WAYPOINT "):
		var left := picture.nav.route.size() # The one ahead burns.
		return left > 0 and title == "WAYPOINT %d" % clampi(4 - left, 1, 3)
	if title.begins_with("INLET "):
		return jet.wedge() > 100
	match title:
		"MARKER": return sheet.burns("MARKER")
		"LOW": return panel.low
		"REPEATER": return true
		"AP DAMPER": return jet.condition > .45
		"AP LEVEL": return absf(panel.bank) < .05 and absf(panel.pitch) < .08 and panel.clearance_ft > 300
		"AP PATH": return picture.gear and panel.clearance_ft > 60 and goal != Vector2.INF
		"FIELD 1", "BEACON 1": return picture.nav.route.is_empty() and goal != Vector2.INF
		"LANDING": return picture.gear
		"RETURN": return not picture.gear and picture.nav.route.is_empty()
		"MODE 1": return picture.gear
		"NAV READY": return true
		"APU": return jet.apu > 60
		"FLAPS UP": return jet.flaps < 1
		"FLAPS HALF": return jet.flaps >= 1 and jet.flaps < jet.FLAPS
		"FLAPS DOWN": return jet.flaps >= jet.FLAPS
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as FulcrumFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)


func _dials(power: bool) -> void:
	var jet: Systems = picture.systems
	var panel := faces.panel
	var kmh := picture.speed * 3.6
	_point("SPEED", FulcrumFaces.read(KMH, fposmod(kmh, 1000)))
	_point("ALTITUDE", fposmod(picture.position.y, 1000) * .36)
	_point("KILOMETRES", clampf(picture.position.y * .001, 0, 30) * 12)
	_point("CLIMB", FulcrumFaces.read(CLIMB, clampf(panel.climb, -300, 300)))
	_point("TRUE", 15 + clampf(kmh, 0, 2800) * .12)
	_point("MACH", 20 + (clampf(jet.mach, .6, 2.4) - .6) * 72)
	_point("RADIO", FulcrumFaces.read(RADAR, clampf(panel.clearance_ft * .3048, 0, 1000)) if power else -18.0)
	_point("ALPHA", 219 + clampf(jet.alpha, -5, 30) * 3.8)
	_point("LOAD", 151 - clampf(jet.load, -3, 9) * 13)
	_point("SLIP", clampf(picture.slip * 20, -9, 9))
	_point("TURN", clampf(rad_to_deg(9.81 * tan(clampf(panel.bank, -1.2, 1.2)) / maxf(picture.speed, 60)) * 3, -30, 30))
	_point("VOLTS", -50 + (27.5 if power else 0.0) * 100 / 30)
	for i in 2:
		var side: String = "LR"[i]
		_point("RPM " + side, 50 + clampf(jet.core[i], 0, 110) * 3.1)
		_point("HEAT " + side, 245 + (clampf(jet.egt[i], 200, 1040) - 200) * .264)
		_point("BRAKE " + side, (184 if i == 0 else 4) + (10.0 if jet.parked else 0.0) * 9.6)
	_point("COMPASS", -rad_to_deg(picture.heading))
	_clock()
