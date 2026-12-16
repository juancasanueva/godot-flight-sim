extends Node3D

var plume := MeshInstance3D.new()
var sound := AudioStreamPlayer.new()
var glow := StandardMaterial3D.new()

func _ready() -> void:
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
	var low := 0.0
	var mid := 0.0
	for i in stream.loop_end:
		var noise := rng.randf_range(-1,1)
		var t := TAU * i / stream.mix_rate
		low = lerpf(low, noise, 0.046)
		mid = lerpf(mid, noise, 0.32)
		var wave := low*1.6 + mid*0.25 + 0.04*sin(93*t) + 0.012*sin(873*t + sin(3*t))
		bytes.encode_s16(i*2, int(clampf(wave,-1,1)*30000))
	stream.data = bytes
	sound.stream = stream
	sound.volume_db = -50

func update(power: float, flying: bool) -> void:
	var heat := smoothstep(0.65, 1.0, power)
	var length := (0.18 + heat * 2.45) * (1.0 + 0.08*sin(Time.get_ticks_msec()*0.16))
	plume.scale.y = length
	plume.position = Vector3(0, -0.04, 6.99 + length*0.5)
	glow.albedo_color = Color(1.0,0.42,0.14,0.3 + heat*0.55)
	if not flying:
		if sound.playing:
			sound.stop()
		return
	if not sound.stream:
		return
	if not sound.playing:
		sound.play()
	sound.volume_db = lerpf(sound.volume_db, -20.0 + power*9.0, 0.1)
	sound.pitch_scale = 0.74 + power*0.58
