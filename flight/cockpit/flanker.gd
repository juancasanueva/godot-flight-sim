extends "res://flight/cockpit/crafted_station.gd"
## Su-35S pilot station: two large displays side by side under a wide head-up display and its
## keypad, a small display on the left console, and a bolted canopy bow with three mirrors.
const LOOK_DOWN := .12 # Shows the mirror on the crown and the whole of the displays.
const READING := Vector2(49, -.47) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.167, -.328)
const Systems := preload("res://flight/cockpit/flanker_systems.gd")
const FlankerFaces := preload("res://flight/cockpit/flanker_faces.gd")
const Wide := preload("res://flight/cockpit/flanker_displays.gd")
const FlankerPage := preload("res://flight/cockpit/flanker_page.gd")
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Phosphate", "Vermilion", "Rescue", "Cadmium", "Guards", "Pane edge", "Primer", "Unit frame", "Olive drab", "Blue caps", "Side panels"],
	"casting": ["Cast magnesium", "Cockpit enamel", "Bow enamel", "Console", "Anodized sill", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Knobs", "Switch collar"],
	"hide": ["Head pads"],
	"cloth": ["Satin nylon", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Bristles", "Braided sleeve", "Canvas seal"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Instrument dial", "Engraving", "Opal", "Lamp glass", "Lens"],
}
const LARGE := Vector2(.292, .219) # Glass of the displays, metres.
const SMALL := Vector2(.090, .112)
## The panel leans back about this line, as in flanker_front.py.
const HINGE := Vector3(0, -.338, -.636)
const BACKWARD := deg_to_rad(14)
const BEZEL := .062 # The keys around a display, in shares of its glass.
## Displays with their glass and the windows they hold, from left to right.
const LAYOUT := {"LeftDisplay": [LARGE, [Wide.TACTICAL]], "RightDisplay": [LARGE, [Wide.FLIGHT, Wide.PLANT]], "SideDisplay": [SMALL, [Wide.SIDE]]}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, FlankerFaces.new(), Wide.new(Picture.new(Systems.new())), "flanker")
	monitors = LAYOUT.keys()
	engines = 2
	placards = ["BATTERY", "CONVERTER", "ENGINE START", "PARKING BRAKE", "N035 RADAR", "MAP RANGE", "FLOOD LIGHT", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	urgent = ["FIRE L", "FIRE R", "FIRE", "CRITICAL", "MANUAL"]
	rocker = on_panel(-324.4, 377.2, 630).origin # The + key of the left display.
	rocker_reach = 12
	sharp = true
	paints = MADE
	floodlight = Color(1.7, 2.0, 2.2)
	edge_light = Color("d2ffe4")
	tubes = ["Screen LEFT", "Screen RIGHT", "Screen SMALL", "Screen STANDBY", "Screen ENTRY", "Screen RADIO", "Screen AZIMUTH"]
	sheet_of = {"Screen SMALL": "sides", "Screen RADIO": "sides", "Screen AZIMUTH": "sides"}
	combiner = Color(.12, .17, .16, .08)
	_mount(preload("res://models/interior/flanker_front.glb"), "Panel")
	_mount(preload("res://models/interior/flanker_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/flanker_seat.glb"), "Seat")
	_mount(preload("res://models/interior/flanker_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	_window("LeftDisplay", "Screen LEFT", LARGE, displays, Rect2(Vector2.ZERO, Wide.LARGE))
	_window("RightDisplay", "Screen RIGHT", LARGE, displays, Rect2(Vector2(Wide.LARGE.x, 0), Wide.LARGE))
	_window("SideDisplay", "Screen SMALL", SMALL, displays, Rect2(Wide.PLACES[Wide.SIDE], displays.screens[Wide.SIDE].area))
	var atlas := _sheet(Vector2i(1072, 872))
	_window("Entry", "Screen ENTRY", Vector2(.146, .049), atlas, FlankerFaces.ENTRY)
	_window("Radio", "Screen RADIO", Vector2(.054, .014), atlas, FlankerFaces.RADIO)
	_window("Azimuth", "Screen AZIMUTH", Vector2(.080, .022), atlas, FlankerFaces.AZIMUTH)
	_window("Standby", "Screen STANDBY", Vector2(.108, .080), atlas, FlankerFaces.STANDBY)
	var up := Vector3(0, cos(FlankerFaces.LEAN), sin(FlankerFaces.LEAN))
	var hud := _face("CombinerHUD", FlankerFaces.GLASS + up * FlankerFaces.LIFT / FlankerFaces.SCALE,
		FlankerFaces.FRAME.size / FlankerFaces.SCALE, atlas, FlankerFaces.FRAME)
	hud.rotation.x = FlankerFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Push lights whose words are hard to read until they burn, even in the sun.
func _dim() -> void:
	for bulb_list: Array in lamps.values() + [[caution]]:
		for bulb: StandardMaterial3D in bulb_list:
			bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .5)
			bulb.albedo_color = bulb.albedo_color.darkened(.8)


## Place on the leaning panel of a point that flanker_front.py gives in millimetres to the
## right, down and forward, for a quad that faces the pilot.
static func on_panel(right: float, down: float, ahead: float) -> Transform3D:
	var tip := Basis(Vector3.RIGHT, -BACKWARD)
	return Transform3D(tip, HINGE + tip * (Vector3(right, -down, -ahead) * .001 - HINGE))


# Share of the glass under a point of the screen, by the ray through it: these displays are
# too wide and too inclined for anything simpler. Vector2.INF when the ray misses their plane.
func _share(camera: Camera3D, point: Vector2, title: String) -> Vector2:
	var home: Transform3D = get_node(title).global_transform.affine_inverse()
	var eye := home * camera.project_ray_origin(point)
	var way := home.basis * camera.project_ray_normal(point)
	if way.z >= 0:
		return Vector2.INF
	var spot := eye - way * eye.z / way.z
	var glass: Vector2 = LAYOUT[title][0]
	return Vector2(spot.x / glass.x, -spot.y / glass.y) + Vector2.ONE * .5


func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	for title: String in monitors:
		var at := _share(camera, point, title)
		if not Rect2(0, 0, 1, 1).grow_individual(BEZEL, BEZEL, BEZEL, BEZEL * 2).has_point(at):
			continue
		var windows: Array = LAYOUT[title][1]
		var i := clampi(int(at.x * windows.size()), 0, windows.size() - 1)
		var window: FlankerPage = displays.screens[windows[i]]
		at.x = at.x * windows.size() - i
		return Vector2i(windows[i], window.answer(at * window.area))
	return Vector2i(-1, 0)


## The edge of a window.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var line := PackedVector2Array()
	for title: String in monitors:
		var windows: Array = LAYOUT[title][1]
		if side not in windows:
			continue
		var glass: Vector2 = LAYOUT[title][0]
		var face: Node3D = get_node(title)
		for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN, Vector2.ZERO]:
			var share := Vector2((windows.find(side) + corner.x) / windows.size() - .5, corner.y - .5)
			line.append(camera.unproject_position(face.global_transform * Vector3(share.x * glass.x, -share.y * glass.y, 0)))
	return line


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, jet.FLAPS * down, dt * 9 if dt > 0 else jet.FLAPS)
	jet.wheels = wheels
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_flip("LIGHTS", down > 0, dt)


func _fragile() -> Array:
	return monitors + ["Entry"]


func _lit(title: String) -> bool:
	match title:
		"LASER": return displays.screens.any(func(screen: Page) -> bool: return screen.shown() and screen.page == screen.pod_page)
		"ANTI ICE": return faces.panel.altitude_ft > 13000
	return super(title)
