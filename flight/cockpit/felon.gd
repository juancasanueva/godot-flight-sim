extends "res://flight/cockpit/crafted_station.gd"
## Su-57 pilot station: one display across the panel with the radar at the left, engines and fuel in the
## middle and the flight instruments at the right, another with green keys above it under the wide head-up
## display, a small one on the right console, and an enamelled canopy bow with its mirrors.
const LOOK_DOWN := .12 # Shows the mirror on the crown and most of the wide display.
const READING := Vector2(46, -.47) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.328)
const FelonSystems := preload("res://flight/cockpit/felon_systems.gd")
const FelonFaces := preload("res://flight/cockpit/felon_faces.gd")
const Wide := preload("res://flight/cockpit/felon_displays.gd")
const FlankerPage := preload("res://flight/cockpit/flanker_page.gd")
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Phosphate", "Vermilion", "Rescue", "Cadmium", "Guards", "Pane edge", "Primer", "Unit frame", "Blue caps", "Side panels"],
	"casting": ["Cast magnesium", "Cockpit enamel", "Bow enamel", "Console", "Anodized sill", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Knobs"],
	"hide": ["Head pads"],
	"cloth": ["Satin nylon", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve", "Canvas seal"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Instrument dial", "Engraving", "Opal", "Lamp glass", "Lens", "Phosphor"],
}
## Glass of the displays in metres, and how the wide one is shared.
const GLASSES := {"WideDisplay": Vector2(.556, .204), "UpperDisplay": Vector2(.136, .102), "SideDisplay": Vector2(.118, .158)}
const HOLDS := {"WideDisplay": [Wide.SCOPE, Wide.PLANT, Wide.FLIGHT], "UpperDisplay": [Wide.ARMS], "SideDisplay": [Wide.SIDE]}
## How far beside a glass its keys reach, in metres: left, above, right, below.
const BEZEL := .022
const RANGE_AT := Vector3(-.291, -.072, .003) # Between the keys + and - of the wide display, from its middle.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FelonFaces.new(), Wide.new(Picture.new(FelonSystems.new())), "felon")
	monitors = GLASSES.keys()
	engines = 2
	placards = ["BATTERY", "CONVERTER", "ENGINE START", "PARKING BRAKE", "N036 RADAR", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	urgent = ["FIRE L", "FIRE R", "FIRE"]
	rocker_reach = 12
	sharp = true
	paints = MADE
	floodlight = Color(1.5, 2.0, 2.1)
	edge_light = Color("d2ffe4")
	tubes = ["Screen PCD", "Screen UPPER", "Screen SMALL"]
	sheet_of = {"Screen SMALL": "sides"}
	combiner = Color(.09, .15, .14, .2)
	_mount(preload("res://models/interior/felon_front.glb"), "Panel")
	_mount(preload("res://models/interior/felon_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/felon_seat.glb"), "Seat")
	_mount(preload("res://models/interior/felon_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var glass := _window("WideDisplay", "Screen PCD", GLASSES.WideDisplay, displays, Wide.WIDE)
	rocker = glass.transform * RANGE_AT
	var above := _window("UpperDisplay", "Screen UPPER", GLASSES.UpperDisplay, displays, Wide.PLACES[Wide.ARMS])
	for pane in [glass, above]: # Clean and coated, or the morning sun would hide the words.
		pane.material_override.set_shader_parameter("smears", .25)
		pane.material_override.set_shader_parameter("mirrored_sun", .003)
	_window("SideDisplay", "Screen SMALL", GLASSES.SideDisplay, displays, Wide.PLACES[Wide.SIDE])
	var atlas := _sheet(Vector2i(FelonFaces.FRAME.size))
	var up := Vector3(0, cos(FelonFaces.LEAN), sin(FelonFaces.LEAN))
	var hud := _face("CombinerHUD", FelonFaces.GLASS + up * FelonFaces.LIFT / FelonFaces.SCALE,
		FelonFaces.FRAME.size / FelonFaces.SCALE, atlas, FelonFaces.FRAME)
	hud.rotation.x = FelonFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Push lights whose words are hard to read until they burn, even in the sun.
func _dim() -> void:
	for bulb_list: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in bulb_list:
			bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
			bulb.albedo_color = bulb.albedo_color.darkened(.8)


# Place on a glass under a point of the screen, in metres from its upper left corner. The glasses are
# too wide and too inclined for anything simpler than the ray through it. Vector2.INF when it misses.
func _under(camera: Camera3D, point: Vector2, title: String) -> Vector2:
	var home: Transform3D = get_node(title).global_transform.affine_inverse()
	var eye := home * camera.project_ray_origin(point)
	var way := home.basis * camera.project_ray_normal(point)
	if way.z >= 0:
		return Vector2.INF
	var spot := eye - way * eye.z / way.z
	return Vector2(spot.x, -spot.y) + GLASSES[title] * .5


## The part of a glass that a window fills, in metres.
static func room(title: String, side: int) -> Rect2:
	var glass: Vector2 = GLASSES[title]
	if title != "WideDisplay":
		return Rect2(Vector2.ZERO, glass)
	var place: Rect2 = Wide.PLACES[side]
	return Rect2(place.position * glass / Wide.WIDE.size, place.size * glass / Wide.WIDE.size)


func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	for title: String in monitors:
		var at := _under(camera, point, title)
		if not Rect2(Vector2.ZERO, GLASSES[title]).grow(BEZEL).has_point(at):
			continue
		for side: int in HOLDS[title]:
			var share := room(title, side)
			if at.x < share.end.x or side == HOLDS[title][-1]:
				var window: FlankerPage = displays.screens[side]
				return Vector2i(side, window.answer((at - share.position) / share.size * window.area))
	return Vector2i(-1, 0)


## The edge of a window.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var line := PackedVector2Array()
	for title: String in monitors:
		if side not in HOLDS[title]:
			continue
		var share := room(title, side)
		var face: Node3D = get_node(title)
		for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN, Vector2.ZERO]:
			var at: Vector2 = share.position + corner * share.size - GLASSES[title] * .5
			line.append(camera.unproject_position(face.global_transform * Vector3(at.x, -at.y, 0)))
	return line


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: FelonSystems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, jet.FLAPS * down, dt * 9 if dt > 0 else jet.FLAPS)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_flip("LIGHTS", down > 0, dt)
	_flip("ARM", picture.nav.armed, dt)
