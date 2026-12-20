extends MeshInstance3D
## Short-lived, world-anchored discharge. Branches share a single draw call.

var channel := ImmediateMesh.new()
var glow := StandardMaterial3D.new()
var rng := RandomNumberGenerator.new()
var rumble := AudioStreamPlayer.new()
var delay := 0.0

func _ready() -> void:
	mesh = channel
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	glow.cull_mode = BaseMaterial3D.CULL_DISABLED
	glow.disable_fog = true
	glow.emission_enabled = true
	glow.emission = Color(0.78,0.86,1.0)
	glow.emission_energy_multiplier = 14.0
	material_override = glow
	add_child(rumble)
	visible = false
	if DisplayServer.get_name() == "headless":
		return
	var thunder := AudioStreamWAV.new()
	thunder.format = AudioStreamWAV.FORMAT_16_BITS
	thunder.mix_rate = 16000
	var samples := PackedByteArray()
	samples.resize(thunder.mix_rate*6)
	var low := 0.0
	for i in samples.size()/2:
		var t := float(i)/thunder.mix_rate
		low = lerpf(low,rng.randf_range(-1,1),0.042)
		var pulse := exp(-2.0*t) + 0.54*exp(-3.2*absf(t-0.64)) + 0.35*exp(-3.0*absf(t-1.21))
		samples.encode_s16(i*2, int(low * pulse * smoothstep(0,0.08,t)*30000))
	thunder.data = samples
	rumble.stream = thunder

func strike(camera: Camera3D, cell_at := Callable()) -> void:
	var ahead := -camera.global_basis.z
	ahead.y = 0
	if ahead.length_squared() < 0.001:
		ahead = Vector3.FORWARD
	ahead = ahead.normalized()
	# Prefer a core in view. From the dry side of a front, also search
	# across the flanks rather than discharging into a clear patch.
	var source := Vector3.ZERO
	var best := -1.0
	for i in 20:
		var arc := 0.49 if i < 12 else PI
		var ray := ahead.rotated(Vector3.UP,rng.randf_range(-arc,arc))
		var point := camera.global_position + ray*rng.randf_range(3400,8400)
		point.y = 1820
		var score: float = cell_at.call(point) if cell_at.is_valid() else 1.0
		if score > best:
			best = score
			source = point
		if best > 0.93 or (i == 11 and best > 0.7):
			break
	draw_at(source, camera)
	delay = 1.6

func draw_at(point: Vector3, camera: Camera3D) -> void:
	global_position = point
	var right := (point-camera.global_position).cross(Vector3.UP).normalized() if camera else Vector3.RIGHT
	if right == Vector3.ZERO:
		right = Vector3.RIGHT
	# Rebuild the recorded channel without advancing the live storm RNG.
	var saved := rng.state
	rng.seed = hash(point)
	channel.clear_surfaces()
	channel.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	trace(Vector3.ZERO, right, 48, 10.0, rng.randf_range(-9,9))
	# The same channel forks upward through the cloud, visible from aloft.
	trace(Vector3.ZERO, right, 50, 8.0, rng.randf_range(-12,12), 39.0)
	channel.surface_end()
	rng.state = saved

func trace(start: Vector3, right: Vector3, steps: int, width: float, drift: float, rise := -39.0) -> void:
	var p := start
	for i in steps:
		var q := p + Vector3.UP*rise + right*(drift+rng.randf_range(-39,39))
		var w := right * width
		for point in [p-w,p+w,q+w,p-w,q+w,q-w]:
			channel.surface_add_vertex(point)
		if width > 5 and i in [9,20,29]:
			trace(q,right,rng.randi_range(7,14),5.0,rng.randf_range(22,37)*(-1 if i==20 else 1),rise)
		p = q

func illuminate(flash: float, dt: float) -> void:
	visible = flash > 0.035
	glow.albedo_color = Color(1.0,1.0,1.0,flash)
	if delay > 0:
		delay -= dt
		if delay <= 0 and rumble.stream:
			rumble.play()

func clear() -> void:
	visible = false
	delay = 0
	rumble.stop()
