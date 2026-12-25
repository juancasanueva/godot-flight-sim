extends "res://flight/cockpit/crafted_station.gd"
## Saab JAS 39C Gripen pilot station: the wide head-up display on its two arms, the keypad below it,
## three tall displays with blank keys around them, the stick in front of the lowest one, the throttle
## and the systems page at the left, and the caption panel at the right knee.
const LOOK_DOWN := .19
const READING := Vector2(43, -.49) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.31) # Middle of the three displays.
const GripenSystems := preload("res://flight/cockpit/gripen_systems.gd")
const GripenFaces := preload("res://flight/cockpit/gripen_faces.gd")
const GripenPage := preload("res://flight/cockpit/gripen_page.gd")
const TUBES := ["LEFT", "RIGHT", "CENTRE"]
const FIRST := [GripenPage.FLIGHT, GripenPage.SECTOR, GripenPage.CHART] # Pages at power up.
const GLASS := Vector2(.157, .211) # Each display, metres.
## How far the keys around a display reach, in millimetres from the middle of its glass.
const KEYS_SIDE := 95.0
const KEYS_BELOW := 119.0
const BURN := 4.0 # Brighter lamps would lose their color.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Guards", "Yellow tags",
		"Worn enamel", "Unit frame", "Primer", "Pane edge", "Cadmium"],
	"casting": ["Anodized sill", "Rolled sill", "Seat castings", "Floor", "Combiner posts"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Satin nylon"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal", "Mirror backing"],
	"plain": ["Stencil", "Stencils", "Scale", "Engraving", "Knobs", "White keys", "Channel card", "Flood lens", "Phosphor"],
}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, GripenFaces.new(), Displays.new(Picture.new(GripenSystems.new()), GripenPage, FIRST), "gripen")
	displays.size = Vector2i(512 * TUBES.size(), int(GripenPage.PAGE.y))
	monitors = ["LeftDisplay", "RightDisplay", "CentreDisplay"]
	edge = GLASS.x
	sharp = true
	placards = ["MAIN POWER", "AVIONICS", "ENGINE START", "PARKING BRAKE", "PS-05 RADAR", "MAP RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	rocker = Vector3(-.0878, -.4518, -.530) # The tall key at the left of the display in the middle.
	rocker_reach = 9
	paints = MADE
	floodlight = Color(.86, 1.0, .90)
	edge_light = Color("c8ffd6")
	tubes = ["Screen SYSTEMS", "Screen RADIO", "Screen CAPTIONS", "Screen UFC"]
	for tube: String in TUBES:
		tubes.append("Screen " + tube)
	sheet_of = {"Screen SYSTEMS": "sides", "Screen RADIO": "sides", "Screen CAPTIONS": "sides"}
	combiner = Color(.16, .22, .16, .07)
	_mount(preload("res://models/interior/gripen_front.glb"), "Panel")
	_mount(preload("res://models/interior/gripen_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/gripen_seat.glb"), "Seat")
	_mount(preload("res://models/interior/gripen_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()
	(displays.screens[2] as GripenPage).central = true
	for side in TUBES.size():
		_window(monitors[side], "Screen " + TUBES[side], GLASS, displays, Rect2(Vector2(512 * side, 0), GripenPage.PAGE))
	var atlas := _sheet(GripenFaces.SHEET)
	for item in [["SystemsPage", "SYSTEMS", GripenFaces.SYSTEMS], ["Radio", "RADIO", GripenFaces.RADIO],
			["CaptionPanel", "CAPTIONS", GripenFaces.CAPTIONS], ["Keypad", "UFC", GripenFaces.KEYPAD]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	var hud := _face("CombinerHUD", GripenFaces.PLATE, GripenFaces.ARCH.size / GripenFaces.SCALE, atlas, GripenFaces.ARCH)
	hud.rotation.x = GripenFaces.TIP
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn.
func _dim() -> void:
	var dark := func(bulb: StandardMaterial3D) -> void:
		bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
		bulb.emission = Color.from_hsv(bulb.albedo_color.h, minf(bulb.albedo_color.s * 1.5, 1), .5)
		bulb.albedo_color = bulb.albedo_color.darkened(.72)
	for title: String in lamps:
		lamps[title].map(dark)
	dark.call(caution)


func _tall(_side: int) -> float:
	return GLASS.y


# The keys all around a display belong to it.
func _reach() -> Rect2:
	var room := Vector2(KEYS_SIDE, KEYS_BELOW) * .001 / GLASS
	return Rect2(Vector2(.5 - room.x, 0), Vector2(room.x * 2, .5 + room.y))


# The displays lean away from the pilot, so the keys at their corners need the true perspective.
func _place(camera: Camera3D, side: int, point: Vector2) -> Vector2:
	var glass: Node3D = get_node(monitors[side])
	var from := glass.to_local(camera.project_ray_origin(point))
	var way := glass.to_local(camera.project_ray_origin(point) + camera.project_ray_normal(point)) - from
	var far := -from.z / way.z
	if far < 0: # Behind the pilot who looks back.
		return Vector2.INF
	var at := from + way * far
	return Vector2(.5 + at.x / GLASS.x, .5 - at.y / GLASS.y)


func _answer(side: int, place: Vector2) -> int:
	return _asked((displays.screens[side] as GripenPage).answer(place))


func _fragile() -> Array:
	return monitors + ["SystemsPage", "Keypad"]


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: GripenSystems = picture.systems
	_lower(float(game.effects.gear_down), dt)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.brake = game.plane.throttle < .2 and game.plane.speed > 90 # As pose() of trim.gd opens it.
	super(game, dt, spool, illumination)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	match title:
		"AIR BRK": return (picture.systems as GripenSystems).brake
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as GripenFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	for title: String in lamps:
		lamps[title].map(_calm)
	_calm(caution)


func _calm(bulb: StandardMaterial3D) -> void:
	bulb.emission_energy_multiplier = minf(bulb.emission_energy_multiplier, BURN) if bulb.emission_energy_multiplier > 1 else .06
