extends Node3D
## Hangar-only turbine stages; the nozzle petals and plume remain aircraft-owned.

# Radius and recess in metres, measured inside the exhaust liners. The
# Strike has a particularly narrow throat behind its articulated petals.
const LINERS := {
	"Pacific": Vector2(.53, .59),
	"Falcon": Vector2(.385, .47),
	"Barak": Vector2(.385, .47),
	"Hornet": Vector2(.294, .36),
	"Eagle": Vector2(.47, .55),
	"Strike": Vector2(.30, .32),
	"Tomcat": Vector2(.45, .55),
	"Flanker": Vector2(.36, .44),
	"Fulcrum": Vector2(.33, .39),
	"Flagon": Vector2(.34, .42),
	"Warthog": Vector2(.42, .22),
	"Raptor": Vector2(.18, .49),
	"Lightning": Vector2(.36, .41),
	"Widow": Vector2(.145, .29),
	"Kurnass": Vector2(.35, .41),
	"Typhoon": Vector2(.242, .27),
	"Mirage": Vector2(.37, .39),
	"Rafale": Vector2(.27, .33),
	"Gripen": Vector2(.27, .34),
	"Fishbed": Vector2(.33, .56),
	"Felon": Vector2(.34, .42),
}
const BLADES := 18
var rotors: Array[MeshInstance3D] = []
var center: Vector3
var eye: Vector3
var fov := 28.0

var metal := ShaderMaterial.new()
var wheel: ArrayMesh
var case_mesh: ArrayMesh


func fit(effects: Node3D) -> void:
	for child in get_children():
		child.free()
	rotors.clear()
	if not wheel:
		metal.shader = preload("res://flight/director/turbine.gdshader")
		wheel = _wheel()
		case_mesh = _casing()
	var model: String = effects.trim.airframe if effects.trim.local_body else "Pacific"
	var liner: Vector2 = LINERS[model]
	var plume: MeshInstance3D = effects.plume
	var outlet: Vector3 = plume.global_position - Vector3.BACK * plume.mesh.size.z * .5
	center = outlet - Vector3.BACK * liner.y
	var sleeve: Vector2 = effects.nozzles.SLEEVES[model]
	eye = outlet + Vector3(-.72, -.24, 5.9) * maxf(liner.x, sleeve.y * .64)
	for i in (2 if effects.trim.twin else 1):
		var casing := MeshInstance3D.new()
		casing.mesh = case_mesh
		add_child(casing)
		casing.global_position = Vector3(center.x if i == 0 else -center.x, center.y, center.z)
		casing.scale = Vector3.ONE * liner.x
		var rotor := MeshInstance3D.new()
		rotor.mesh = wheel
		casing.add_child(rotor)
		rotors.append(rotor)
	pose(0.0)


func pose(seconds: float) -> void:
	# Integrate the ramp analytically so cuts and repeated starts always agree.
	# Hold a readable apparent shaft speed to avoid strobing at 30 fps.
	var ramp := minf(seconds, 1.8)
	var angle := 4.8 * (ramp * ramp / 3.6 + seconds - ramp)
	for rotor in rotors:
		rotor.rotation.z = angle
	metal.set_shader_parameter("ignition", smoothstep(.7, 1.95, seconds))


func _surface() -> SurfaceTool:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(metal)
	return tool


func _casing() -> ArrayMesh:
	var tool := _surface()
	_lathe(tool, [
		Vector2(0, -.22), Vector2(.94, -.22), Vector2(.94, .08),
		Vector2(.96, .12), Vector2(.99, .12), Vector2(1, .10), Vector2(1, -.22)
	], ["15181f", "373c43", "968677", "51433b", "b2a399", "302926"])
	tool.generate_normals()
	return tool.commit()


func _wheel() -> ArrayMesh:
	var tool := _surface()
	# Short, stepped bearing housing and a rounded spinner.
	_lathe(tool, [
		Vector2(0, .34), Vector2(.09, .32), Vector2(.17, .265), Vector2(.23, .17),
		Vector2(.235, .13), Vector2(.26, .13), Vector2(.275, .11), Vector2(.275, .09),
		Vector2(.31, .09), Vector2(.33, .075), Vector2(.33, -.16)
	], ["494c54", "454954", "363b44", "17181d", "918879", "cbc1a5", "28232a", "524f4c", "988775", "332d2b"])
	for i in BLADES:
		var step := TAU / BLADES
		var angle := step * i
		for row in 9:
			var a := row / 9.0
			var b := (row + 1) / 9.0
			# Twist the airfoil as it sweeps outwards and roll the polished lip.
			for j in 6:
				var u := j / 6.0
				var v := (j + 1) / 6.0
				tool.set_color(Color("939fa8" if j == 0 else "465466").srgb_to_linear())
				_quad(tool, _blade(angle, a, u), _blade(angle, a, v), _blade(angle, b, v), _blade(angle, b, u))
	tool.generate_normals()
	return tool.commit()


func _blade(angle: float, span: float, chord: float) -> Vector3:
	var r := lerpf(.32, .93, span)
	var theta := angle + .42 * span * span + chord * TAU / BLADES * .82
	var z := .066 - .19 * chord * chord - .03 * span
	return Vector3(r * cos(theta), r * sin(theta), z)


func _lathe(tool: SurfaceTool, profile: Array, colors: Array) -> void:
	for j in colors.size():
		var a: Vector2 = profile[j]
		var b: Vector2 = profile[j + 1]
		tool.set_color(Color(colors[j]).srgb_to_linear())
		for i in 64:
			var p := Vector3.RIGHT.rotated(Vector3.BACK, TAU * i / 64)
			var q := Vector3.RIGHT.rotated(Vector3.BACK, TAU * (i + 1) / 64)
			_quad(tool, p * a.x + Vector3.BACK * a.y, q * a.x + Vector3.BACK * a.y,
				q * b.x + Vector3.BACK * b.y, p * b.x + Vector3.BACK * b.y)


func _quad(tool: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	if a != b:
		tool.add_vertex(a)
		tool.add_vertex(b)
		tool.add_vertex(c)
	tool.add_vertex(a)
	tool.add_vertex(c)
	tool.add_vertex(d)
