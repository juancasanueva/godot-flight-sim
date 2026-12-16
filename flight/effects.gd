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
var glow := StandardMaterial3D.new()

func set_livery(index: int) -> void:
	livery = clampi(index, 0, LIVERIES.size() - 1)
	trim.finish.set_shader_parameter("scheme", livery)


func _ready() -> void:
	add_child(trim)
	set_livery(livery)
	var shape := CylinderMesh.new()
	shape.top_radius = 0.06
	shape.bottom_radius = 0.39
	shape.height = 1.0
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shape.material = glow
	plume.mesh = shape
	plume.rotation.x = PI/2
	plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plume)

	var distortion := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 1.37
	cone.bottom_radius = 0.43
	cone.height = 9.0
	cone.cap_top = false
	cone.cap_bottom = false
	shimmer.shader = preload("res://flight/haze.gdshader")
	cone.material = shimmer
	distortion.mesh = cone
	distortion.rotation.x = PI/2
	distortion.position = Vector3(0, -0.04, 11.55)
	distortion.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(distortion)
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
	var strength := vapor.condensation(plane) if flying else 0.0
	trim.update(dt, gear_down, strength, night)
	trim.pose(plane.pitch, plane.roll)
	shimmer.set_shader_parameter("thrust", 0.43 + power)
	if flying:
		vapor.advance(plane, camera, dt, night)
	var heat := smoothstep(0.65, 1.0, power)
	var length := (0.18 + heat * 2.45) * (1.0 + 0.08*sin(Time.get_ticks_msec()*0.16))
	plume.scale.y = length
	plume.position = Vector3(0, -0.04, 6.99 + length*0.5)
	glow.albedo_color = Color(1.0,0.42,0.14,0.3 + heat*0.55)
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
