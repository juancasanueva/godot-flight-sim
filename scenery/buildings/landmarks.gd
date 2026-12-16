extends RefCounted
## Original silhouettes traced in metres over the Presidio and downtown insets.
## Use the same tapered sections for rendering and aircraft clearance as the city.

const HOME := Vector2(7772, 4622)
const DOME := Vector2(2629, 1889)
const STONE := Color(0.78, 0.54, 0.33, 0)
const CREAM := Color(0.88, 0.76, 0.55, 0)
const TILE := Color(0.41, 0.17, 0.09, 0)
const GREEN := Color(0.026, 0.12, 0.087, 0)
const STEEL := Color(0.09, 0.12, 0.14, 0)
const CLAY := Color(0.54, 0.25, 0.12, 0)
const CHALK := Color(0.94, 0.91, 0.83, 0)

# First vertex of the four sealed DataSF shells replaced by open structures.
const REPLACED := [Vector2(7868.5, 4525.5), Vector2(2638.75, 1864.25),
	Vector2(2640.75, 1775.5), Vector2(2605.25, 1922)]

var _mesh
var _base: float


func _ring(p: Vector2, radius: float, count: int) -> PackedVector2Array:
	var result := PackedVector2Array()
	for i in count:
		result.append(p + Vector2.from_angle(i * TAU / count) * radius)
	return result


func _round(p: Vector2, y: float, radius: float, top: float, h: float, color: Color, sides := 12) -> void:
	_mesh.extrude(_ring(p, radius, sides), _base+y, h, color, _ring(p, top, sides), 0)


func _bar(a: Vector2, b: Vector2, y: float, w: float, h: float, color: Color) -> void:
	var size := Vector2(a.distance_to(b), w) * 0.5
	var rect = _mesh.rectangle((a+b)*0.5, size, (b-a).angle())
	_mesh.extrude(rect, _base+y, h, color, rect, 0)


func palace(bay: Node3D, patch, material: ShaderMaterial) -> void:
	_mesh = patch
	_base = bay.height_at(DOME.x, DOME.y)
	# Octagonal pier groups around an open rotunda, with paired tapered shafts.
	for i in 8:
		var axis := Vector2.from_angle((i + 0.5) * TAU / 8 - 0.16)
		var foot := DOME + axis * 21
		_round(foot, -1, 5, 4.7, 5, STONE, 8)
		_round(foot, 4, 3.8, 3.5, 21, STONE, 8)
		for side in [-1, 1]:
			var p: Vector2 = foot + 3.3 * axis + axis.orthogonal() * (2 * side)
			_round(p, 3, 1.55, 1.22, 19, CREAM)
			_round(p, 22, 1.36, 2.0, 2, STONE)
		_round(foot, 24, 5, 6, 3, CREAM, 8)
	_round(DOME, 26, 26, 27, 2, STONE, 48)
	_round(DOME, 28, 26, 26, 4, CREAM, 48)
	_round(DOME, 32, 27, 27, 0.8, STONE, 48)
	for i in 10:
		var a := i * PI / 20
		var b := (i+1) * PI / 20
		_round(DOME, 32.8 + 13*sin(a), 25*cos(a), maxf(0.1,25*cos(b)), 13*(sin(b)-sin(a)), TILE, 48)
	_round(DOME, 45.7, 2.7, 1.5, 1.4, CREAM)
	# Curving colonnades along the lagoon.
	for side in [-1, 1]:
		var previous := DOME
		for i in 10:
			var t := i / 9.0
			var p := DOME + Vector2(-23 - 13*sin(t*PI) + 35*t*t, side*(20+79*t)).rotated(-0.15)
			_round(p, -1, 2.4, 2.4, 4, STONE)
			_round(p, 3, 1.45, 1.05, 12, CREAM)
			_round(p, 15, 1.3, 2.3, 1.5, STONE)
			if i:
				_bar(previous, p, 16, 5, 2.5, STONE)
				_bar(previous, p, 18.5, 5.6, 0.7, CREAM)
			previous = p
	patch.install(bay, material, "PalaceOfFineArts")


func park(bay: Node3D, patch, material: ShaderMaterial) -> void:
	_mesh = patch
	_base = bay.height_at(HOME.x, HOME.y) + 2.0
	var field := PackedVector2Array([Vector2(7756,4604), Vector2(7843,4545),
		Vector2(7888,4590), Vector2(7891,4654), Vector2(7845,4683), Vector2(7760,4642),
		Vector2(7751,4631), Vector2(7750,4615)])
	patch.extrude(field, _base-4, 4, Color(0.065,0.22,0.055,0), field, 0)
	var second := HOME + Vector2(39,-3)
	_round(HOME + Vector2(20,-1.5), 0.05, 28, 28, 0.08, CLAY, 36)
	var grass = patch.rectangle((HOME+second)*0.5, Vector2(11.9,11.9), PI/4-0.077)
	patch.extrude(grass, _base+0.14, 0.08, GREEN, grass, 0)
	_round(HOME + Vector2(19,-1.4), 0.22, 3, 3, 0.12, CLAY)
	for target in [field[1], field[4]]:
		var foul := HOME.direction_to(target)
		_bar(HOME, HOME+foul*31, 0.18, 3.2, 0.06, CLAY)
		_bar(HOME, target, 0.25, 0.5, 0.08, CHALK)
		_round(target, 0, 0.35, 0.35, 28, Color(1,0.67,0.01,0))
	for base in [HOME, second, HOME+Vector2(18,-21), HOME+Vector2(21,18)]:
		_round(base, 0.29, 1.0, 1.0, 0.15, CHALK, 4)
	# Mitre adjacent banks so every seating row meets its neighbour on the bend.
	for i in 8:
		var a := field[i]
		var b := field[(i+1)%8]
		var start := _mitre(field, i)
		var end := _mitre(field, (i+1)%8)
		var bleachers := i in [1,2,3]
		_bar(a, b, -4, 1, 7, GREEN)
		for j in (6 if bleachers else 16):
			var inner := 0.5 + 2.55*j
			var outer := inner + 2.55
			var row := PackedVector2Array([a+start*outer, b+end*outer, b+end*inner, a+start*inner])
			var color := STEEL if j % 6 == 5 else GREEN
			patch.extrude(row, _base-4, 7+j*1.72, color, row, 0)
		if bleachers:
			continue
		var left := a + start*42
		var right := b + end*42
		_bar(left, right, -4, 5, 35, Color(0.47,0.18,0.086,0.19))
		var roof := PackedVector2Array([a+start*45, b+end*45, b+end*25, a+start*25])
		patch.extrude(roof, _base+32, 1, STEEL, roof, 0)
		var ribs := ceili(left.distance_to(right)/9)
		for j in ribs:
			var t := (j + 0.5) / ribs
			var pillar := left.lerp(right, t)
			_round(pillar, -3, 1, 1, 35, CREAM, 6)
			_bar(pillar, (a+start*25).lerp(b+end*25, t), 33, 0.6, 0.7, CREAM)
	for p in [Vector2(7794,4680), Vector2(7720,4644), Vector2(7720,4584),
			Vector2(7794,4527), Vector2(7890,4563), Vector2(7906,4639)]:
		_round(p, -1, 1.2, 0.7, 47, STEEL)
		_bar(p-Vector2(0,7), p+Vector2(0,7), 45, 1.3, 4, CHALK)
	_bar(Vector2(7860,4536), Vector2(7901,4577), 0, 4, 37, STEEL)
	_bar(Vector2(7858,4538), Vector2(7899,4579), 18, 0.6, 16, Color(0.04,0.24,0.36,0))
	patch.install(bay, material, "OraclePark")


func _mitre(field: PackedVector2Array, i: int) -> Vector2:
	var before := field[i-1].direction_to(field[i]).orthogonal()
	var after := field[i].direction_to(field[(i+1)%8]).orthogonal()
	return (before+after) / (1.0+before.dot(after))
