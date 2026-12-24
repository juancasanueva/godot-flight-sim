extends "res://flight/cockpit/f15.gd"
## F-15EX pilot station: one large touch display below a narrow head-up display and its
## keypad, with an engine display and a standby display at its sides. Around the arch of the
## windscreen the canopy's bow carries three mirrors, two lights and the compass.
const LOOK_DOWN := .15
const READING := Vector2(33, -.52) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.12, -.35) # Its halves, for the reflection in the canopy.
const MIRRORS := Vector3(.3462, -.0553, -.4591) # The panes of the model say the rest.
const LARGE := Vector2(.483, .254) # Glass of the large display, metres.
const EagleFaces := preload("res://flight/cockpit/eagle_faces.gd")
const Large := preload("res://flight/cockpit/eagle_displays.gd")
const EagleSystems := preload("res://flight/cockpit/eagle_systems.gd")
const EaglePage := preload("res://flight/cockpit/eagle_page.gd")
const CAPS := ["SHOOT", "LOW ALT", "CAN UNLKD"] # Lights that burn all over, not just their letters.
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cast magnesium", "Cockpit enamel", "Inner wall", "Side panels", "Phosphate", "Vermilion", "Rescue", "Cadmium", "Maroon", "Khaki",
		"Olive drab", "Orange band", "Guards", "Oxygen green", "Pane edge", "Pink frame", "Primer", "Worn enamel", "Yellow tags", "Unit frame"],
	"casting": ["Anodized sill", "Seat castings", "Floor"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Compass case"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Tan grips", "Shroud", "Legend caps", "Switch boots"],
	"hide": ["Padding", "Head pads"],
	"cloth": ["Satin nylon", "Cushion seam", "Seat cover", "Cover seams", "Blue webbing", "Trim", "Bristles", "Braided sleeve", "Dark strands"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Canopy nuts", "Brass", "Mirror backing", "Bronze rim"],
	"plain": ["Stencil", "Scale", "Stencils", "Instrument dial", "Engraving", "Knobs", "Opal", "White keys", "Channel card", "Lamp glass", "Arc green", "Gunmetal"],
}


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, EagleFaces.new(), Large.new(Picture.new(EagleSystems.new())), "eagle")
	monitors = ["LargeDisplay"]
	engines = 2
	sharp = true
	placards = ["BATTERY", "DISPLAYS", "JET FUEL STARTER", "BRAKE HOLD", "RADAR", "MAP RANGE", "STORM FLOOD", "NIGHT VISION"]
	levers = {"BATT": 0, "START": 2, "BRAKE": 3}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE", "SAM", "LOW ALT"]
	rocker = Vector3(.0326, -.1532, -.6677) # The DATA key.
	rocker_reach = 8
	paints = MADE
	floodlight = Color(2.0, 2.2, 2.2)
	edge_light = Color("d9ffe6")
	tubes = ["Screen LARGE", "Screen KEYPAD", "Screen ENGINES", "Screen STANDBY"]
	bulbs = ["Screen CAUTION"]
	combiner = Color(.12, .17, .17, .08)
	_mount(preload("res://models/interior/eagle_front.glb"), "Panel")
	_mount(preload("res://models/interior/eagle_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/eagle_seat.glb"), "Seat")
	_mount(preload("res://models/interior/eagle_canopy.glb"), "Canopy")
	Craft.even_light(moving["COMPASS"])
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	_dim()

	var atlas := _sheet(Vector2i(1536, 1024))
	for screen: EaglePage in displays.screens:
		screen.mirror = atlas.get_texture()
		screen.mirror_region = EagleFaces.FRAME
	_window("LargeDisplay", "Screen LARGE", LARGE, displays, Rect2(Vector2.ZERO, displays.size)) \
		.material_override.set_shader_parameter("smears", .25) # So wide a glass would hide its text in the morning sun.
	for item in [["Keypad", "KEYPAD", EagleFaces.LINE], ["Engines", "ENGINES", EagleFaces.MONITOR], ["Standby", "STANDBY", EagleFaces.STANDBY],
			["Cautions", "CAUTION", EagleFaces.CAUTIONS]]:
		_window(item[0], "Screen " + item[1], _glass(item[1]), atlas, item[2])
	var hud := _face("CombinerHUD", EagleFaces.GLASS, EagleFaces.FRAME.size / EagleFaces.SCALE, atlas, EagleFaces.FRAME)
	hud.rotation.x = EagleFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, bulb.albedo_color.s, .25 if title == "SHOOT" else .5)
			if title == "GEAR UNSAFE": # The wheel of the gear handle.
				bulb.emission = Color(.24, .012, .004)
			else:
				bulb.albedo_color = bulb.albedo_color.darkened(.8)
	caution.emission = Color.from_hsv(caution.albedo_color.h, caution.albedo_color.s, .5)
	caution.albedo_color = caution.albedo_color.darkened(.8)


# Place on the glass of the large display, in its own pixels. The glass is so wide that only
# the ray through the point tells it.
func _pixel(camera: Camera3D, point: Vector2) -> Vector2:
	var home: Transform3D = get_node("LargeDisplay").global_transform.affine_inverse()
	var eye := home * camera.project_ray_origin(point)
	var way := home.basis * camera.project_ray_normal(point)
	if way.z >= 0:
		return -Vector2.ONE
	var spot := eye - way * eye.z / way.z
	return (Vector2(spot.x / LARGE.x, -spot.y / LARGE.y) + Vector2.ONE * .5) * Vector2(displays.size)


func touch(camera: Camera3D, point: Vector2) -> Vector2i:
	var large := displays as Large
	var at := _pixel(camera, point)
	if at.y >= 0 and at.y < Large.STRIP:
		for i in Large.TAPS.size():
			if Large.Strip.box(Large.TAPS[i]).has_point(at):
				return Vector2i(large.screens.size() + i, 0)
	for side in large.screens.size():
		var window: EaglePage = large.screens[side]
		var share := (at - window.position) / (window.size * window.scale)
		if not window.visible or not Rect2(0, 0, 1, 1).has_point(share):
			continue
		if not window.grand:
			return Vector2i(side, Large.SWAP)
		if window.inside(share) and side != large.chosen:
			return Vector2i(side, Large.PICK)
		var page := window.answer(share)
		return Vector2i(side, RANGE_KEY if page == RANGE_KEY else page - window.page)
	return Vector2i(-1, 0)


## The edge of a window, of a box of the strip, or of the whole glass for side -1.
func outline(camera: Camera3D, side: int) -> PackedVector2Array:
	var large := displays as Large
	var whole := Vector2(displays.size)
	var area := Rect2(Vector2.ZERO, whole)
	if side >= large.screens.size():
		area = Large.Strip.box(Large.TAPS[side - large.screens.size()])
	elif side >= 0:
		area = Rect2(large.screens[side].position, large.screens[side].size * large.screens[side].scale)
	var face: Node3D = get_node("LargeDisplay")
	var line := PackedVector2Array()
	for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN, Vector2.ZERO]:
		var share: Vector2 = (area.position + corner * area.size) / whole - Vector2.ONE * .5
		line.append(camera.unproject_position(face.global_transform * Vector3(share.x * LARGE.x, -share.y * LARGE.y, 0)))
	return line


func _fragile() -> Array:
	return monitors + ["Engines", "Standby"]


func _lit(title: String) -> bool:
	if title == "SHOOT": # Steady once the target is locked.
		return picture.target != null and (not picture.shoot or fposmod(picture.now, .5) < .34)
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	(faces as EagleFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)
	for title: String in CAPS:
		for bulb: StandardMaterial3D in lamps[title]:
			if bulb.emission_energy_multiplier < 1:
				bulb.emission_energy_multiplier = .02


func _dials(_power: bool) -> void:
	_cabin()
	_turn("COMPASS", -picture.heading)
