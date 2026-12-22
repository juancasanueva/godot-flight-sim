extends Node
## Station chatter is fictional and local. No audio device is needed for tests.
const CALLS := [preload("res://flight/pilot/call0.wav"), preload("res://flight/pilot/call1.wav"),
	preload("res://flight/pilot/call2.wav"), preload("res://flight/pilot/call3.wav")]
var radio := AudioStreamPlayer.new()
var rumble := AudioStreamPlayer.new()
var roar := AudioStreamPlayer.new()
var spool := 0.0
var mix := preload("res://flight/pilot/mix.gd").new()
var enabled := true
var next_call := 2.0
var sequence := 0

func _ready() -> void:
	add_child(radio)
	add_child(rumble)
	roar.name = "Roar"
	add_child(roar)

func reset() -> void:
	radio.stop()
	rumble.stop()
	roar.stop()
	spool = 0.0
	next_call = 2.0

func update(game: Node, plane: RefCounted, moving: bool, gust: float, dt: float,
		deck_roll := false) -> void:
	var fixed: bool = game.cinema.tracking or game.cinema.replay
	var cockpit: bool = game.instruments and not game.profile_view and not fixed
	var delta: Vector3 = game.camera.position-plane.position
	var closing: float = -plane.attitude().z.dot(delta.normalized())*plane.speed if fixed else 0.0
	var rolling: bool = (game.runway.rolling or deck_roll) and not game.cinema.replay
	mix.update(dt,plane.speed,plane.throttle,closing,cockpit,rolling,gust,
		game.effects.nozzles.reheat(plane.throttle))
	if not moving or not game.effects.sound.stream:
		if radio.playing or rumble.playing or roar.playing:
			reset()
		return
	var distance := delta.length() if fixed else 0.0
	var far := smoothstep(45.0, 420.0, distance)
	var attenuation := 20.0 * log(maxf(1, distance / 45.0)) / log(10)
	var engine: AudioStreamPlayer = game.effects.sound
	var wind: AudioStreamPlayer = game.effects.wind
	var voice: Dictionary = game.effects.voice
	if roar.stream != voice.exhaust:
		roar.stream = voice.exhaust
		spool = plane.throttle
	spool = lerpf(spool, plane.throttle, 1.0 - exp(-dt * voice.response))
	engine.volume_db = mix.engine_db - attenuation - far * 16.0
	engine.pitch_scale = mix.pitch * (1.0 + .32 * (spool - plane.throttle))
	wind.volume_db = mix.wind_db - attenuation - far * 21.0
	# Lag power changes, not Doppler. Emphasize the wake after the pass.
	roar.pitch_scale = mix.pitch * (1.0 + 0.25 * (spool - plane.throttle))
	roar.volume_db = -22.0 + 10.0 * spool - 0.79 * attenuation + 4.0 * far \
		- 3.0 * tanh(closing * 0.01) - (6.0 if cockpit else 0.0)
	if not roar.playing:
		roar.play()
	if rolling and plane.speed > 1:
		if not rumble.playing:
			rumble.stream = wind.stream
			rumble.play()
		rumble.volume_db = mix.rumble_db - attenuation
		rumble.pitch_scale = 0.17+plane.speed/1100.0
	else:
		rumble.stop()
	var near_field: bool = plane.position.distance_to(Vector3(9050,0,22300)) < 9200
	if not enabled or not near_field or fixed:
		radio.stop()
		return
	radio.volume_db = -12.0 if cockpit else -19.0
	next_call -= dt
	if next_call <= 0:
		radio.stream = CALLS[sequence]
		radio.play()
		sequence = (sequence+1)%CALLS.size()
		next_call = 13.0 + sequence*1.33
