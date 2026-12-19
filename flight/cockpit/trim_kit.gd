extends RefCounted
## Static fittings are built once when mounting a cockpit. Work in millimeters
## relative to each panel, with +Z pointing out of its face.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const SEAL := Color("0d131b")
const DARK := Color("26313e")
const NICKEL := Color("768695")
const STEEL := Color("b4c2c9")
const INK := Color("ececd6")
const AMBER := Color("ffac36")
const RED := Color("db4826")

enum Type { ROTARY, KEYS, GUARDS }
# Finish, luminous enamel, sight height, shoulder station, shoulder drop, controls.
const STATIONS := {
	"Hornet": ["364858", "78ffbd", 78, 370, 152, Type.KEYS],
	"Eagle": ["475f76", "86d4ff", 46, 267, 137, Type.KEYS],
	"Strike": ["595743", "ffb95a", 61, 212, 111, Type.ROTARY],
	"Tomcat": ["516766", "ffe5ae", 83, 211, 144, Type.GUARDS],
	"Flanker": ["387476", "a7ffe3", 65, 244, 138, Type.ROTARY],
	"Fulcrum": ["418785", "ffd47a", 73, 321, 142, Type.GUARDS],
	"Flagon": ["3a7e75", "ffc049", 88, 229, 140, Type.ROTARY],
	"Warthog": ["585e48", "ffbd52", 86, 346, 149, Type.GUARDS],
	"Raptor": ["303d4a", "97ffe8", 43, 376, 146, Type.KEYS],
	"Felon": ["38616b", "8ae6d5", 57, 293, 137, Type.KEYS],
	"Lightning": ["3f5366", "87e1fa", 34, 222, 138, Type.KEYS],
	"Widow": ["494b5a", "ffcd8b", 50, 369, 143, Type.ROTARY],
	"Kurnass": ["525658", "ffab47", 74, 284, 137, Type.GUARDS],
	"Typhoon": ["374351", "86e2cf", 51, 330, 142, Type.KEYS],
	"Mirage": ["394753", "8fffc1", 63, 326, 146, Type.ROTARY],
	"Gripen": ["354a4b", "8fffc8", 56, 312, 151, Type.KEYS],
}

var finish: Color
var enamel: Color
var panel := Transform3D.IDENTITY
var vertices := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var indices := PackedInt32Array()
var cube := BoxMesh.new().get_mesh_arrays()
var barrel: Array

func _init(id: String) -> void:
	var cylinder := CylinderMesh.new()
	cylinder.radial_segments = 16
	cylinder.rings = 0
	barrel = cylinder.get_mesh_arrays()
	var station: Array = STATIONS[id]
	finish = Color(station[0])
	enamel = Color(station[1])
	_sight(Aircraft.LABELS[id].to_upper(), station[2])
	for s in [-1, 1]:
		_shoulder(s, station[3], station[4], station[5])
		_console(s, station[5])

func build() -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func bezel(at: Vector2, width: float, height: float, round_face: bool) -> void:
	panel = Transform3D(Basis.IDENTITY, Vector3(at.x*1000, at.y*1000, -582))
	var half_w := width*500
	var half_h := height*500
	if round_face:
		for i in 48:
			var a := i*TAU/48
			var r := half_w+1
			var x := -sin(a)*r
			var y := cos(a)*r
			if _over_switches(x, y):
				continue
			_box(x, y, -3, r*.134, 5, 8, DARK, a)
			_box(x, y, 1, 1.6, 5 if i%4 == 0 else 2, 1.5, enamel if i%4 == 0 else NICKEL, a)
	else:
		for s in [-1, 1]:
			for t in [-1, 1]:
				var x: float = s*(half_w+1)
				var y: float = t*(half_h+1)
				if _over_switches(x, y):
					continue
				_box(x-s*7, y, -8, 16, 2, 18, NICKEL)
				_box(x, y-t*8, -8, 2, 14, 18, NICKEL)
				_box(x-s*3, y, 1, 7, 2, 1, enamel)

func dial_cap(at: Vector2, radius: float) -> void:
	panel = Transform3D(Basis.IDENTITY, Vector3(at.x*1000, at.y*1000, -587))
	var r := radius*1000-4
	if absf(panel.origin.x) - r < 160:
		return
	var angle := sin(at.x*91)
	_disc(0, 0, 0, r*.86, 2, finish)
	_box(-sin(angle)*r*.5, cos(angle)*r*.5, 1, 2.5, r, 2, enamel, angle)

# Leave a margin for the live center switch bank.
func _over_switches(x: float, y: float) -> bool:
	return absf(x + panel.origin.x) < 166 and y + panel.origin.y < -331

func _sight(model: String, height: float) -> void:
	panel = Transform3D(Basis.IDENTITY, Vector3(0, -141, -634))
	_box(0, 0, -23, 211, 35, 54, SEAL)
	_box(0, 0, 5, 194, 31, 5, finish)
	_box(0, 0, 8, 92, 23, 3, SEAL)
	_label(model, 0, 0, 10, 15, INK)
	for s in [-1, 1]:
		# Pivoting supports leave the center of the combiner open.
		var x: int = 107*s
		var cant: float = s * .18
		_box(x, height*.5-10, -20, 19, height+17, 44, DARK, cant)
		_box(x, height*.5-10, 3, 10, height, 3, finish, cant)
		_box(x, height*.5-10, 5, 2, height-14, 2, NICKEL, cant)
		_bolt(x-s*height*.08, height-17, 6)
		_disc(x+4*s, -6, 5, 16, 8, SEAL)
		_disc(x+4*s, -6, 10, 12, 4, NICKEL)
		_disc(x+4*s, -6, 13, 9, 3, DARK)
		_bolt(x+4*s, -6, 15)
		_bolt(89*s, 0, 8)
		for j in 5:
			_box(s*(53+j*6), 0, 9, 3, 16, 3, SEAL, -.22*s)
		_box(s*66, 12, 9, 31, 2, 2, enamel)

func _shoulder(s: int, station: int, drop: int, kind: Type) -> void:
	panel = Transform3D(Basis.IDENTITY, Vector3(station*s, -drop, -598))
	_box(0, -7, -40, 154, 68, 74, DARK)
	if station >= 300:
		_box(0, -45, -48, 132, 50, 45, DARK)
	_box(0, 23, -29, 162, 9, 69, SEAL)
	_box(0, 20, 6, 157, 2, 3, NICKEL)
	_box(0, -2, -3, 152, 49, 13, finish)
	_box(0, -3, 4, 125, 40, 4, SEAL)
	for k in [-1, 1]:
		_bolt(k*69, 9, 4)
		_bolt(k*69, -14, 4)
	match kind:
		Type.ROTARY:
			_dial(-38, -4, 6, -.78)
			_dial(38, -4, 6, .48)
			_label("VHF" if s < 0 else "UHF", 0, 6, 7, 11, INK)
			for i in 4:
				_box(-12+i*8, -9, 7, 5, 5, 2, enamel if i < 2 else finish)
		Type.GUARDS:
			_label("FUEL" if s < 0 else "HYD", -34, 7, 7, 12, INK)
			_box(-34, -9, 10, 39, 13, 8, RED)
			_box(-34, -6, 14, 31, 2, 2, AMBER)
			for x in [0, 22, 44]:
				_toggle(x, -6, 6, x == 22)
		Type.KEYS:
			_label("COM" if s < 0 else "NAV", -39, 4, 7, 11, INK)
			_box(-39, -9, 7, 26, 3, 2, enamel)
			for i in 3:
				var x := i*25-6
				_box(x, -3, 9, 21, 28, 8, finish)
				_box(x, 8, 14, 15, 2, 2, enamel if i == 0 else NICKEL)
				_label(str(i+1), x, -5, 14, 13, INK)

func _console(s: int, kind: Type) -> void:
	var legends := ["AUDIO", "TRIM", "FUEL"] if s < 0 else ["RADIO", "IFF", "AIR"]
	for i in 3:
		panel = Transform3D(Basis(Vector3.RIGHT, -PI*.5), Vector3(430*s, -379, -485+i*169))
		_box(0, 0, -4, 76, 165, 12, finish)
		_box(0, 0, 3, 68, 155, 4, SEAL)
		_label(legends[i], 0, 61, 6, 13, INK)
		_box(0, 46, 6, 57, 2, 2, enamel)
		_bolt(-28, -69, 6)
		_bolt(28, -69, 6)
		_dial(0, 18, 5, (i-.8)*s)
		for k in [-1, 1]:
			_toggle(k*14, -33, 5, k == s)
			_box(k*28, -32, 12, 3, 41, 16, NICKEL if kind != Type.GUARDS else AMBER)

func _bolt(x: float, y: float, z: float) -> void:
	_disc(x, y, z, 5, 2, SEAL)
	_disc(x, y, z+1, 4, 2, STEEL)
	_box(x, y, z+2, 6, 1.5, 1, DARK, .72 if x > 0 else -.72)

func _dial(x: float, y: float, z: float, angle: float) -> void:
	_disc(x, y, z+2, 16, 4, NICKEL)
	_disc(x, y, z+8, 13, 10, SEAL)
	for i in 16:
		var a := i*PI/8
		_box(x-13*sin(a), y+13*cos(a), z+9, 2, 2, 9, finish, a)
		if i not in [6, 7, 8, 9, 10]:
			_box(x-18*sin(a), y+18*cos(a), z+1, 1.6, 4, 2, INK if i%4 == 0 else NICKEL, a)
	_disc(x, y, z+13, 11, 3, DARK)
	_box(x-6*sin(angle), y+6*cos(angle), z+15, 3, 11, 2, enamel, angle)

func _toggle(x: float, y: float, z: float, down: bool) -> void:
	_disc(x, y, z+2, 9, 5, NICKEL)
	_disc(x, y, z+5, 7, 2, DARK)
	var sign_y := -1 if down else 1
	var tilt := Basis(Vector3.RIGHT, -.52*sign_y)
	_disc(x, y+5*sign_y, z+12, 3, 21, STEEL, tilt)
	_disc(x, y+10*sign_y, z+20, 5, 11, AMBER if down else INK, tilt)

func _label(text: String, x: float, y: float, z: float, size: float, tint: Color) -> void:
	var letters := TextMesh.new()
	letters.text = text
	letters.font_size = 32
	letters.pixel_size = size/32
	letters.depth = 0
	_append(letters.get_mesh_arrays(), Vector3(x,y,z), Basis.IDENTITY, Vector3.ONE, tint)

func _box(x: float, y: float, z: float, w: float, h: float, d: float, tint: Color, tilt := 0.0) -> void:
	_append(cube, Vector3(x,y,z), Basis(Vector3.BACK, tilt), Vector3(w,h,d), tint)

func _disc(x: float, y: float, z: float, r: float, h: float, tint: Color, tilt := Basis.IDENTITY) -> void:
	_append(barrel, Vector3(x,y,z), tilt * Basis(Vector3.RIGHT, PI*.5), Vector3(2*r,h*.5,2*r), tint)

func _append(source: Array, at: Vector3, rotation: Basis, size: Vector3, tint: Color) -> void:
	var offset := vertices.size()
	var axes := panel.basis * rotation
	var pose := Transform3D(axes.scaled_local(size), panel * at)
	for v in source[Mesh.ARRAY_VERTEX]:
		vertices.append((pose * v) * .001)
		colors.append(tint)
	# Scale does not affect axis-aligned box faces or circular barrel normals.
	for n in source[Mesh.ARRAY_NORMAL]:
		normals.append(axes * n)
	for i in source[Mesh.ARRAY_INDEX]:
		indices.append(offset + i)
