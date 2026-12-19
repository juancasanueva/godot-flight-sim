extends Node3D
## Hangar-only equipment. Amount is absolute so reversing or seeking a shot
## never accumulates travel or leaves a gap between a tire and its stops.

const FLOOR_Y := -2.0
const ROLLER := .073
# Port clearances measured at the forward seat: rail over the chine, then
# inner edge of the landing next to the sill. The Hornet has a broad LEX.
const CLEARANCE := {
	"Falcon": Vector2(.92, .57), "Bundled": Vector2(.92, .62),
	"Barak": Vector2(.92, .57),
	"Flagon": Vector2(.83, .48),
	"Warthog": Vector2(.88, .61),
	"Raptor": Vector2(1.06, .57),
	"Lightning": Vector2(.94, .72),
	"Widow": Vector2(.95, .60),
	"Kurnass": Vector2(.90, .56),
	"Typhoon": Vector2(.96, .54),
	"Mirage": Vector2(.91, .49),
	"Gripen": Vector2(.88, .54),
	"Felon": Vector2(1.01, .68),
	"Hornet": Vector2(1.11, .56), "Tomcat": Vector2(1.0, .66),
	"Eagle": Vector2(.83, .58), "Strike": Vector2(.83, .58),
	"Flanker": Vector2(1.04, .72), "Fulcrum": Vector2(.89, .51)
}

var ladder := MeshInstance3D.new()
var chocks := Node3D.new()
var _foot: Vector3
var _seats: Array[Vector3] = []
var _yellow := _finish("ffb621", .28)
var _rubber := _finish("1c232a", .02)
var _alloy := _finish("aab6bc", .72)
var _surfaces := {}


func _ready() -> void:
	ladder.name = "BoardingLadder"
	chocks.name = "WheelChocks"
	add_child(ladder)
	add_child(chocks)


func fit(trim: Node3D) -> void:
	var model: String = trim.airframe if trim.local_body else "Bundled"
	var seat := to_local(trim.pilot.global_position)
	var clear: Vector2 = CLEARANCE[model]
	var seat_height := seat.y - FLOOR_Y - ROLLER
	var run := .33 * seat_height
	var landing_below_seat := .18 if model in ["Hornet", "Eagle", "Strike"] else .12
	var rise := seat_height - landing_below_seat
	# Board just aft of the Typhoon's foreplane.
	var offset := .39 if model == "Typhoon" else -.08
	_foot = Vector3(-clear.x - run, FLOOR_Y + ROLLER, seat.z + offset)
	ladder.mesh = _stairs(Vector3(run, rise, 0), clear.x - clear.y)
	for piece in chocks.get_children():
		piece.free()
	_seats.clear()
	for leg in trim.gear.get_children():
		var wheel: MeshInstance3D = leg.wheel
		var tire := (global_transform.affine_inverse() * wheel.global_transform) * wheel.get_aabb()
		_brace(tire)
	pose(1.0)


func pose(amount: float) -> void:
	var travel := 1.0 - clampf(amount, 0, 1)
	visible = amount > 0
	# Unhook the landing, tip the frame out on its rollers and roll it away.
	ladder.position = _foot + Vector3.LEFT * (
		.45 * smoothstep(0, .28, travel) + 2.8 * smoothstep(.34, 1, travel))
	ladder.rotation.z = 1.68 * smoothstep(.16, .86, travel)
	ladder.transparency = smoothstep(.72, 1, travel)
	var release := .38 * smoothstep(.1, .52, travel)
	var pull := 2.2 * smoothstep(.42, 1, travel)
	for i in _seats.size():
		var wedge := chocks.get_child(i) as MeshInstance3D
		var seat := _seats[i]
		var side := -1 if seat.x < -.5 else 1
		wedge.position = seat + Vector3(side * pull, 0, release if i % 2 else -release)
		wedge.transparency = smoothstep(.72, 1, travel)


func _brace(tire: AABB) -> void:
	# A twin nose is one wheel mesh. Span both tires with one striped bar.
	var radius := tire.size.y * .5
	var width := maxf(.28, tire.size.x + .10)
	var height := radius * .51
	var slope := .8 # horizontal run per unit rise
	# Solve for the near face tangent to the circular tire cross section.
	var offset := radius * sqrt(1 + slope * slope) - slope * (radius - height)
	var body := PrismMesh.new()
	for i in 5:
		body.size = Vector3(2 * height * slope, height, width / 5)
		_part(body, _rubber if i % 2 else _yellow,
			Vector3((i - 2) * width / 5, height / 2, 0), Basis(Vector3.UP, PI / 2))
	# Recessed pull eyes visible on the end faces.
	for end: int in [-1, 1]:
		var pin := Vector3(end * width / 2, height * .38, 0)
		_tube(pin, pin + Vector3.RIGHT * end * .004, height * .20, _rubber)
		_tube(pin, pin + Vector3.RIGHT * end * .006, height * .10, _alloy)
	var mesh := _finish_mesh()
	for direction: int in [-1, 1]:
		var wedge := MeshInstance3D.new()
		wedge.mesh = mesh
		chocks.add_child(wedge)
		var center := tire.get_center()
		_seats.append(Vector3(center.x, FLOOR_Y, center.z + direction * offset))


func _stairs(top: Vector3, reach: float) -> ArrayMesh:
	var count := roundi(top.y / .285)
	for i in range(1, count + 1):
		var step := top * (float(i) / count)
		var depth := .14 + (reach if i == count else 0.0)
		var middle := step + Vector3.RIGHT * (depth - .14) * .5
		_box(middle, Vector3(depth, .036, .50), _alloy)
		_box(middle + Vector3.UP * .019, Vector3(depth - .02, .006, .44), _rubber)
		# Raised anti-slip ribs catch the light on the leading edge.
		for j in 3:
			_box(step + Vector3(-.045 + j * .025, .023, 0), Vector3(.009, .004, .42), _alloy)
	for side: int in [-1, 1]:
		var foot := Vector3(0, 0, side * .255)
		var end := foot + top
		var outward := Vector3.BACK * side
		_tube(foot, end, .034, _yellow)
		_tube(foot, foot + outward * .052, ROLLER, _rubber)
		_tube(foot, foot + outward * .057, .039, _alloy)
		_tube(foot, foot + outward * .061, .016, _rubber)
		for i in range(1, count + 1):
			var bolt := foot + top * (float(i) / count)
			_tube(bolt, bolt + outward * .04, .013, _alloy)
		for band in [0.09, 0.14, 0.65, 0.70]:
			var start: Vector3 = foot + top * band
			_tube(start, start + top.normalized() * .065, .035, _rubber)
		# Return the grab rails to the platform, with black grip sleeves.
		var length := reach + .025
		var corner := end + Vector3.UP * .355
		var inner := end + Vector3.RIGHT * length
		_tube(end, inner, .030, _yellow)
		_tube(end, corner, .024, _yellow)
		_tube(end + Vector3.UP * .06, corner - Vector3.UP * .035, .028, _rubber)
		_tube(corner, corner + Vector3(.06, .06, 0), .024, _yellow)
		_tube(corner + Vector3(.06, .06, 0), corner + Vector3(length - .06, .06, 0), .024, _yellow)
		_tube(corner + Vector3(length - .06, .06, 0), inner + Vector3.UP * .355, .024, _yellow)
		_tube(inner, inner + Vector3.UP * .355, .024, _yellow)
	return _finish_mesh()


# Batch each rigid assembly by finish, rather than one draw per bolt or tread.
func _part(mesh: Mesh, paint: Material, point: Vector3, axes := Basis.IDENTITY) -> void:
	if not _surfaces.has(paint):
		var surface := SurfaceTool.new()
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		_surfaces[paint] = surface
	_surfaces[paint].append_from(mesh, 0, Transform3D(axes, point))


func _box(center: Vector3, size: Vector3, paint: Material) -> void:
	var box := BoxMesh.new()
	box.size = size
	_part(box, paint, center)


func _tube(a: Vector3, b: Vector3, radius: float, paint: Material) -> void:
	var tube := CylinderMesh.new()
	tube.radial_segments = 12
	tube.rings = 0
	tube.top_radius = radius
	tube.bottom_radius = radius
	tube.height = a.distance_to(b)
	_part(tube, paint, (a + b) / 2, Basis(Quaternion(Vector3.UP, a.direction_to(b))))


func _finish_mesh() -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for paint in _surfaces:
		var surface: SurfaceTool = _surfaces[paint]
		surface.set_material(paint)
		surface.commit(mesh)
	_surfaces.clear()
	return mesh


func _finish(hex: String, metallic: float) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(hex)
	paint.metallic = metallic
	paint.roughness = .78 if metallic < .1 else .44
	return paint
