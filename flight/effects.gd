extends Node3D

const LIVERIES := ["Pacific Haze", "Sunset Relay", "Blue Comet", "Sea Glass"]

var livery := 0
var gear_down := false
var trim := preload("res://flight/airframe/trim.gd").new()
var nozzles := preload("res://flight/airframe/nozzle.gd").new()
var plume := MeshInstance3D.new()
var spill := OmniLight3D.new()
var sound := AudioStreamPlayer.new()
var startup: AudioStreamWAV
var voice: Dictionary
var wind := AudioStreamPlayer.new()
var vapor := preload("res://flight/vapor.gd").new()
var shimmer := ShaderMaterial.new()
var glow := ShaderMaterial.new()
var airflow_time := 0.0

func livery_name(index: int) -> String:
	if index == 0 and trim.local_body:
		return trim.Aircraft.NAMES[trim.airframe]
	return LIVERIES[index]


func set_livery(index: int) -> void:
	livery = clampi(index, 0, LIVERIES.size() - 1)
	for material in trim.paints:
		material.set_shader_parameter("scheme", livery)


func _ready() -> void:
	add_child(trim)
	set_livery(livery)
	# Anchor both effects to the model's rim, not the rearmost tail vertex.
	var falcon := get_parent().has_node("FalconBody")
	var outlet := Vector3(0, -0.1125, 6.405) if falcon else Vector3(0, -0.04, 6.99)
	var width := 0.74 if falcon else 1.0
	if trim.airframe == "Barak":
		outlet = Vector3(0, -.10, 6.595)
		width = .74
	elif trim.airframe == "Typhoon":
		outlet = Vector3(-.495, .363, 6.904)
		width = .56
	elif trim.airframe == "Rafale":
		outlet = Vector3(-.511, .37, 6.72)
		width = .60
	elif trim.airframe == "Fishbed":
		outlet = Vector3(0, -.25, 6.28)
		width = .84
	elif trim.airframe == "Mirage":
		outlet = Vector3(0, .347, 7.17)
		width = .76
	elif trim.airframe == "Gripen":
		outlet = Vector3(0, .071, 7.611)
		width = .59
	elif trim.airframe == "Lightning":
		outlet = Vector3(0, .398, 6.21)
		width = .84
	elif trim.airframe == "Widow":
		outlet = Vector3(-1.208, .48, 7.55)
		width = .81
	elif trim.airframe == "Felon":
		outlet = Vector3(-1.473, .338, 8.446)
		width = .84
	elif trim.airframe == "Raptor":
		outlet = Vector3(-.641, .043, 7.21)
		width = .94
	elif trim.airframe == "Warthog":
		outlet = Vector3(-1.446, 1.31, 4.82)
		width = 1.0
	elif trim.airframe == "Kurnass":
		outlet = Vector3(-.634, .18, 4.92)
		width = .84
	elif trim.airframe == "Flagon":
		outlet = Vector3(-.536, -.497, 7.69)
		width = .82
	elif trim.airframe == "Fulcrum":
		outlet = Vector3(-.919, -.433, 7.23)
		width = .76
	elif trim.airframe == "Flanker":
		outlet = Vector3(-1.189, .274, 8.96)
		width = .92
	elif trim.airframe == "Tomcat":
		outlet = Vector3(-1.45, -.02, 9.12)
		width = 1.12
	elif trim.airframe == "Strike":
		outlet = Vector3(-.707, .397, 8.33)
		width = 1.02
	elif trim.airframe == "Eagle":
		outlet = Vector3(-.68, .07, 8.04)
		width = 1.04
	elif trim.airframe == "Hornet":
		outlet = Vector3(-0.47, 0.56, 8.16)
		width = 0.60
	var shape := BoxMesh.new()
	shape.size = Vector3(1.36 * width, 1.36 * width, 4)
	if trim.airframe == "Raptor":
		shape.size.y = .43
	elif trim.airframe == "Widow":
		shape.size.y = .34
	glow.shader = preload("res://flight/airframe/plume.gdshader")
	glow.set_shader_parameter("bounds", shape.size * 0.5)
	nozzles.bind(get_parent(), trim, outlet)
	glow.set_shader_parameter("luminous", not nozzles.fixed)
	pose_nozzles(0.0)
	shape.material = glow
	plume.mesh = shape
	plume.position = outlet + Vector3.BACK * shape.size.z * 0.5
	plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plume)

	var distortion := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	# Bound the longest wake. The shader shortens it towards the rim at dry power.
	cone.top_radius = 1.95
	cone.bottom_radius = 0.43 * width
	cone.height = 15.0
	cone.cap_top = false
	cone.cap_bottom = false
	shimmer.shader = preload("res://flight/haze.gdshader")
	shimmer.set_shader_parameter("outlet_aspect", shape.size.y / shape.size.x)
	# Refract the background before compositing the translucent wake and glow.
	shimmer.render_priority = -2
	cone.material = shimmer
	distortion.mesh = cone
	distortion.rotation.x = PI/2
	distortion.position = Vector3(0, 0, cone.height * 0.5 - shape.size.z * 0.5)
	distortion.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plume.add_child(distortion)
	if trim.twin:
		# Both copies share the live heat and shimmer materials. Parenting
		# the second under the first also hides both for hangar inspection.
		var twin := plume.duplicate() as MeshInstance3D
		twin.position = Vector3.RIGHT * (-2.0 * outlet.x)
		twin.get_child(0).set_instance_shader_parameter("turbulence_phase", 37.0)
		plume.add_child(twin)
	# One short-range pool of reflected light, centered between twin
	# plumes. In the rotated distortion mesh, +Y points down the wake.
	spill.position = Vector3(-outlet.x, -.5 * cone.height + .74, 0)
	spill.light_color = Color("ff9952")
	spill.omni_range = 5.2
	spill.light_energy = 0.0
	distortion.add_child(spill)
	add_child(vapor)
	add_child(wind)
	add_child(sound)
	voice = preload("res://flight/pilot/voices.gd").for_aircraft(trim.airframe)
	startup = voice.startup
	if DisplayServer.get_name() == "headless":
		return
	wind.stream = voice.wind
	wind.volume_db = -50
	sound.stream = voice.engine
	sound.volume_db = -50

func pose_nozzles(power: float) -> void:
	nozzles.pose(power, glow)


func update(plane: RefCounted, flying: bool, camera: Camera3D, dt: float, night: bool) -> void:
	var power: float = plane.throttle
	pose_nozzles(power)
	trim.update(dt, gear_down, vapor.condensation(plane), night)
	if plane.aero: # The surfaces follow the stick, not the attitude.
		trim.airbrake = plane.aero.brake
		trim.pose(plane.aero.stick().y * .55, -plane.aero.stick().x, plane.speed, power)
	else:
		trim.airbrake = -1.0
		trim.pose(plane.pitch, plane.roll, plane.speed, power)
	if flying and dt > 0:
		airflow_time += dt
		vapor.trail_tip = trim.trail_tip
		vapor.advance(plane, camera, dt, night)
	trim.vapor.set_shader_parameter("airflow_time", airflow_time)
	shimmer.set_shader_parameter("airflow_time", airflow_time)
	var heat := smoothstep(0.55, 1.0, power)
	var flicker := 1.0 + .07 * sin(airflow_time * 32) + .05 * sin(airflow_time * 53)
	shimmer.set_shader_parameter("thrust", (0.43 + power) * flicker)
	shimmer.set_shader_parameter("afterburner", nozzles.reheat(power))
	glow.set_shader_parameter("airflow_time", airflow_time)
	glow.set_shader_parameter("heat", heat)
	glow.set_shader_parameter("flicker", flicker)
	spill.light_energy = 0.0 if nozzles.fixed else (.08 + heat * 4.2) * flicker
	if not flying:
		if sound.playing:
			sound.stop()
			wind.stop()
		return
	if not sound.stream:
		return
	if not sound.playing:
		sound.play()
		wind.play()
	var rush := smoothstep(68.0,325.0,plane.speed)
	wind.pitch_scale = 0.78 + rush*0.57
