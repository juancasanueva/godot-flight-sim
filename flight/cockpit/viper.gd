extends "res://flight/cockpit/crafted_station.gd"
## F-16C pilot station: two displays beside a keypad, round gauges on a pedestal, a wide
## head-up display and the grey consoles of a Block 50.
const LOOK_DOWN := .19 # Shows the panel down to the airspeed dial.
const READING := Vector2(38, -.53) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.243, -.409) # Middle of the right display.
const MIRRORS := Vector3.ZERO # The one-piece canopy has none.
const FalconFaces := preload("res://flight/cockpit/falcon_faces.gd")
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
const PRIMER := Color("a3966b") # Under the paint that hands wore off the glareshield.

# --- Printed scales: the reading, and degrees clockwise from the top -----------------------
const KNOTS := [[60, 0], [80, 20], [150, 91], [200, 139], [300, 193], [400, 228], [500, 262], [600, 290], [700, 314], [800, 340], [850, 352]]
const RPM := [[0, -10], [20, 24], [40, 66], [60, 112], [70, 149], [80, 184], [90, 228], [100, 274], [110, 314]]
const FTIT := [[0, 90], [200, 108], [300, 129], [400, 151], [500, 171], [600, 194], [700, 216], [800, 274], [900, 325], [1000, 380], [1100, 402], [1200, 423]]
const FUEL := [[0, 233], [5, 264], [10, 289], [15, 314], [20, 341], [25, 373], [30, 407], [35, 443], [40, 475]] # Hundreds of pounds.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FalconFaces.new(), Displays.new(Picture.new(), preload("res://flight/cockpit/falcon_page.gd")), "viper")
	edge = .148
	sharp = true
	levers = {"BATT": 0, "AVIO": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	meaning = {"OBST": "LOW", "TF FAIL": "SINK", "OVERHEAT": "ENG FIRE", "EQUIP": "FAULT"}
	urgent = ["ENG FIRE", "OBST", "TF FAIL"]
	rocker = Vector3(-.0856, -.3197, -.649) # The keypad's arrows at the lower left.
	rocker_reach = 14
	paints = MADE
	floodlight = Color(.80, 1.0, .84)
	edge_light = Color("a4ffb8")
	tubes = ["Screen RADAR", "Screen MAP", "Screen DATA", "Screen THREATS", "Screen COMPASS", "Screen CMDS", "Screen FAULTS"]
	sheet_of = {"Screen CMDS": "sides", "Screen FAULTS": "sides", "Screen TOTAL": "sides"}
	combiner = Color(.10, .17, .16, .10)
	_mount(preload("res://models/interior/viper_front.glb"), "Panel")
	_mount(preload("res://models/interior/viper_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/viper_seat.glb"), "Seat")
	_mount(preload("res://models/interior/viper_canopy.glb"), "Canopy")
	for group: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in group:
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
	for item in [["Attitude", "ATTITUDE", "e6c41e"], ["Standby", "STANDBY", "e8e8e0"]]:
		var ball := _gyro(item[0], item[1], item[0] == "Standby")
		ball.set_shader_parameter("sky", Color("8fa6b0"))
		ball.set_shader_parameter("earth", Color("4a2c20"))
		ball.set_shader_parameter("wings", Color(item[2]))
	_print_digits()
	var hud := _face("CombinerHUD", FalconFaces.PANE, FalconFaces.FRAME.size / FalconFaces.SCALE, atlas, FalconFaces.FRAME)
	hud.rotation.x = FalconFaces.RAKE
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


func _dress(part: MeshInstance3D, station: String) -> void:
	super(part, station)
	for i in part.mesh.get_surface_count():
		if part.mesh.surface_get_material(i).resource_name.get_slice(".", 0) == "Glare shield":
			var made: ShaderMaterial = part.get_surface_override_material(i)
			made.set_shader_parameter("under", PRIMER)
			made.set_shader_parameter("under_metal", 0.0)


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	_lower(float(game.effects.gear_down), dt)
	super(game, dt, spool, illumination)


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
