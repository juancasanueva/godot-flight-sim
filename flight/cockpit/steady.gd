extends Node
## Draws the cockpit relative to the pilot's eye instead of the origin of the map, where
## 32-bit positions shake it. See steady.gdshaderinc. The project's own shaders include
## that file; the engine's material shaders get the same lines here.
const INCLUDE := "#include \"res://flight/cockpit/steady.gdshaderinc\"\n"

static var _patched := {} # Shader by the engine's own shader.
var _parts: Array[GeometryInstance3D] = []
var _asked: Array[BaseMaterial3D] = [] # Waiting for their shader, in order.
var _known := {}
var _pit: Node3D


func _ready() -> void:
	_pit = get_parent()
	add_to_group("_native_shader_source_visualizer")
	RenderingServer.frame_pre_draw.connect(place)


## Find the parts again after the cockpit changed.
func fit() -> void:
	_parts.clear()
	for part: GeometryInstance3D in _pit.find_children("*", "GeometryInstance3D", true, false):
		if part.get_viewport() != _pit.get_viewport(): # Of a picture with its own camera.
			continue
		_parts.append(part)
		for material in _materials(part):
			ask(material)


func _materials(part: GeometryInstance3D) -> Array[Material]:
	var found: Array[Material] = [part.material_override, part.material_overlay]
	if part is MeshInstance3D and part.mesh:
		for i in part.mesh.get_surface_count():
			found.append(part.get_active_material(i))
	return found


## The engine only hands out the shader of a material through this call, which answers
## at the end of the frame.
func ask(material: Material) -> void:
	if material is BaseMaterial3D and not _known.has(material) and DisplayServer.get_name() != "headless":
		_known[material] = true
		_asked.append(material)
		material.inspect_native_shader_code()


func _inspect_shader(shader: RID) -> void:
	if _asked.is_empty():
		return
	var material: BaseMaterial3D = _asked.pop_front()
	if not _patched.has(shader):
		_patched[shader] = steady(RenderingServer.shader_get_code(shader))
	if _patched[shader]:
		RenderingServer.material_set_shader(material.get_rid(), _patched[shader].get_rid())


## The same shader, with its position taken from the eye.
static func steady(code: String) -> Shader:
	var head := code.find("render_mode")
	var body := code.find("void vertex() {")
	if head < 0 or body < 0:
		return null
	head = code.find(";", head) + 1
	body += "void vertex() {".length()
	var shader := Shader.new()
	shader.code = code.substr(0, head) + "\n" + INCLUDE + code.substr(head, body - head) \
		+ "\n\tHOLD_STEADY" + code.substr(body)
	return shader


## Tell every part where the eye is, measured inside the cockpit.
func place() -> void:
	if not _pit.is_visible_in_tree():
		return
	var frames := {_pit: Transform3D.IDENTITY}
	for part in _parts:
		if is_instance_valid(part) and part.is_visible_in_tree():
			var eye: Vector3 = _frame(part, frames).affine_inverse() * _pit.eye
			part.set_instance_shader_parameter("pilot_eye", Vector4(eye.x, eye.y, eye.z, 1))


func _frame(node: Node3D, frames: Dictionary) -> Transform3D:
	if not frames.has(node):
		frames[node] = _frame(node.get_parent(), frames) * node.transform
	return frames[node]
