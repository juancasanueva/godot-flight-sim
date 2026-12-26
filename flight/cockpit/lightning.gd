extends "res://flight/cockpit/crafted_station.gd"
## F-35A pilot station: one display across the whole panel, four angled panels at its sides, a pedestal
## with the standby display, the side stick at the right and the sliding throttle at the left. The jet
## has no head-up display and no mirrors. What the pilot needs stands in the helmet: ahead of the nose on
## the world itself, and in a shorter form wherever else the helmet looks.
const LOOK_DOWN := .172
const READING := Vector2(39, -.40) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.30) # Middle of the display.
const LARGE := Vector2(.508, .2032) # Its glass, metres.
const LightningFaces := preload("res://flight/cockpit/lightning_faces.gd")
const Large := preload("res://flight/cockpit/lightning_displays.gd")
const LightningPage := preload("res://flight/cockpit/lightning_page.gd")
const LightningSystems := preload("res://flight/cockpit/lightning_systems.gd")
const Visor := preload("res://flight/cockpit/lightning_visor.gdshader")
const TRAVEL := Vector2(-.062, .050) # Metres that the throttle slides from its middle, idle and full.
const SLOT := Vector3(-.139, 0, -.990) # The way it slides.
const BURN := 4.0 # Brighter lamps would lose their color.
## The symbols that follow the helmet: distance, pixels a metre, and the angles between which they appear.
const REACH := .5
const FINE := 1900.0
const TURNED := Vector2(.42, .56)
const LOWEST := -.47 # Below this the pilot reads the panel or looks for a switch.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Guards", "Yellow tags",
		"Worn enamel", "Unit frame", "Primer", "Pane edge", "Cadmium", "Rolled sill"],
	"casting": ["Anodized sill", "Seat castings", "Floor", "Combiner posts"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Black enamel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding"],
	"cloth": ["Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve", "Satin nylon"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Scale", "Engraving", "Knobs", "White keys", "Channel card", "Flood lens", "Phosphor", "Instrument dial", "Opal"],
}

var visor: MeshInstance3D
var _fade := 0.0


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, LightningFaces.new(), Large.new(Picture.new(LightningSystems.new())), "lightning")
	monitors = ["LargeDisplay"]
	sharp = true
	placards = ["BATTERY", "ICC 1", "ENGINE START", "PARKING BRAKE", "ICC 2 + SENSORS", "TSD RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	rocker_reach = 9
	paints = MADE
	floodlight = Color(.86, 1.0, .92)
	edge_light = Color("cfffdc")
	tubes = ["Screen PCD", "Screen STANDBY", "Screen BRAKES"]
	_mount(preload("res://models/interior/lightning_front.glb"), "Panel")
	_mount(preload("res://models/interior/lightning_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/lightning_seat.glb"), "Seat")
	_mount(preload("res://models/interior/lightning_canopy.glb"), "Canopy")
	_dim()
	var atlas := _sheet(LightningFaces.SHEET)
	for screen: LightningPage in displays.screens:
		screen.mirror = atlas.get_texture()
		screen.mirror_region = LightningFaces.AHEAD
	var glass := _window("LargeDisplay", "Screen PCD", LARGE, displays, Rect2(Vector2.ZERO, displays.size))
	glass.material_override.set_shader_parameter("smears", .25) # So wide a glass would hide its text in the morning sun.
	# The range stands at the left of the tactical page.
	var key: Vector2 = ((displays.screens[0] as LightningPage).position + LightningPage.RANGE_BOX.get_center()) / Vector2(displays.size) - Vector2.ONE * .5
	rocker = glass.transform * Vector3(key.x * LARGE.x, -key.y * LARGE.y, 0)
	_window("StandbyDisplay", "Screen STANDBY", _glass("STANDBY"), atlas, LightningFaces.STANDBY)
	_window("BrakeCounter", "Screen BRAKES", _glass("BRAKES"), atlas, LightningFaces.BRAKES)
	var ahead := _face("Helmet", LightningFaces.PLATE, LightningFaces.AHEAD.size / LightningFaces.SCALE, atlas, LightningFaces.AHEAD)
	ahead.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	ahead.material_override.render_priority = 2
	visor = _face("HelmetAside", Vector3(0, 0, -REACH), LightningFaces.ASIDE.size / FINE, atlas, LightningFaces.ASIDE)
	visor.material_override.shader = Visor
	visor.material_override.render_priority = 3
	visor.hide()


# Captions stay dark until they burn.
func _dim() -> void:
	var dark := func(bulb: StandardMaterial3D) -> void:
		bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
		bulb.emission = Color.from_hsv(bulb.albedo_color.h, minf(bulb.albedo_color.s * 1.5, 1), .5)
		bulb.albedo_color = bulb.albedo_color.darkened(.72)
	for title: String in lamps:
		lamps[title].map(dark)
	dark.call(caution)


# --- The display ----------------------------------------------------------------------------------

# Place on the glass, in pixels. The glass is so wide that only the ray through the point tells it.
func _pixel(camera: Camera3D, point: Vector2) -> Vector2:
	var home: Transform3D = get_node("LargeDisplay").global_transform.affine_inverse()
	var eye := home * camera.project_ray_origin(point)
	var way := home.basis * camera.project_ray_normal(point)
	if way.z >= 0:
		return -Vector2.ONE
	var spot := eye - way * eye.z / way.z
	return (Vector2(spot.x / LARGE.x, -spot.y / LARGE.y) + Vector2.ONE * .5) * Vector2(displays.size)


func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	return (displays as Large).find(_pixel(camera, point))


## The edge of a window, of a box of the strip, or of the whole glass for side -1.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var whole := Vector2(displays.size)
	var area := (displays as Large).area(side) if side >= 0 else Rect2(Vector2.ZERO, whole)
	var face: Node3D = get_node("LargeDisplay")
	var line := PackedVector2Array()
	for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN, Vector2.ZERO]:
		var share: Vector2 = (area.position + corner * area.size) / whole - Vector2.ONE * .5
		line.append(camera.unproject_position(face.global_transform * Vector3(share.x * LARGE.x, -share.y * LARGE.y, 0)))
	return line


func _fragile() -> Array:
	return monitors + ["StandbyDisplay"]


# --- The jet ----------------------------------------------------------------------------------------

func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: LightningSystems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, LightningSystems.FLAPS * down, dt * 8 if dt > 0 else LightningSystems.FLAPS)
	jet.wheels = wheels
	jet.hook = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.parked = game.panel.switches.cold
	jet.held = game.panel.switches.states()[3] and faces.panel.clearance_ft < 30
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_helmet(game, dt)


# The symbols that follow the pilot's head. Ahead of the nose the others take over, and nothing covers
# the panel when the pilot reads it.
func _helmet(game: Node, dt: float) -> void:
	var head: Basis = global_basis.orthonormalized().transposed() * game.camera.global_basis
	var gaze := -head.z
	var turned := acos(clampf(gaze.dot(Vector3(0, -sin(LOOK_DOWN), -cos(LOOK_DOWN))), -1, 1))
	var wanted := smoothstep(TURNED.x, TURNED.y, turned) if gaze.y > LOWEST and game.panel.closeness == 0 and faces.panel.powered else 0.0
	_fade = move_toward(_fade, wanted, dt * 5) if dt > 0 else wanted
	visor.visible = _fade > .01
	var look: LightningFaces = faces
	look.gaze = gaze
	var far: Vector3 = -game.camera.global_basis.z
	look.course = atan2(far.x, -far.z)
	visor.transform = Transform3D(head, game.panel.eye) * Transform3D(Basis.IDENTITY, Vector3(0, 0, -REACH))
	visor.material_override.set_shader_parameter("fade", _fade)


# The throttle slides on its rail instead of turning.
func _controls(dt: float) -> void:
	super(dt)
	moving["Throttle"].transform = _rest["Throttle"].translated(SLOT * lerpf(TRAVEL.x, TRAVEL.y, picture.throttle))


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_flip("ARM", picture.nav.armed, dt)


func _lights(power: bool, illumination: float) -> void:
	super(power, illumination)
	for title: String in lamps:
		lamps[title].map(_calm)
	_calm(caution)


func _calm(bulb: StandardMaterial3D) -> void:
	bulb.emission_energy_multiplier = minf(bulb.emission_energy_multiplier, BURN) if bulb.emission_energy_multiplier > 1 else .06
