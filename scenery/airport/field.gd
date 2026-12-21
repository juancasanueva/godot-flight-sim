extends Node3D
## OurAirports endpoints projected into the local Golden Gate frame.
const STRIPS := [
	[Vector2(10652.54,22940.07), Vector2(7464.87,21252.11)],
	[Vector2(10546.40,23141.88), Vector2(7490.02,21523.46)],
	[Vector2(8384.68,23566.14), Vector2(9468.05,21503.70)],
	[Vector2(8550.79,23739.86), Vector2(9776.35,21407.11)],
]
const Sites := preload("res://scenery/airport/sites.gd")
const Life := preload("res://scenery/airport/airfield_life.gd")
const Fleet := preload("res://flight/airframe/aircraft.gd")
const Surface := preload("res://scenery/airport/airfield_pavement.gd")
const PAVEMENT := 4.18
const LINER := preload("res://scenery/airport/commuter.glb")
var lights := MultiMeshInstance3D.new()
var apron := preload("res://scenery/airport/apron/operations.gd").new()
var liner: Node3D
var shuttle: Node3D
var coastal := LINER.instantiate()
var service_hour := 7.0
var schedule := 0.0
var van: Node3D
var _traffic := preload("res://scenery/airport/apron/runway_traffic.gd").new()
var vehicles: Array[Node3D] = []
var clock := 0.0
var pavement: Array[ShaderMaterial] = []
var satellites: Array[Surface] = []
var _fields: Array = Sites.FIELDS
var _include_sfo := true
var _details: Dictionary[int, Life] = {}
var _incoming_eagles: Array[String] = []
var _night := false
var bulbs: Array[Transform3D] = []
var colors := PackedColorArray()

static func world(p: Vector2, height: float) -> Vector3:
	return Vector3(p.x,height,p.y)

static func _inside(q: Vector2, a: Vector2, b: Vector2, half_width: float) -> bool:
	var d := a.direction_to(b)
	var along := (q-a).dot(d)
	return along >= -0.01 and along <= a.distance_to(b)+0.01 and absf((q-a).cross(d)) <= half_width

# SFO's own traffic uses indices local to this array.
static func runway(p: Vector3) -> int:
	var q := Vector2(p.x,p.z)
	for i in STRIPS.size():
		if _inside(q,STRIPS[i][0],STRIPS[i][1],30.5):
			return i
	return -1

# In the same order as the non-taxi materials in pavement.
static func strip_index(p: Vector3) -> int:
	var sfo := runway(p)
	if sfo >= 0:
		return sfo
	return regional_strip(p, Sites.FIELDS, STRIPS.size())

static func regional_strip(p: Vector3, fields: Array, index := 0) -> int:
	var q := Vector2(p.x,p.z)
	for site in fields:
		for strip in site.strips:
			if _inside(q,strip[0],strip[1],strip[2]*0.5):
				return index
			index += 1
	return -1

func active_strip_index(p: Vector3) -> int:
	return strip_index(p) if _include_sfo else regional_strip(p, _fields)

func use_airports(fields: Array) -> void:
	_fields = fields
	_include_sfo = false

func setup(_bay: Node3D) -> void:
	if _include_sfo:
		_setup_sfo()
	else:
		# The overflight fleet shares this livery even without SFO's apron.
		apron.add_child(apron.stands)
		add_child(lights)
	for site in _fields:
		var airfield: Surface = site.get("pavement_type", Surface).new()
		airfield.setup(self,site)
		satellites.append(airfield)
	add_child(coastal)
	apron.name = "Apron"
	add_child(apron)
	if _include_sfo:
		apron.setup(self)
	_process(0)
	set_night(false)

func _setup_sfo() -> void:
	liner = apron.stands.AIRLINER.instantiate()
	shuttle = apron.stands.AIRLINER.instantiate()
	van = Node3D.new()
	var terminal := preload("res://scenery/airport/terminal.glb").instantiate()
	terminal.position.y = 4
	add_child(terminal)
	for index in STRIPS.size():
		var strip: Array = STRIPS[index]
		var a: Vector2 = strip[0]
		var b: Vector2 = strip[1]
		var dir := a.direction_to(b)
		var side := dir.orthogonal()
		_road(a,b,false)
		# Parallel taxiways and short connectors out to the aprons.
		var offset := side * (-99 if dir.x < 0 else 96)
		_road(a+offset,b+offset,true)
		var connectors: Array[Vector2] = []
		for j in 7:
			var p := a.lerp(b,0.03+j*0.155)
			connectors.append(p)
			_road(p,p+offset,true)
		if index == 1:
			_traffic.setup(self, a, offset, connectors[0], connectors[3])
		for j in range(10, int(a.distance_to(b)), 39):
			for signum in [-1,1]:
				_bulb(a+dir*j+side*signum*30,Color(1,0.84,0.56))
			_bulb(a+dir*j+offset, Color(0.09,0.53,1.0))
		for j in range(-27,28,3):
			_bulb(a+side*j,Color(0.15,1,0.46))
			_bulb(b+side*j,Color(1,0.11,0.04))
	install_lights(lights,bulbs,colors)
	add_child(lights)
	Surface.new().setup(self,{"code":"KSFO"})
	for i in 8:
		var parked := LINER.instantiate()
		add_child(parked)
		parked.position = Vector3(7340 + i*40,7.6,21920 + i*21)
		parked.rotation.y = -0.49
	for i in 4:
		var vehicle := van if i == 0 else Node3D.new()
		add_child(vehicle)
		vehicles.append(vehicle)

func _road(a: Vector2,b: Vector2,taxi: bool) -> void:
	var height := (4.065 if taxi else PAVEMENT) + (pavement.size()+1)*0.001
	surface(self,a,b,taxi,22 if taxi else 61,height)

func surface(parent: Node3D,a: Vector2,b: Vector2,taxi: bool,width: float,height: float) -> MeshInstance3D:
	var patch := MeshInstance3D.new()
	var shape := PlaneMesh.new()
	shape.size = Vector2(width,a.distance_to(b))
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/airport/asphalt.gdshader")
	mat.set_shader_parameter("grain",preload("res://scenery/terrain/micro.png"))
	mat.set_shader_parameter("span",shape.size.y)
	mat.set_shader_parameter("taxi",taxi)
	pavement.append(mat)
	shape.material = mat
	patch.mesh = shape
	patch.position = world((a+b)*0.5, height)
	patch.rotation.y = atan2(b.x-a.x,b.y-a.y)
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(patch)
	return patch

func _bulb(point: Vector2,color: Color) -> void:
	bulbs.append(Transform3D(Basis.IDENTITY,world(point,4.55)))
	colors.append(color)

func install_lights(target: MultiMeshInstance3D,points: Array[Transform3D],tints: PackedColorArray) -> void:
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
	batch.instance_count = points.size()
	for i in points.size():
		batch.set_instance_transform(i,points[i])
		batch.set_instance_color(i,tints[i])
	target.multimesh = batch
	target.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func set_lamps(on: bool) -> void:
	lights.visible = on
	for airfield in satellites:
		airfield.lights.visible = on

func set_night(on: bool) -> void:
	set_lamps(on)
	_night = on
	for details in _details.values():
		details.set_night(on)
	apron.set_night(on)
	for mat in pavement:
		mat.set_shader_parameter("night",float(on))

func _process(dt: float) -> void:
	clock += dt
	schedule += dt
	_services()

func set_hour(hour: float, lapse := false) -> void:
	# Manual seeks reset to the timetable. In time lapse change which
	# services run, not the speed of a plane already on final.
	service_hour = hour
	if not lapse:
		schedule = hour*3600.0
	_services()

func _services() -> void:
	var day := service_hour >= 6 and service_hour < 23
	_regional_services(day)
	var time := fmod(schedule + 130.0,360.0)
	coastal.visible = service_hour >= 7 and service_hour < 21 and time < 330.0
	if not _include_sfo:
		# Westbound commuter over the harbour, JFK to the Newark corridor.
		coastal.position = Vector3(21700-time*121, 815+time*0.82, 7900-time*20)
		coastal.rotation.y = atan2(121,20)
		return
	apron.advance(schedule, day)
	var busy := (service_hour >= 7 and service_hour < 10) or (service_hour >= 16 and service_hour < 20)
	_traffic.advance(schedule, day, busy)
	# An offshore arrival crosses the Gate toward the East Bay.
	coastal.position = Vector3(-17800+time*121, 815+time*0.82, -5430+time*32)
	coastal.rotation.y = atan2(-121,-32)

# Keep the pavement identifiable from altitude. Build each detailed apron only
# on first approach, then seek its traffic to the same clock as SFO on return.
func _regional_services(day: bool) -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if not camera:
		return
	var eye := camera.global_position
	for i in satellites.size():
		var site: Dictionary = _fields[i]
		var distance := eye.distance_squared_to(world(site.ramp,4))
		satellites[i].visible = distance < 18000.0 * 18000.0
		var radius := 6000.0 if _include_sfo else 15000.0
		if distance >= radius * radius:
			if _details.has(i):
				_details[i].visible = false
			elif site.code == "KNGZ" and distance < 10000.0 * 10000.0 and _incoming_eagles.is_empty():
				# Give the two large scenes 4 km of lead time on approach.
				for path in [Fleet.STRIKE, Fleet.EAGLE]:
					if ResourceLoader.exists(path) and ResourceLoader.load_threaded_request(path) == OK:
						_incoming_eagles.append(path)
			continue
		if not _details.has(i):
			# Keep the loader cache alive through the aircraft factory calls.
			var _scenes: Array[Resource]
			if site.code == "KNGZ":
				_scenes = _collect_eagles()
			var life: Life = site.get("life_type", Life).new()
			life.name = "Details"
			satellites[i].add_child(life)
			life.setup(site)
			life.set_night(_night)
			_details[i] = life
		_details[i].visible = true
		var phase := 0.0 if _include_sfo else i * 47.0
		_details[i].advance(schedule + phase,day)


func _collect_eagles() -> Array[Resource]:
	var scenes: Array[Resource] = []
	for path in _incoming_eagles:
		scenes.append(ResourceLoader.load_threaded_get(path))
	_incoming_eagles.clear()
	return scenes


func _exit_tree() -> void:
	# A flight can end before the player reaches the inner radius.
	_collect_eagles()
