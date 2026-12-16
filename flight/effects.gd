extends Node3D

const LIVERIES := ["Pacific Haze", "Sunset Relay", "Blue Comet", "Sea Glass"]

var livery := 0
var gear_down := false
var trim := preload("res://flight/airframe/trim.gd").new()
var plume := MeshInstance3D.new()
var sound := AudioStreamPlayer.new()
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
	if trim.airframe == "Strike":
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
	glow.shader = preload("res://flight/airframe/plume.gdshader")
	glow.set_shader_parameter("bounds", shape.size * 0.5)
	shape.material = glow
	plume.mesh = shape
	plume.position = outlet + Vector3.BACK * shape.size.z * 0.5
	plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plume)

	var distortion := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 1.37
	cone.bottom_radius = 0.43 * width
	cone.height = 9.0
	cone.cap_top = false
	cone.cap_bottom = false
	shimmer.shader = preload("res://flight/haze.gdshader")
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
		plume.add_child(twin)
	add_child(vapor)
	add_child(wind)
	add_child(sound)
	if DisplayServer.get_name() == "headless":
		return
	# Loop filtered noise mixed with integer-period turbine harmonics.
	var stream := AudioStreamWAV.new()
	var bytes := PackedByteArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 140
	stream.mix_rate = 22050
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_end = stream.mix_rate * 3
	bytes.resize(stream.loop_end * 2)
	var air := PackedByteArray()
	air.resize(bytes.size())
	var gust := 0.0
	var low := 0.0
	var mid := 0.0
	for i in stream.loop_end:
		var noise := rng.randf_range(-1,1)
		var t := TAU * i / stream.mix_rate
		low = lerpf(low, noise, 0.046)
		mid = lerpf(mid, noise, 0.32)
		var bass := 0.063*sin(62*t) + 0.048*sin(93*t) + 0.021*sin(186*t)
		var whine := 0.019*sin(873*t + sin(3*t)) + 0.011*sin(1746*t + 0.4*sin(7*t))
		var wave := low*1.52 + mid*0.21 + bass + whine
		gust = lerpf(gust, noise, 0.009)
		air.encode_s16(i*2, int((mid-low+gust*0.94) * 14500))
		bytes.encode_s16(i*2, int(clampf(wave,-1,1)*30000))
	var breeze := stream.duplicate() as AudioStreamWAV
	breeze.data = air
	wind.stream = breeze
	wind.volume_db = -50
	stream.data = bytes
	sound.stream = stream
	sound.volume_db = -50

func update(plane: RefCounted, flying: bool, camera: Camera3D, dt: float, night: bool) -> void:
	var power: float = plane.throttle
	trim.update(dt, gear_down, vapor.condensation(plane), night)
	trim.pose(plane.pitch, plane.roll)
	if flying and dt > 0:
		airflow_time += dt
		vapor.trail_tip = trim.trail_tip
		vapor.advance(plane, camera, dt, night)
	trim.vapor.set_shader_parameter("airflow_time", airflow_time)
	shimmer.set_shader_parameter("airflow_time", airflow_time)
	shimmer.set_shader_parameter("thrust", 0.43 + power)
	glow.set_shader_parameter("airflow_time", airflow_time)
	glow.set_shader_parameter("heat", smoothstep(0.55, 1.0, power))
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
