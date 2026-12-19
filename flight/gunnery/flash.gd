extends Node3D
## Draw from the round journal rather than emitting on render frames. This
## keeps the same burst in a live pass, a paused close-up and an export.
const Rounds := preload("res://flight/gunnery/rounds.gd")
const TRACER_DURATION := .024
var tracers := MeshInstance3D.new()
var ribbon := ImmediateMesh.new()
var lamp := OmniLight3D.new()
var rotor := Node3D.new()
var cloud := MeshInstance3D.new()
var material := ShaderMaterial.new()
var sound := AudioStreamPlayer.new()
var exterior: AudioStreamWAV
var interior: AudioStreamWAV
var kick := 0.0

func _ready() -> void:
	var streak := ShaderMaterial.new()
	streak.shader = preload("res://flight/gunnery/tracer.gdshader")
	tracers.material_override = streak
	tracers.mesh = ribbon
	tracers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(tracers)
	cloud.mesh = QuadMesh.new()
	cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material.shader = preload("res://flight/gunnery/flare.gdshader")
	cloud.material_override = material
	cloud.hide()
	add_child(cloud)
	lamp.light_color = Color("ffac56")
	lamp.omni_range = 9
	lamp.light_energy = 0
	add_child(lamp)
	add_child(sound)
	add_child(rotor)
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color("484b54")
	steel.metallic = .8
	steel.roughness = .36
	for i in 7:
		var tube := MeshInstance3D.new()
		var barrel := CylinderMesh.new()
		barrel.radial_segments = 10
		barrel.top_radius = .023
		barrel.bottom_radius = .024
		barrel.height = .24
		tube.mesh = barrel
		tube.material_override = steel
		tube.rotation.x = PI/2
		tube.position = Vector3(.068,0,.12).rotated(Vector3.BACK, TAU*i/7)
		rotor.add_child(tube)

func fit(gun: Rounds) -> void:
	sound.stop()
	rotor.visible = gun.model == "Warthog"
	exterior = _voice(gun, false)
	interior = _voice(gun, true)
	cloud.hide()
	lamp.light_energy = 0
	ribbon.clear_surfaces()
	kick = 0

func _voice(gun: Rounds, inside: bool) -> AudioStreamWAV:
	if gun.unarmed:
		return null
	# Several pulses per loop keep the noise bed from sounding like a pure tone.
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 22050
	clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
	clip.loop_end = roundi(6.0*clip.mix_rate/gun.rate)
	var data := PackedByteArray()
	data.resize(clip.loop_end*2)
	var rng := RandomNumberGenerator.new()
	rng.seed = int(gun.pitch*1000)
	var low := 0.0
	for i in clip.loop_end:
		var phase := fposmod(6.0*i/clip.loop_end, 1.0)
		var t := phase/gun.rate
		var noise := rng.randf_range(-1,1)
		low += .12*(noise-low)
		var thump := sin(gun.pitch*(430*t+6*(1-exp(-360*t))))
		var snap := low*1.7 if inside else noise*.8+low
		var pulse := thump*.62*exp(-48*t) + snap*exp(-100*t) + low*.35
		var envelope := smoothstep(0,.028,phase)*(1-smoothstep(.72,1,phase))
		data.encode_s16(2*i, int(29000*tanh(pulse)*envelope))
	clip.data = data
	return clip

func _strip(start: Vector3, end: Vector3, across: Vector3, alpha: float) -> void:
	for corner in [0,1,2,2,1,3]:
		var tip: bool = corner >= 2
		var edge: int = corner % 2
		ribbon.surface_set_color(Color(1,1,1,alpha))
		ribbon.surface_set_uv(Vector2(edge, float(tip)))
		ribbon.surface_add_vertex((end if tip else start) + across*(2*edge-1))

func present(gun: Rounds, t: float, pose: Transform3D, camera: Camera3D, inside: bool,
		night: float, audible: bool, eye_offset := Vector3.ZERO) -> void:
	if ribbon.get_surface_count():
		ribbon.clear_surfaces()
	var drawing := false
	var last := -1
	for i in range(gun.count-1, gun.first-1, -1):
		var shot := gun.at_index(i)
		if shot.time > t:
			continue
		if last == -1:
			last = i
		if t-shot.time > Rounds.LIFE:
			break
		if t >= shot.stop or t-shot.time < .0005:
			continue
		if not drawing:
			ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
			drawing = true
		var tip := shot.point(t)
		var tail := shot.point(t-TRACER_DURATION)
		if eye_offset != Vector3.ZERO:
			# Start at the cockpit-relative port, then rejoin the recorded world path.
			var flight_time := t - shot.time
			tip -= eye_offset * (1.0 - smoothstep(TRACER_DURATION, .1, flight_time))
			tail -= eye_offset * (1.0 - smoothstep(TRACER_DURATION, .1, flight_time - TRACER_DURATION))
		var width := clampf(.047+.00145*camera.position.distance_to(tip), .055, 2.5)
		var edge := (tip-tail).cross(camera.position-tip).normalized()
		var alpha := (1.0-smoothstep(2.4,2.8,t-shot.time))*(.64 if i%3 else 1.0)
		_strip(tail, tip, edge*width, alpha)
		# Give even a nearly end-on tracer a hot core.
		_strip(tip-camera.basis.y*width*2, tip+camera.basis.y*width, camera.basis.x*width, alpha)
	if drawing:
		ribbon.surface_end()
	var age := t-gun.at_index(last).time if last >= 0 else INF
	var hot := 1.0-smoothstep(.04,.31,age)
	kick = 1.0-smoothstep(.005,.047,age)
	if rotor.visible:
		rotor.transform = pose.translated_local(gun.muzzle)
		rotor.rotate_object_local(Vector3.BACK, (last+minf(1.0,age*gun.rate))*TAU/7)
	cloud.visible = hot > 0
	lamp.light_energy = kick*(1.3+night*10)
	if eye_offset != Vector3.ZERO:
		lamp.light_energy *= .15  # Only reflected light reaches the instruments from aft.
	if hot > 0:
		var source := pose * gun.at_index(last).port - eye_offset
		lamp.position = source - pose.basis.z*.65
		cloud.position = lamp.position + pose.basis.y*age*2.8 + pose.basis.z*age*11
		cloud.basis = camera.basis.scaled(Vector3.ONE * (3.4+age*10))
		material.set_shader_parameter("time",t)
		material.set_shader_parameter("night",night)
		material.set_shader_parameter("intensity",kick*(.32 if inside else 1.0))
		material.set_shader_parameter("smoke",hot*(.42 if inside else 1.0))
	if not audible or age > .12:
		sound.stop()
		return
	var clip := interior if inside else exterior
	if sound.stream != clip:
		sound.stream = clip
	sound.volume_db = (-9.0 if inside else -4.0) - 25.0*smoothstep(0.04,.12,age) \
		- linear_to_db(maxf(1.0, camera.position.distance_to(pose.origin)/50.0))
	if not sound.playing:
		sound.play()
