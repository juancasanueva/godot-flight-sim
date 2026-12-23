extends Node3D
## One aft-facing camera feeds the convex mirrors: a pair, and one at the crown of some bows.

const CABIN := 1 << 18
const REFRESH := 1.0 / 15.0

const PLACE := Vector3(.343, .218, -.552) # Of the right mirror.
const TILT := Vector3(.14, -.24, -.095)
const GLASS := Vector2(.146, .073)
const CROWN := Vector2(.206, .046)
# Bent mirrors follow the bow: radius of the tall pair and of the crown, its slope and its lean.
# The slope is how far up the arch the pair sits, in radians.
const BEND := Vector2(.250, .480)
const SLOPE := .135
const LEAN := -.13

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

	var crown := _pane(self, 0)
	crown.name = "Crown"
	crown.rotation.x = LEAN
	crown.material_override.set_shader_parameter("shape", Vector2(CROWN.x / CROWN.y, 1))
	crown.material_override.set_shader_parameter("span", Vector2(-.155, .8))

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

## `strip` is the glass of a tall mirror whose frame belongs to the cockpit; without it the
## mirrors come with their own housings. `top` is the place of a third one at the crown.
## `bend` and `slope` describe the bow that carries them. `panes` holds glass of any shape cut
## by the model itself, LEFT, RIGHT and CROWN, which then takes the place of all these.
func fit(interior: Node3D, mirrors := true, place := PLACE, strip := Vector2.ZERO, top := Vector3.ZERO,
		bend := BEND, slope := SLOPE, panes := {}) -> void:
	$Crown.position = top
	$Crown.mesh = _bent(CROWN, bend.y, 0)
	$Crown.rotation.x = LEAN
	$Crown.visible = mirrors and top != Vector3.ZERO
	$Crown.material_override.set_shader_parameter("shape", Vector2(CROWN.x / CROWN.y, 1))
	$Crown.material_override.set_shader_parameter("cut", 1.0)
	for side in [-1, 1]:
		var housing: Node3D = $Left if side < 0 else $Right
		var tall := strip != Vector2.ZERO
		housing.position = place * Vector3(side, 1, 1)
		housing.rotation = Vector3(LEAN, 0, slope * side) if tall else TILT * Vector3(1, side, side)
		for part: MeshInstance3D in housing.get_children():
			part.visible = part.name == "Glass" or not tall
		var glass: MeshInstance3D = housing.get_node("Glass")
		glass.position.z = .008
		var dimensions := strip if tall else GLASS
		if tall:
			glass.mesh = _bent(dimensions, bend.x, side)
		else:
			var flat := QuadMesh.new()
			flat.size = dimensions
			glass.mesh = flat
		var silver := glass.material_override as ShaderMaterial
		silver.set_shader_parameter("shape", Vector2(2 * dimensions.x / dimensions.y, 2) if tall else Vector2(2, 1))
		silver.set_shader_parameter("span", Vector2(-.24, .46) if tall else Vector2(-.26, .95))
		# High on a round bow the glass lies over; what it shows stays level.
		var over := tall and slope > .3
		silver.set_shader_parameter("turn", slope * side if over else 0.0)
		if over:
			silver.set_shader_parameter("span", Vector2(-.16, .5))
		silver.set_shader_parameter("cut", 1.0)
	if not panes.is_empty():
		for title: String in panes:
			_cut(panes[title], $Crown if title == "CROWN" else ($Left if title == "LEFT" else $Right))
		panes.clear()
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
	var face := _pane(housing, side)
	face.name = "Glass"
	face.position.z = .008

func _pane(parent: Node3D, side: int) -> MeshInstance3D:
	var silver := ShaderMaterial.new()
	silver.shader = preload("res://flight/cockpit/mirror.gdshader")
	silver.set_shader_parameter("aft", rear.get_texture())
	silver.set_shader_parameter("side", float(side))
	return _part(parent, QuadMesh.new(), silver)

## Glass that curves along the bow: a tall one on `side`, or a wide one at the crown (0).
func _bent(size: Vector2, radius: float, side: int) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	tool.set_normal(Vector3.BACK)
	var turn := (size.y if side else size.x) / radius
	for step in 17:
		var along := step / 16.0
		var out := Vector2.UP.rotated((along - .5) * turn) * Vector2(1, -1)
		for edge: float in [0.0, 1.0]:
			var reach := radius + (.5 - edge) * (size.x if side else size.y)
			var at := out * reach - Vector2(0, radius)
			# The crown runs left to right; a side one is the same arc on its flank.
			tool.set_uv(Vector2(along, edge))
			if side:
				tool.set_uv(Vector2(.5 + (.5 - edge) * side, along))
				at = Vector2(at.y * side, -at.x)
			tool.add_vertex(Vector3(at.x, at.y, 0))
	return tool.commit()

# The model has the outline of the glass and its frame; the picture is laid over it.
func _cut(pane: MeshInstance3D, holder: Node3D) -> void:
	var crown := holder == $Crown
	var glass: MeshInstance3D = holder if crown else holder.get_node("Glass")
	holder.position = pane.position
	holder.rotation = Vector3.ZERO
	if not crown:
		for part: MeshInstance3D in holder.get_children():
			part.visible = part == glass
		glass.position = Vector3.ZERO
	holder.show()
	var source := pane.mesh.surface_get_arrays(0)
	var corners: PackedVector3Array = source[Mesh.ARRAY_VERTEX]
	var box := AABB(pane.basis * corners[0], Vector3.ZERO)
	for i in corners.size():
		corners[i] = pane.basis * corners[i]
		box = box.expand(corners[i])
	var places := PackedVector2Array()
	for corner in corners:
		places.append(Vector2((corner.x - box.position.x) / box.size.x, (box.end.y - corner.y) / box.size.y))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = corners
	arrays[Mesh.ARRAY_NORMAL] = source[Mesh.ARRAY_NORMAL]
	arrays[Mesh.ARRAY_TEX_UV] = places
	arrays[Mesh.ARRAY_INDEX] = source[Mesh.ARRAY_INDEX]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	glass.mesh = mesh
	var silver := glass.material_override as ShaderMaterial
	silver.set_shader_parameter("cut", 0.0)
	silver.set_shader_parameter("turn", 0.0)
	silver.set_shader_parameter("shape", Vector2(box.size.x / box.size.y, 1) if crown else Vector2(2 * box.size.x / box.size.y, 2))
	silver.set_shader_parameter("span", Vector2(-.155, .8) if crown else Vector2(-.24, .46))
	pane.free()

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
