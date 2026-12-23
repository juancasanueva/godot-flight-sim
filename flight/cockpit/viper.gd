extends "res://flight/cockpit/station.gd"
## F-16C pilot station: two displays beside a keypad, round gauges on a pedestal, a wide
## head-up display and the grey consoles of a Block 50.
const LOOK_DOWN := .19 # Shows the panel down to the airspeed dial.
const READING := Vector2(38, -.53) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.243, -.409) # Middle of the right display.
const MIRRORS := Vector3.ZERO # The one-piece canopy has none.
const FalconFaces := preload("res://flight/cockpit/falcon_faces.gd")
const Craft := preload("res://flight/cockpit/craft.gd")
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Vent", "Phosphate", "Vermilion", "Rescue",
		"Rescue yellow", "Orange keys", "Oxygen green", "ECM green", "Cadmium", "Guards", "Grab bars", "Khaki"],
	"casting": ["Combiner posts", "Anodized sill", "Seat frame", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Black enamel", "Console"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Keypad", "Legend caps", "Switch boots", "Smoked glass"],
	"hide": ["Padding", "Headrest"],
	"fleece": ["Sage cushion", "Rolled cushion edge", "Cushion crease"],
	"cloth": ["Harness webbing", "Seal cloth", "Trim"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Canopy nuts", "Valve"],
	"plain": ["Stencil", "Scale", "Stencils", "Rescue stencil", "Instrument dial", "Primer", "Engraving", "Knobs", "Thumbwheels",
		"Flood lens", "Dim legend", "Dormant scope", "Glass edge", "White keys", "Switch lenses", "Channel card", "Green filter"],
}
const SHEETS := {"Panel": "front", "Consoles": "sides", "Seat": "seat", "Canopy": "canopy"}
const LETTERS := ["Stencil", "Scale", "Stencils"]
const LAMPS := Color(.80, 1.0, .84) # Of the floodlights,
const EDGE_LIGHT := Color("a4ffb8") # and of the lamps behind the letters.
const PRIMER := Color("a3966b") # Under the paint that hands wore off the glareshield.
## Windows with a picture that glows; daylight shows the others, as printed faces.
const TUBES := ["Screen RADAR", "Screen MAP", "Screen DATA", "Screen THREATS", "Screen COMPASS", "Screen CMDS", "Screen FAULTS"]
const ON_CONSOLES := ["Screen CMDS", "Screen FAULTS", "Screen TOTAL"]

# --- Printed scales: the reading, and degrees clockwise from the top -----------------------
const KNOTS := [[60, 0], [80, 20], [150, 91], [200, 139], [300, 193], [400, 228], [500, 262], [600, 290], [700, 314], [800, 340], [850, 352]]
const RPM := [[0, -10], [20, 24], [40, 66], [60, 112], [70, 149], [80, 184], [90, 228], [100, 274], [110, 314]]
const FTIT := [[0, 90], [200, 108], [300, 129], [400, 151], [500, 171], [600, 194], [700, 216], [800, 274], [900, 325], [1000, 380], [1100, 402], [1200, 423]]
const FUEL := [[0, 233], [5, 264], [10, 289], [15, 314], [20, 341], [25, 373], [30, 407], [35, 443], [40, 475]] # Hundreds of pounds.

var craft := Craft.new("viper")
var _letters: Array[ShaderMaterial] = []
var _lettered := -1.0


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FalconFaces.new(), Displays.new(Picture.new(), preload("res://flight/cockpit/falcon_page.gd")))
	edge = .148
	lamplight = false
	sharp = true
	levers = {"BATT": 0, "AVIO": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	meaning = {"OBST": "LOW", "TF FAIL": "SINK", "OVERHEAT": "ENG FIRE", "EQUIP": "FAULT"}
	urgent = ["ENG FIRE", "OBST", "TF FAIL"]
	rocker = Vector3(-.0856, -.3197, -.649) # The keypad's arrows at the lower left.
	rocker_reach = 14
	add_child(craft)
	_mount(preload("res://models/interior/viper_front.glb"), "Panel")
	_mount(preload("res://models/interior/viper_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/viper_seat.glb"), "Seat")
	_mount(preload("res://models/interior/viper_canopy.glb"), "Canopy")
	for bulbs: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in bulbs:
			# Dark captions until they burn.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
			bulb.albedo_color = bulb.albedo_color.darkened(.8)
	_window("Radar", "Screen RADAR", _glass("RADAR"), displays, Rect2(0, 0, 512, 512))
	_window("Map", "Screen MAP", _glass("MAP"), displays, Rect2(512, 0, 512, 512))
	var atlas := _sheet(FalconFaces.SHEET)
	for item in [["Data", "DATA", FalconFaces.ENTRY], ["Threats", "THREATS", FalconFaces.SCOPE_FACE], ["Compass", "COMPASS", FalconFaces.SITUATION],
			["FuelFlow", "FLOW", FalconFaces.FUEL_FLOW], ["Altitude", "DRUM", FalconFaces.HEIGHT], ["Alpha", "ALPHA", FalconFaces.ALPHA_TAPE],
			["Climb", "CLIMB", FalconFaces.CLIMB_TAPE], ["Dispenser", "CMDS", FalconFaces.COUNTERS],
			["Total", "TOTAL", FalconFaces.TOTAL], ["Faults", "FAULTS", FalconFaces.FAULTS]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	get_node("Threats").material_override.set_shader_parameter("lens", true)
	_gyro("Attitude", "ATTITUDE", false)
	_gyro("Standby", "STANDBY", true)
	_print_digits()
	var hud := _face("CombinerHUD", FalconFaces.PANE, FalconFaces.FRAME.size / FalconFaces.SCALE, atlas, FalconFaces.FRAME)
	hud.rotation.x = FalconFaces.RAKE
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Size of a window of the model, metres.
func _glass(title: String) -> Vector2:
	var box: AABB = moving["Screen " + title].mesh.get_aabb()
	return Vector2(box.size.x, box.size.z)


# A ball in the place of a window of the model, in the light of its surroundings.
func _gyro(id: String, title: String, standby: bool) -> void:
	_ball(id, Vector3.ZERO, _glass(title).x, standby)
	var window: MeshInstance3D = moving["Screen " + title]
	moving.erase("Screen " + title)
	var face: MeshInstance3D = get_node(id)
	face.transform = window.transform * Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(0, .0003, 0))
	var ball: ShaderMaterial = face.material_override
	craft.light_window(ball, "front", window.mesh, true, false)
	ball.shader = preload("res://flight/cockpit/crafted_ball.gdshader")
	ball.set_shader_parameter("sky", Color("8fa6b0"))
	ball.set_shader_parameter("earth", Color("4a2c20"))
	ball.set_shader_parameter("wings", Color("e6c41e") if not standby else Color("e8e8e0"))
	_glow_with(ball)
	window.free()


func _dress(part: MeshInstance3D, station: String) -> void:
	super(part, station)
	var sheet: String = SHEETS[station]
	for i in part.mesh.get_surface_count():
		var source := part.mesh.surface_get_material(i) as StandardMaterial3D
		var title := source.resource_name.get_slice(".", 0)
		if title == "Gauge glass":
			part.set_surface_override_material(i, craft.glaze())
			continue
		if title == "Combiner":
			(part.get_surface_override_material(i) as StandardMaterial3D).albedo_color = Color(.10, .17, .16, .10)
			continue
		if title.begins_with("Print "):
			_print(part, i, title.trim_prefix("Print "), sheet)
			continue
		for finish: String in MADE:
			if title in MADE[finish]:
				var made := craft.dress(source, sheet, finish, part.name != station)
				part.set_surface_override_material(i, made)
				if title in LETTERS:
					_glow_with(made)
				elif title == "Glare shield":
					made.set_shader_parameter("under", PRIMER)
					made.set_shader_parameter("under_metal", 0.0)
	coatings.clear()
	legends.clear()


# Words of the model: lamps shine through some, and light from behind shows the others at night.
func _print(part: MeshInstance3D, surface: int, title: String, sheet: String) -> void:
	if title.begins_with("Lamp ") or title in ["MasterCaution", "Gear locked"]:
		var lamp := _copy(part, surface)
		craft.light_letters(lamp, sheet)
		if title == "MasterCaution":
			caution = lamp
		elif title == "Gear locked":
			_gear.append(lamp)
		else:
			var bulb := title.trim_prefix("Lamp ")
			if not lamps.has(bulb):
				lamps[bulb] = []
			lamps[bulb].append(lamp)
		return
	var words := craft.letter(part.mesh.surface_get_material(surface), sheet)
	part.set_surface_override_material(surface, words)
	if title in LETTERS:
		_glow_with(words)


func _window(id: String, part: String, dimensions: Vector2, atlas: SubViewport, region: Rect2) -> MeshInstance3D:
	var shape: Mesh = moving[part].mesh
	var face := super(id, part, dimensions, atlas, region)
	var printed := part not in TUBES
	craft.light_window(face.material_override, "sides" if part in ON_CONSOLES else "front", shape, printed, false)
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


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	_lower(float(game.effects.gear_down), dt)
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


func _fragile() -> Array:
	return monitors + ["Data"]


func _dials(power: bool) -> void:
	var jet := picture.systems
	var panel := faces.panel
	_point("KNOTS", FalconFaces.read(KNOTS, panel.speed_kt))
	_point("MACH", 190 + (clampf(jet.mach, .4, 2) - .5) * 78)
	_point("ALTITUDE", fposmod(panel.altitude_ft, 1000) * .36)
	_point("SLIP", clampf(picture.slip * 20, -9, 9))
	_point("OIL", 120 + clampf(jet.oil, 0, 100) * 3)
	_point("NOZ", 70 + clampf(jet.nozzle, 0, 100) * 2.22)
	_point("RPM", FalconFaces.read(RPM, jet.rpm))
	_point("FTIT", FalconFaces.read(FTIT, jet.ftit))
	var tank := jet.fuel / 200 if power else 0.0 # Each needle shows one half of the fuel.
	_point("FUEL", FalconFaces.read(FUEL, tank))
	_point("AFT FUEL", FalconFaces.read(FUEL, tank * .93))
	var pressure := 3.1 * smoothstep(5, 50, jet.rpm)
	_point("A", 210 + 75 * pressure * lerpf(.2, 1, smoothstep(.1, .5, jet.condition)))
	_point("B", 210 + 75 * pressure)
	_point("COMPASS", -rad_to_deg(picture.heading))
	_clock()
	_horizons(power)
