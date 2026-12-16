extends Node3D
## OurAirports endpoints projected into the local Golden Gate frame.
const STRIPS := [
	[Vector2(10652.54,22940.07), Vector2(7464.87,21252.11)],
	[Vector2(10546.40,23141.88), Vector2(7490.02,21523.46)],
	[Vector2(8384.68,23566.14), Vector2(9468.05,21503.70)],
	[Vector2(8550.79,23739.86), Vector2(9776.35,21407.11)],
]
const PAVEMENT := 4.18
const LINER := preload("res://scenery/airport/commuter.glb")
var lights := MultiMeshInstance3D.new()
var liner := LINER.instantiate()
var shuttle := LINER.instantiate()
var van := Node3D.new()
var vehicles: Array[Node3D] = []
var clock := 0.0
var pavement: Array[ShaderMaterial] = []
var bulbs: Array[Transform3D] = []
var colors := PackedColorArray()

static func world(p: Vector2, height: float) -> Vector3:
	return Vector3(p.x,height,p.y)

static func runway(p: Vector3) -> int:
	var q := Vector2(p.x,p.z)
	for i in STRIPS.size():
		var a: Vector2 = STRIPS[i][0]
		var b: Vector2 = STRIPS[i][1]
		var d := a.direction_to(b)
		var along := (q-a).dot(d)
		if along >= -0.01 and along <= a.distance_to(b)+0.01 and absf((q-a).cross(d)) <= 30.5:
			return i
	return -1

func setup(_bay: Node3D) -> void:
	var terminal := preload("res://scenery/airport/terminal.glb").instantiate()
	terminal.position.y = 4
	add_child(terminal)
	for strip in STRIPS:
		var a: Vector2 = strip[0]
		var b: Vector2 = strip[1]
		var dir := a.direction_to(b)
		var side := dir.orthogonal()
		_road(a,b,false)
		# Parallel taxiways and short connectors out to the aprons.
		var offset := side * (-99 if dir.x < 0 else 96)
		_road(a+offset,b+offset,true)
		for j in 7:
			var p := a.lerp(b,0.03+j*0.155)
			_road(p,p+offset,true)
		for j in range(10, int(a.distance_to(b)), 39):
			for signum in [-1,1]:
				_bulb(a+dir*j+side*signum*30,Color(1,0.84,0.56))
			_bulb(a+dir*j+offset, Color(0.09,0.53,1.0))
		for j in range(-27,28,3):
			_bulb(a+side*j,Color(0.15,1,0.46))
			_bulb(b+side*j,Color(1,0.11,0.04))
	_install_lights()
	add_child(liner)
	add_child(shuttle)
	for i in 8:
		var parked := LINER.instantiate()
		add_child(parked)
		parked.position = Vector3(7340 + i*40,7.6,21920 + i*21)
		parked.rotation.y = -0.49
	for i in 4:
		var vehicle := van if i == 0 else Node3D.new()
		add_child(vehicle)
		_vehicle(vehicle)
		vehicles.append(vehicle)
	_process(0)
	set_night(false)

func _road(a: Vector2,b: Vector2,taxi: bool) -> void:
	var patch := MeshInstance3D.new()
	var shape := PlaneMesh.new()
	shape.size = Vector2(22 if taxi else 61,a.distance_to(b))
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/airport/asphalt.gdshader")
	mat.set_shader_parameter("grain",preload("res://scenery/terrain/micro.png"))
	mat.set_shader_parameter("span",shape.size.y)
	mat.set_shader_parameter("taxi",taxi)
	pavement.append(mat)
	shape.material = mat
	patch.mesh = shape
	patch.position = world((a+b)*0.5, (4.065 if taxi else PAVEMENT) + pavement.size()*0.001)
	patch.rotation.y = atan2(b.x-a.x,b.y-a.y)
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(patch)

func _bulb(point: Vector2,color: Color) -> void:
	bulbs.append(Transform3D(Basis.IDENTITY,world(point,4.55)))
	colors.append(color)

func _install_lights() -> void:
	var lamp := SphereMesh.new()
	lamp.radius = 0.68
	lamp.height = 1.02
	lamp.rings = 3
	lamp.radial_segments = 6
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/airport/lamps.gdshader")
	lamp.material = mat
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = lamp
	batch.instance_count = bulbs.size()
	for i in bulbs.size():
		batch.set_instance_transform(i,bulbs[i])
		batch.set_instance_color(i,colors[i])
	lights.multimesh = batch
	lights.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lights)

func set_night(on: bool) -> void:
	lights.visible = on
	for mat in pavement:
		mat.set_shader_parameter("night",float(on))

func _vehicle(body: Node3D) -> void:
	for part in [[Vector3(2.4,1.9,6.8),Vector3(0,1.5,0),Color.FLORAL_WHITE],
			[Vector3(2.2,0.8,1.8),Vector3(0,2.35,-2.14),Color.DARK_SLATE_GRAY],
			[Vector3(2.48,0.5,6.82),Vector3(0,0.91,0),Color.ORANGE]]:
		var piece := MeshInstance3D.new()
		var shape := BoxMesh.new()
		shape.size = part[0]
		piece.position = part[1]
		var paint := StandardMaterial3D.new()
		paint.albedo_color = part[2]
		shape.material = paint
		piece.mesh = shape
		body.add_child(piece)

func _process(dt: float) -> void:
	clock += dt
	_pass(liner, fmod(clock*0.011+0.32,1.0))
	_pass(shuttle, fmod(clock*0.011+0.82,1.0))
	for i in vehicles.size():
		var angle := clock*0.04 + i*TAU/vehicles.size()
		vehicles[i].position = Vector3(8085+cos(angle)*412,4.1,22600+sin(angle)*287)
		vehicles[i].rotation.y = atan2(sin(angle)*412,-cos(angle)*287)

func _pass(civilian: Node3D, t: float) -> void:
	var a: Vector2 = STRIPS[1][0]
	var b: Vector2 = STRIPS[1][1]
	var along := t*7100.0-1700
	var altitude := 7.8 + maxf(0, 900-along)*0.084 + maxf(0,along-2380)*0.18
	civilian.position = world(a+a.direction_to(b)*along,altitude)
	civilian.rotation.y = atan2(a.x-b.x,a.y-b.y)
	civilian.visible = t > 0.0 and t < 0.99
