extends "res://flight/cockpit/f15.gd"
## F-15EX pilot station: one large touch display below a narrow head-up display and its
## keypad, with an engine display and a standby display at its sides. A plain round bow.
const LOOK_DOWN := .15
const READING := Vector2(33, -.44) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.12, -.341) # Its halves, for the reflection in the canopy.
const MIRRORS := Vector3.ZERO # It has none.
const LARGE := Vector2(.483, .254) # Metres.
const EagleFaces := preload("res://flight/cockpit/eagle_faces.gd")
const Large := preload("res://flight/cockpit/eagle_displays.gd")
const EagleSystems := preload("res://flight/cockpit/eagle_systems.gd")
const EaglePage := preload("res://flight/cockpit/eagle_page.gd")


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, EagleFaces.new(), Large.new(Picture.new(EagleSystems.new())))
	monitors = ["LargeDisplay"]
	engines = 2
	placards = ["BATTERY", "DISPLAYS", "JET FUEL STARTER", "BRAKE HOLD", "RADAR", "MAP RANGE", "STORM FLOOD", "NIGHT VISION"]
	levers = {"BATT": 0, "START": 2, "BRAKE": 3}
	urgent = ["FIRE L", "FIRE R", "AMAD FIRE", "SAM", "LOW ALT"]
	rocker = Vector3(.0356, -.1802, -.657) # The DATA key.
	rocker_reach = 8
	_mount(preload("res://models/interior/eagle_front.glb"), "Panel")
	_mount(preload("res://models/interior/eagle_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/eagle_seat.glb"), "Seat")
	_mount(preload("res://models/interior/eagle_canopy.glb"), "Canopy")
	for coating in coatings:
		coating.set_shader_parameter("brow", Vector3(.115, .11, .6))
		coating.set_shader_parameter("keypad", 0.0)
		coating.set_shader_parameter("ambient", Vector3(.44, .46, .50))

	var atlas := _sheet(Vector2i(1536, 1024))
	for screen: EaglePage in displays.screens:
		screen.mirror = atlas.get_texture()
		screen.mirror_region = EagleFaces.FRAME
	_face("LargeDisplay", Vector3(0, -.341, -.7363), LARGE, displays, Rect2(Vector2.ZERO, displays.size))
	_face("Keypad", Vector3(.014, -.112, -.6602), Vector2(.104, .00867), atlas, EagleFaces.LINE)
	_face("Engines", Vector3(.316, -.388, -.7322), Vector2(.062, .176), atlas, EagleFaces.MONITOR)
	_face("Standby", Vector3(-.318, -.447, -.7322), Vector2(.053, .053), atlas, EagleFaces.STANDBY)
	_window("Cautions", "Screen CAUTION", Vector2(.058, .104), atlas, EagleFaces.CAUTIONS)
	var hud := _face("CombinerHUD", EagleFaces.GLASS, EagleFaces.FRAME.size / EagleFaces.SCALE, atlas, EagleFaces.FRAME)
	hud.rotation.x = EagleFaces.LEAN
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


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


func _lights(power: bool, illumination: float) -> void:
	(faces as EagleFaces).testing = power and displays.screens[0].awake < LAMP_TEST
	super(power, illumination)


func _dials(_power: bool) -> void:
	_cabin()
