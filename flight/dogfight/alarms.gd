extends Node
## What the pilot hears: a pulsed tone when locked, a warble with a missile in the air,
## the engine fire bell, hits on the airframe and the decoy dispenser.
const RATE := 22050
enum { QUIET, LOCK, LAUNCH }

var warning := QUIET
var _tone := AudioStreamPlayer.new()
var _bell := AudioStreamPlayer.new()
var _knock := AudioStreamPlayer.new()
var _pop := AudioStreamPlayer.new()
var _clips := {}


func _ready() -> void:
	for player in [_tone, _bell, _knock, _pop]:
		add_child(player)
	_tone.volume_db = -13
	_bell.volume_db = -15
	_knock.volume_db = -3
	_pop.volume_db = -9
	_clips = {
		LOCK: clip(.5, true, func(t: float) -> float: return .5 * _square(880, t) * float(t < .16)),
		LAUNCH: clip(.24, true, func(t: float) -> float: return .6 * _square(1480 if t < .12 else 1110, t)),
	}
	_bell.stream = clip(.62, true, func(t: float) -> float:
		return (sin(TAU * 660 * t) + .5 * sin(TAU * 1320 * t)) * .5 * exp(-5 * fposmod(t, .31)))
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	_knock.stream = clip(.5, false, func(t: float) -> float:
		return rng.randf_range(-1, 1) * exp(-26 * t) + sin(TAU * 74 * t) * exp(-9 * t) + .3 * sin(TAU * 410 * t) * exp(-18 * t))
	_pop.stream = clip(.4, false, func(t: float) -> float:
		return rng.randf_range(-1, 1) * (exp(-60 * t) + .5 * exp(-60 * maxf(0, t - .08)) * float(t > .08)) + .2 * rng.randf_range(-1, 1) * exp(-7 * t))


func _square(pitch: float, t: float) -> float:
	# A soft square: a buzzer without the harsh top end.
	return tanh(3 * sin(TAU * pitch * t))


static func clip(length: float, loop: bool, wave: Callable) -> AudioStreamWAV:
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = RATE
	var count := roundi(length * RATE)
	var data := PackedByteArray()
	data.resize(count * 2)
	for i in count:
		data.encode_s16(2 * i, int(26000 * clampf(wave.call(float(i) / RATE), -1, 1)))
	clip.data = data
	if loop:
		clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
		clip.loop_end = count
	return clip


## Closing missiles raise the pitch, from 0 (far) to 1 (about to hit).
func sound(level: int, urgency: float, fire: bool) -> void:
	if level != warning:
		warning = level
		if level == QUIET:
			_tone.stop()
		else:
			_tone.stream = _clips[level]
			_tone.play()
	_tone.pitch_scale = 1 + .35 * urgency
	if fire != _bell.playing:
		if fire:
			_bell.play()
		else:
			_bell.stop()


func knock() -> void:
	_knock.play()


func pop() -> void:
	_pop.play()


func quiet() -> void:
	sound(QUIET, 0, false)
