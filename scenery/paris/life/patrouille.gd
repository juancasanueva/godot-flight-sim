extends Node3D
## The Patrouille de France: eight Alpha Jets in arrowhead fly the historical
## axis from La Défense to the Louvre, trailing the national colours, then
## circle back north of the city. Presentation only, without contact.

const Geo := preload("res://scenery/paris/geo.gd")
const Life := preload("res://models/paris/life.glb")
const Smoke := preload("res://scenery/paris/life/smoke.gdshader")
const START := Vector2(2.2180, 48.8987)
const END := Vector2(2.3560, 48.8545)
const HEIGHT := 330.0
const SPEED := 150.0
const RADIUS := 1300.0
# Metres to the right of the leader and behind it.
const SLOTS := [Vector2(0, 0), Vector2(-13, 11), Vector2(13, 11), Vector2(-26, 22), Vector2(26, 22),
	Vector2(-39, 33), Vector2(39, 33), Vector2(0, 24)]
const STEP := 0.32 # Metres lower for each metre behind the leader.
const COLORS := [Color("2446a8"), Color("f1f1ec"), Color("cf2434")]
const PHASE := 0.93 # Share of the circuit flown when the clock starts.

var jets: Array[MeshInstance3D] = []
var _trails: Array[ShaderMaterial] = []
var _leg: float


func setup(field: Texture2D) -> void:
	name = "Patrouille"
	var a := Geo.project(START.x, START.y)
	var b := Geo.project(END.x, END.y)
	_leg = a.distance_to(b)
	# Local X follows the axis, local Z points right of it.
	position = Vector3(a.x, HEIGHT, a.y)
	rotation.y = -(b - a).angle()
	var kit := Life.instantiate()
	var mesh := (kit.get_node("AlphaJet") as MeshInstance3D).mesh
	kit.free()
	var ribbon := _ribbon()
	for slot in SLOTS:
		var jet := MeshInstance3D.new()
		jet.mesh = mesh
		jet.visibility_range_end = 9000
		add_child(jet)
		jets.append(jet)
		var trail := MeshInstance3D.new()
		var material := ShaderMaterial.new()
		material.shader = Smoke
		material.set_shader_parameter("tint", COLORS[int(signf(slot.x)) + 1])
		material.set_shader_parameter("speed", SPEED)
		material.set_shader_parameter("field", field)
		trail.mesh = ribbon
		trail.material_override = material
		trail.position = Vector3(0, -STEP * slot.y - 0.4, slot.x)
		trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		trail.custom_aabb = AABB(Vector3(-100, -80, -160), Vector3(_leg + 200, 160, 320))
		add_child(trail)
		_trails.append(material)
	seek(0.0)


func _ribbon() -> ArrayMesh:
	var points := PackedVector3Array()
	var uv := PackedVector2Array()
	var steps := ceili(_leg / 40.0)
	for i in steps + 1:
		for side in 2:
			points.append(Vector3(_leg * i / steps, 0, 0))
			uv.append(Vector2(_leg * i / steps, side))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uv
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arrays)
	return mesh


func circuit() -> float:
	return 2.0 * _leg + TAU * RADIUS


## Pose on the racetrack in local metres: out along +X, back along -X.
func track(distance: float) -> Transform3D:
	var s := fposmod(distance, circuit())
	var turn := PI * RADIUS
	var origin: Vector3
	var angle := 0.0
	var bank := 0.0
	if s < _leg:
		origin = Vector3(s, 0, 0)
	elif s < _leg + turn:
		angle = (s - _leg) / RADIUS
		origin = Vector3(_leg + RADIUS * sin(angle), 0, -RADIUS + RADIUS * cos(angle))
		bank = 1.0
	elif s < 2.0 * _leg + turn:
		angle = PI
		origin = Vector3(2.0 * _leg + turn - s, 0, -2.0 * RADIUS)
	else:
		angle = PI + (s - 2.0 * _leg - turn) / RADIUS
		origin = Vector3(RADIUS * sin(angle), 0, -RADIUS + RADIUS * cos(angle))
		bank = 1.0
	# Roll in and out over two hundred metres.
	if bank > 0.0:
		var into := fposmod(s - _leg, _leg + turn)
		bank = smoothstep(0.0, 200.0, into) * (1.0 - smoothstep(turn - 200.0, turn, into))
	var forward := Vector3(cos(angle), 0, -sin(angle))
	return Transform3D(Basis.looking_at(forward).rotated(forward, -bank * 1.05), origin)


func seek(seconds: float) -> void:
	var lead := PHASE * circuit() + seconds * SPEED
	for i in jets.size():
		var slot: Vector2 = SLOTS[i]
		var pose := track(lead - slot.y)
		pose.origin += pose.basis * Vector3(slot.x, -STEP * slot.y, 0)
		jets[i].transform = pose
		# Smoke stays in the sky after the jet has turned for home.
		_trails[i].set_shader_parameter("head", fposmod(lead - slot.y, circuit()) - 6.0)


func set_night(amount: float) -> void:
	for material in _trails:
		material.set_shader_parameter("light", lerpf(1.0, 0.035, amount))
