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
var coastal := LINER.instantiate()
var service_hour := 7.0
var schedule := 0.0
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
	add_child(coastal)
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
	schedule += dt
	_services()
	for i in vehicles.size():
		var angle := clock*0.04 + i*TAU/vehicles.size()
		vehicles[i].position = Vector3(8085+cos(angle)*412,4.1,22600+sin(angle)*287)
		vehicles[i].rotation.y = atan2(sin(angle)*412,-cos(angle)*287)

func set_hour(hour: float, lapse := false) -> void:
	# Manual seeks reset to the timetable. In time lapse change which
	# services run, not the speed of a plane already on final.
	service_hour = hour
	if not lapse:
		schedule = hour*3600.0
	_services()

func _services() -> void:
	# Fictional touch-and-go service and a northbound departure; the
	# intersecting runway is clear when the second commuter rolls.
	var day := service_hour >= 6 and service_hour < 23
	var busy := (service_hour >= 7 and service_hour < 10) or (service_hour >= 16 and service_hour < 20)
	_pass(liner, 1, fmod(schedule + 69.0,180.0), day)
	_pass(shuttle, 3, fmod(schedule + 144.0,180.0), busy)
	# An offshore arrival crosses the Gate toward the East Bay.
	var time := fmod(schedule + 130.0,360.0)
	coastal.visible = service_hour >= 7 and service_hour < 21 and time < 330.0
	coastal.position = Vector3(-17800+time*121, 815+time*0.82, -5430+time*32)
	coastal.rotation.y = atan2(-121,-32)

func _pass(civilian: Node3D, strip: int, time: float, active: bool) -> void:
	var a: Vector2 = STRIPS[strip][0]
	var b: Vector2 = STRIPS[strip][1]
	var departure := strip == 3
	var along := time*78-6050
	if departure:
		# Accelerate for 35 seconds, then continue at the same exit speed.
		var roll := minf(time,35.0)
		along = 100.0 + roll*roll*1.14 + (time-roll)*79.8
	var climb := maxf(0,along-(1340 if departure else 2260))
	var final := 0.0 if departure else maxf(0,550-along)
	civilian.position = world(a+a.direction_to(b)*along, 7.8 + final*0.071 + climb*0.19)
	civilian.rotation = Vector3(0.14*smoothstep(0,180,climb)-0.055*smoothstep(0,170,final),
			atan2(a.x-b.x,a.y-b.y),0)
	civilian.visible = active and time < 172
