extends Node
## Station chatter is fictional and local. No audio device is needed for tests.
const CALLS := [preload("res://flight/pilot/call0.wav"), preload("res://flight/pilot/call1.wav"),
	preload("res://flight/pilot/call2.wav"), preload("res://flight/pilot/call3.wav")]
var radio := AudioStreamPlayer.new()
var rumble := AudioStreamPlayer.new()
var mix := preload("res://flight/pilot/mix.gd").new()
var enabled := true
var next_call := 2.0
var sequence := 0

func _ready() -> void:
	add_child(radio)
	add_child(rumble)

func reset() -> void:
	radio.stop()
	rumble.stop()
	next_call = 2.0

func update(game: Node, plane: RefCounted, moving: bool, gust: float, dt: float) -> void:
	var cockpit: bool = game.instruments and not game.profile_view and not game.cinema.replay
	var delta: Vector3 = game.camera.position-plane.position
	var fixed: bool = game.cinema.tracking or game.cinema.replay
	var closing: float = -plane.attitude().z.dot(delta.normalized())*plane.speed if fixed else 0.0
	var rolling: bool = game.runway.rolling and not game.cinema.replay
	mix.update(dt,plane.speed,plane.throttle,closing,cockpit,rolling,gust)
	if not moving or not game.effects.sound.stream:
		if radio.playing or rumble.playing:
			reset()
		return
	var attenuation := minf(26,20*log(maxf(1,delta.length()/45.0))/log(10)) if fixed else 0.0
	var engine: AudioStreamPlayer = game.effects.sound
	var wind: AudioStreamPlayer = game.effects.wind
	engine.volume_db = mix.engine_db - attenuation
	engine.pitch_scale = mix.pitch
	wind.volume_db = mix.wind_db - attenuation
	if rolling and plane.speed > 1:
		if not rumble.playing:
			rumble.stream = wind.stream
			rumble.play()
		rumble.volume_db = mix.rumble_db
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
