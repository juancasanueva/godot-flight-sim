extends Node3D
## One reusable burst, in world space so the replay and replacement jets
## never inherit debris, the flash or the impact camera.
const DURATION := 6.0
var age := DURATION
var water := false
var material := ShaderMaterial.new()
var flash := OmniLight3D.new()
var sound := AudioStreamPlayer.new()
var behind := Vector3.BACK


func setup(field: Texture2D) -> void:
	hide()
	material.shader = preload("res://flight/impact.gdshader")
	material.set_shader_parameter("field", field)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = QuadMesh.new()
	batch.instance_count = 360
	for i in batch.instance_count:
		batch.set_instance_transform(i, Transform3D.IDENTITY)
	var cloud := MultiMeshInstance3D.new()
	cloud.multimesh = batch
	cloud.material_override = material
	cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cloud.extra_cull_margin = 110
	add_child(cloud)
	flash.position.y = 5
	flash.omni_range = 40
	flash.light_color = Color("ff9c49")
	add_child(flash)
	add_child(sound)
	if DisplayServer.get_name() != "headless":
		sound.stream = _boom()


func ignite(point: Vector3, yaw: float, sea: bool, wind: Vector3, night: float) -> void:
	position = point
	water = sea
	behind = Vector3.BACK.rotated(Vector3.UP, yaw + .46)
	material.set_shader_parameter("water", sea)
	material.set_shader_parameter("night", night)
	material.set_shader_parameter("drift", wind * .53 + Vector3(1.7, 0, -.45))
	age = 0.0
	show()
	advance(0)
	sound.volume_db = 0
	if sound.stream:
		sound.pitch_scale = 1.16 if sea else .93
		sound.play()


func clear() -> void:
	hide()
	age = DURATION
	sound.stop()
	sound.stream_paused = false
	flash.light_energy = 0


func advance(dt: float) -> void:
	age = minf(DURATION, age + dt)
	material.set_shader_parameter("age", age)
	flash.light_energy = (1150 * exp(-age * 9) + 225 * exp(-age * 2)) * (1.0 + .09*sin(age*45))
	flash.visible = age < 1.9
	if age >= DURATION:
		clear()


func frame(camera: Camera3D, bay: Node3D) -> void:
	var pull := 1.0 - exp(-age * 1.4)
	var arm := behind.rotated(Vector3.UP, .24 * smoothstep(0, DURATION, age))
	var shake := Vector3(sin(72*age), cos(55*age), sin(43*age)) * exp(-5*age)
	camera.position = position + arm * (35 + pull * 32) + Vector3.UP * (10 + 11 * pull) + shake
	camera.position.y = maxf(camera.position.y, bay.height_at(camera.position.x, camera.position.z) + 4)
	camera.near = .25
	camera.fov = 52
	camera.look_at(position + Vector3.UP * (4 + 5 * pull))


# Seeded noise, a fast pitch drop and a slower low-frequency tail.
func _boom() -> AudioStreamWAV:
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 22050
	var bytes := PackedByteArray()
	bytes.resize(clip.mix_rate * 5)
	var rng := RandomNumberGenerator.new()
	rng.seed = 192
	var bass := 0.0
	var mid := 0.0
	for i in range(0, bytes.size(), 2):
		var t := float(i) / (2 * clip.mix_rate)
		var noise := rng.randf_range(-1, 1)
		mid += .17 * (noise - mid)
		bass += .021 * (mid - bass)
		var pulse := sin(210*t + 23*(1-exp(-38*t)))
		var hit := (pulse*.37 + noise*.5)*exp(-17*t) + mid*exp(-4*t) + bass*3.4*exp(-1.9*t)
		bytes.encode_s16(i, int(27000 * tanh(hit) * smoothstep(0, .003, t) * (1-smoothstep(2, 2.5, t))))
	clip.data = bytes
	return clip
