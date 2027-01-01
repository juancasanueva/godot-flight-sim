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
	"Rafale": Vector2(.95, .55),
	"Gripen": Vector2(.88, .54),
	"Fishbed": Vector2(.80, .49),
	"Felon": Vector2(1.01, .68),
	"Hornet": Vector2(1.11, .56), "Tomcat": Vector2(1.0, .66),
	"Eagle": Vector2(.83, .58), "Strike": Vector2(.83, .58),
	"Flanker": Vector2(1.04, .72), "Fulcrum": Vector2(.89, .51)
}

# Shapes with worn surfaces that the ladder and the chocks are put together from.
const PARTS := preload("res://models/hangar/vehicles/boarding.glb")
const CHOCK_HEIGHT := .16
const CHOCK_WIDTH := .36
const STEP_DEPTH := .60 # Of the landing as modelled.
const SIDES := 16 # Of a round bar.

var ladder := MeshInstance3D.new()
var chocks := Node3D.new()
var _foot: Vector3
var _seats: Array[Vector3] = []
var _shapes := {}
var _paint: Material
var _surface: SurfaceTool
var _bars: SurfaceTool


func _ready() -> void:
	ladder.name = "BoardingLadder"
	chocks.name = "WheelChocks"
	add_child(ladder)
	add_child(chocks)
	var kit := PARTS.instantiate()
	for part: MeshInstance3D in kit.find_children("*", "MeshInstance3D", true, false):
		_shapes[String(part.name)] = part.mesh
		_paint = part.mesh.surface_get_material(0)
	kit.free()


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
		for rope: MeshInstance3D in wedge.get_children():
			rope.transparency = wedge.transparency


func _brace(tire: AABB) -> void:
	# A twin nose is one wheel mesh. Span both tires with one ribbed bar.
	var radius := tire.size.y * .5
	var width := maxf(.28, tire.size.x + .10)
	var height := radius * .51
	var slope := .8 # horizontal run per unit rise
	# Solve for the near face tangent to the circular tire cross section.
	var offset := radius * sqrt(1 + slope * slope) - slope * (radius - height)
	var mesh := _stretch(height / CHOCK_HEIGHT, width)
	var center := tire.get_center()
	# The rope lies on the side the chock is pulled to.
	var side := -1.0 if center.x < -.5 else 1.0
	for direction: int in [-1, 1]:
		var wedge := MeshInstance3D.new()
		wedge.mesh = mesh
		chocks.add_child(wedge)
		_seats.append(Vector3(center.x, FLOOR_Y, center.z + direction * offset))
		var rope := MeshInstance3D.new()
		rope.name = "Rope"
		rope.mesh = _shapes["Rope"]
		var size := height / CHOCK_HEIGHT
		# Its height follows the eye; along the floor it keeps its thickness.
		rope.basis = Basis(Vector3.UP, (0.0 if side > 0 else PI) + .5 * direction) * Basis.from_scale(Vector3(1, size, 1))
		rope.position = Vector3(side * width / 2, height * .38, 0)
		wedge.add_child(rope)


## The chock at another size: its section grows as a whole, its width only in the middle.
func _stretch(size: float, width: float) -> ArrayMesh:
	var arrays: Array = _shapes["Chock"].surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var rim := CHOCK_WIDTH / 2 - .004 # Washers and eyes beyond this keep their shape.
	for i in points.size():
		var p := points[i]
		var x := p.x * (width / 2 - .004) / rim if absf(p.x) <= rim else p.x + signf(p.x) * (width - CHOCK_WIDTH) / 2
		points[i] = Vector3(x, p.y * size, p.z * size)
	arrays[Mesh.ARRAY_VERTEX] = points
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, _paint)
	return mesh


func _stairs(top: Vector3, reach: float) -> ArrayMesh:
	_surface = SurfaceTool.new()
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_bars = SurfaceTool.new()
	_bars.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := roundi(top.y / .285)
	for i in range(1, count + 1):
		var step := top * (float(i) / count)
		if i < count:
			_put("Step", step)
		else:
			# Only the landing differs in depth: its front edge stays where the steps have theirs.
			var deep := (reach + .14) / STEP_DEPTH
			_put("Landing", step + Vector3(-.07 + .07 * deep, 0, 0), Basis.from_scale(Vector3(deep, 1, 1)))
		_put("Joint", step)
	_put("Feet", Vector3.ZERO)
	var along := top.normalized()
	for side: int in [-1, 1]:
		var foot := Vector3(0, 0, side * .255)
		var end := foot + top
		# The bar bends into the side of the landing, which rests on the sill of the cockpit.
		var length := reach + .025
		var inner := end + Vector3.RIGHT * length
		_bar([foot, end, inner], .030, .05, "StripYellow", side * .31)
		# Grab rail in one piece, with a grip where the hands go first.
		var up := Vector3.UP * .415
		_bar([end - Vector3.UP * .01, end + up, inner + up, inner], .024, .085, "StripYellow", .4 + side * .17)
		_bar([end + Vector3.UP * .07, end + Vector3.UP * .315], .0285, 0, "StripGrip", side * .23)
		_bar([end + up + Vector3(.10, 0, 0), inner + up - Vector3(.10, 0, 0)], .0239, 0, "StripGrip", side * .4)
		# Low rails to climb along, on short posts.
		var out := Vector3(-.105, .035, side * .028)
		var low := foot + top * .30
		var high := foot + top * .80
		_bar([low, low + out, high + out, high], .0125, .05, "StripZinc", side * .27)
	# Bracing behind the steps, from bar to bar.
	var back := Vector3(.020, -.012, 0)
	var last := 0
	for i in range(0, count - 1, 2):
		var a := top * ((i + .35) / count)
		var b := top * ((i + 1.65) / count)
		var z := .245 if last % 2 else -.245
		_bar([a + back + Vector3.BACK * z, b + back - Vector3.BACK * z], .0105, 0, "StripZinc", i * .13)
		last += 1
	_bar([back * 1.4 + along * .10 + Vector3.BACK * .25, back * 1.4 + along * .10 + Vector3.FORWARD * .25], .016, 0, "StripYellow", .2)
	# Rubber where the landing touches the skin, and the sign on the landing's side.
	for side: int in [-1, 1]:
		_put("Bumper", top + Vector3(reach + .022, -.004, 0))
		var about := Basis.IDENTITY if side > 0 else Basis(Vector3.UP, PI)
		_put("Sign", top + Vector3(reach * .5, 0, side * .2852), about)
	_bars.index()
	_surface.append_from(_bars.commit(), 0, Transform3D.IDENTITY)
	_surface.set_material(_paint)
	var mesh := _surface.commit()
	_surface = null
	_bars = null
	return mesh


# The whole ladder is one mesh with one material, rather than one draw per part.
func _put(part: String, point: Vector3, axes := Basis.IDENTITY) -> void:
	_surface.append_from(_shapes[part], 0, Transform3D(axes, point))


## Winds a strip of the texture sheet round a bar with rounded bends. The strip is a metre long and
## runs back and forth, so that its surface has no seam however long the bar is.
func _bar(points: Array[Vector3], radius: float, bend: float, strip: String, start: float) -> void:
	var line := _line(points, bend)
	var arrays: Array = _shapes[strip].surface_get_arrays(0)
	var spots: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var sheet: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var box: AABB = _shapes[strip].get_aabb()
	# Corners of the strip on the sheet: its origin, across it and along it.
	var origin := Vector2.ZERO
	var across := Vector2.ZERO
	var ahead := Vector2.ZERO
	for i in spots.size():
		var right := spots[i].x > box.get_center().x
		var high := spots[i].y > box.get_center().y
		if not right and not high: origin = sheet[i]
		elif right and not high: across = sheet[i]
		elif high and not right: ahead = sheet[i]
	across -= origin
	ahead -= origin
	var way := line[0].direction_to(line[1])
	var side := way.cross(Vector3.UP if absf(way.y) < .9 else Vector3.RIGHT).normalized()
	var far := absf(start)
	var rings := []
	for i in line.size():
		var next := line[i].direction_to(line[i + 1]) if i < line.size() - 1 else way
		var last := line[i - 1].direction_to(line[i]) if i else next
		way = (next + last).normalized()
		side = (side - way * side.dot(way)).normalized()
		if i:
			var step := line[i - 1].distance_to(line[i])
			# A ring where the strip turns back keeps it from being squeezed.
			var turn := ceilf(far + .0001)
			if turn < far + step - .0001:
				rings.append([line[i - 1].lerp(line[i], (turn - far) / step), last, rings[-1][2], pingpong(turn, 1.0)])
			far += step
		rings.append([line[i], way, side, pingpong(far, 1.0)])
	for i in rings.size() - 1:
		for k in SIDES:
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var ring: Array = rings[i + corner.x]
				var turn := float(k + corner.y) / SIDES
				var out := (ring[2] as Vector3).rotated(ring[1], turn * TAU)
				_bars.set_uv(origin + across * turn + ahead * ring[3])
				_bars.set_normal(out)
				var tangent: Vector3 = (ring[1] as Vector3).cross(out)
				_bars.set_tangent(Plane(tangent, 1.0))
				_bars.add_vertex(ring[0] + out * radius)
	# Ends: flat discs in the colour of the strip.
	for end: int in [0, rings.size() - 1]:
		var ring: Array = rings[end]
		var out: Vector3 = ring[1] * (-1 if end == 0 else 1)
		for k in SIDES:
			var a := (ring[2] as Vector3).rotated(ring[1], TAU * k / SIDES)
			var b := (ring[2] as Vector3).rotated(ring[1], TAU * (k + 1) / SIDES)
			for d: Vector3 in ([Vector3.ZERO, a, b] if end == 0 else [Vector3.ZERO, b, a]):
				_bars.set_uv(origin + across * (.5 + .3 * d.dot(ring[2])) + ahead * ring[3])
				_bars.set_normal(out)
				_bars.set_tangent(Plane(ring[2], 1.0))
				_bars.add_vertex(ring[0] + d * radius)


## Straight runs in pieces of 25 cm at most, corners as arcs.
func _line(points: Array[Vector3], bend: float) -> Array[Vector3]:
	var arcs: Array[Vector3] = [points[0]]
	for i in range(1, points.size() - 1):
		var a := points[i].direction_to(points[i - 1])
		var b := points[i].direction_to(points[i + 1])
		var angle := a.angle_to(b)
		if bend <= 0 or angle > PI - .02:
			arcs.append(points[i])
			continue
		var cut := minf(bend / tan(angle / 2), minf(points[i].distance_to(points[i - 1]), points[i].distance_to(points[i + 1])) * .48)
		var middle := points[i] + (a + b).normalized() * cut / cos(angle / 2)
		var from := points[i] + a * cut - middle
		var to := points[i] + b * cut - middle
		for k in 7:
			arcs.append(middle + from.slerp(to, k / 6.0))
	arcs.append(points[-1])
	var line: Array[Vector3] = [arcs[0]]
	for i in range(1, arcs.size()):
		var pieces := ceili(arcs[i - 1].distance_to(arcs[i]) / .25)
		for k in range(1, pieces + 1):
			line.append(arcs[i - 1].lerp(arcs[i], float(k) / pieces))
	return line
