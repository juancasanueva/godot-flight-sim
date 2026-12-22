extends Node3D
## One aft-facing camera feeds both halves of the convex mirror pair.

const CABIN := 1 << 18
const REFRESH := 1.0 / 15.0

const PLACE := Vector3(.343, .218, -.552) # Of the right mirror.

var rear := SubViewport.new()
var lens := Camera3D.new()
var goggles := ColorRect.new()
var lamps: Array[OmniLight3D] = []
var mirrors_enabled := true
var until_refresh := 0.0

func _ready() -> void:
	rear.name = "RearView"
	rear.size = Vector2i(512, 128)
	rear.gui_disable_input = true
	rear.positional_shadow_atlas_size = 0
	rear.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(rear)
	lens.fov = 30
	lens.near = .25
	lens.cull_mask &= ~CABIN
	rear.add_child(lens)
	for side in [-1, 1]:
		_mount(side)
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(.26 * side, -.17, -.42)
		lamp.light_cull_mask = CABIN
		lamp.light_color = Color("6dc1ff")
		lamp.omni_range = .48
		lamp.light_specular = .18
		lamps.append(lamp)
		add_child(lamp)

	# Process the 3D image below the HUD; the HUD and menus keep their own colors.
	var intensifier := ShaderMaterial.new()
	intensifier.shader = preload("res://flight/cockpit/night_vision.gdshader")
	goggles.name = "NightVision"
	goggles.z_index = -1
	goggles.material = intensifier
	goggles.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(goggles)
	goggles.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	suspend()

func fit(interior: Node3D, mirrors := true, place := PLACE) -> void:
	$Left.position = place * Vector3(-1, 1, 1)
	$Right.position = place
	mirrors_enabled = mirrors
	$Left.visible = mirrors
	$Right.visible = mirrors
	rear.render_target_update_mode = SubViewport.UPDATE_DISABLED
	until_refresh = 0.0
	# The rear camera shares the world but must never see its own display.
	for part in interior.find_children("*", "VisualInstance3D", true, false):
		if not part is Light3D:
			part.layers = CABIN

func sync(camera: Camera3D, dt: float, night: bool, illumination: float, night_vision: bool) -> void:
	goggles.visible = night_vision
	for lamp in lamps:
		lamp.visible = night and illumination > 0
		lamp.light_energy = illumination * .26
	if not mirrors_enabled:
		return
	until_refresh -= dt
	if until_refresh > 0:
		return
	until_refresh = REFRESH
	# Roll with the jet, not the pilot's neck. The viewport breaks 3D inheritance.
	lens.global_transform = Transform3D(global_basis * Basis(Vector3.UP, PI), camera.global_position)
	lens.far = camera.far
	lens.cull_mask = camera.cull_mask & ~CABIN
	if DisplayServer.get_name() != "headless":
		rear.render_target_update_mode = SubViewport.UPDATE_ONCE

func suspend() -> void:
	goggles.hide()
	for lamp in lamps:
		lamp.hide()
	rear.render_target_update_mode = SubViewport.UPDATE_DISABLED
	until_refresh = 0.0

func _mount(side: int) -> void:
	var housing := Node3D.new()
	housing.name = "Left" if side < 0 else "Right"
	housing.position = PLACE * Vector3(side, 1, 1)
	housing.rotation = Vector3(.14, -.24 * side, -.095 * side)
	add_child(housing)
	# A pinned stem joins the back of each mirror to the sloping canopy bow.
	var steel := _finish(Color("738597"), .7)
	var rubber := _finish(Color("121923"), .1)
	_block(housing, Vector3(0, .052, -.02), Vector3(.021, .045, .02), steel)
	_block(housing, Vector3(0, .043, -.012), Vector3(.034, .024, .023), rubber)
	_block(housing, Vector3.ZERO, Vector3(.138, .065, .014), rubber)
	for edge in [-1, 1]:
		var pin := CylinderMesh.new()
		pin.top_radius = .003
		pin.bottom_radius = .003
		pin.height = .004
		pin.radial_segments = 8
		var fastener := _part(housing, pin, steel)
		fastener.rotation.x = PI * .5
		fastener.position = Vector3(edge * .009, .044, 0)
	var glass := QuadMesh.new()
	glass.size = Vector2(.146, .073)
	var silver := ShaderMaterial.new()
	silver.shader = preload("res://flight/cockpit/mirror.gdshader")
	silver.set_shader_parameter("aft", rear.get_texture())
	silver.set_shader_parameter("side", float(side))
	var face := _part(housing, glass, silver)
	face.name = "Glass"
	face.position.z = .008

func _finish(color: Color, metal: float) -> StandardMaterial3D:
	var finish := StandardMaterial3D.new()
	finish.albedo_color = color
	finish.metallic = metal
	finish.roughness = .36
	return finish

func _block(parent: Node3D, at: Vector3, size: Vector3, finish: Material) -> void:
	var box := BoxMesh.new()
	box.size = size
	_part(parent, box, finish).position = at

func _part(parent: Node3D, mesh: Mesh, finish: Material) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.material_override = finish
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(part)
	return part
