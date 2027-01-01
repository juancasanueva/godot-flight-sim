extends RefCounted
## Fictional timbres: low note, whistle, beating rate and response to power.
## Whole-Hz partials close exactly over the three-second loop.
const VOICES := {
	"Falcon": Vector4(62, 873, 3, 4.9),
	"Barak": Vector4(58, 811, 4, 4.6),
	"Hornet": Vector4(48, 601, 7, 3.2),
	"Eagle": Vector4(54, 714, 4, 3.9),
	"Strike": Vector4(38, 488, 5, 2.4),
	"Tomcat": Vector4(44, 558, 2, 2.8),
	"Flanker": Vector4(42, 678, 6, 3.6),
	"Fulcrum": Vector4(50, 753, 5, 4.2),
	"Flagon": Vector4(46, 823, 6, 3.4),
	"Warthog": Vector4(34, 965, 2, 2.2),
	"Raptor": Vector4(40, 632, 4, 4.4),
	"Felon": Vector4(36, 694, 5, 4.1),
	"Lightning": Vector4(43, 737, 3, 4.7),
	"Widow": Vector4(39, 576, 6, 4.3),
	"Kurnass": Vector4(45, 786, 5, 3.1),
	"Typhoon": Vector4(51, 817, 6, 4.8),
	"Mirage": Vector4(53, 791, 5, 4.5),
	"Rafale": Vector4(55, 834, 6, 5.0),
	"Gripen": Vector4(57, 848, 4, 5.1),
	"Fishbed": Vector4(49, 862, 5, 2.9),
}
const RATE := 16000
const FRAMES := RATE * 3
const OVERLAP := 1024
static var cache := {}

static func for_aircraft(aircraft: String) -> Dictionary:
	if not cache.has(aircraft):
		cache[aircraft] = _synthesize(VOICES[aircraft])
	return cache[aircraft]

static func _synthesize(tone: Vector4) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(tone.y)
	var engine := PackedByteArray()
	var exhaust := PackedByteArray()
	var wind := PackedByteArray()
	var startup := PackedByteArray()
	for data in [engine, exhaust, wind]:
		data.resize(FRAMES * 2)
	startup.resize(FRAMES * 4)
	var gust := 0.0
	var low := 0.0
	var mid := 0.0
	for i in FRAMES + OVERLAP:
		var noise := rng.randf_range(-1,1)
		var t := TAU * i / RATE
		gust = lerpf(gust, noise, .009)
		low = lerpf(low, noise, tone.x * .00078)
		mid = lerpf(mid, noise, .32)
		var bass := .092*sin(tone.x*t) + .064*sin(tone.x*1.5*t) + .023*sin(tone.x*3*t)
		var beat := sin(tone.z*t)
		var whine := .045*sin(tone.y*t + beat) + .018*sin(2*tone.y*t + .4*sin(7*t))
		_loop(engine, i, low*1.4 + mid*.21 + bass + whine)
		_loop(wind, i, (mid-low+gust*.94)*.48)
		_loop(exhaust, i, (low*1.67 + gust*1.4 + bass*1.74) * (1.0+.22*beat+.08*sin(2*t)))
	# A rising whistle gives way to the main note. Playback speed follows
	# the hangar camera ramp, so leave a tail beyond the final cut.
	for i in FRAMES * 2:
		var seconds := float(i) / RATE
		var onset := smoothstep(.3, 7.0 / tone.w, seconds)
		var hiss := sin(TAU*tone.y*seconds*(.31+.062*seconds))
		var sample := engine.decode_s16((i%FRAMES)*2) * (.27+.73*onset)
		sample += hiss * (4100.0 - 3300.0 * onset)
		startup.encode_s16(i*2, int(clampf(sample,-32000,32000)))
	return {"startup": _clip(startup, false), "engine": _clip(engine), "wind": _clip(wind),
		"exhaust": _clip(exhaust), "response": tone.w}

static func _loop(data: PackedByteArray, i: int, sample: float) -> void:
	var index := (i % FRAMES) * 2
	var pcm := clampf(sample,-1,1) * 30000
	if i >= FRAMES:
		pcm = lerpf(pcm, data.decode_s16(index), smoothstep(0, OVERLAP, i - FRAMES))
	data.encode_s16(index, int(pcm))

static func _clip(data: PackedByteArray, looping := true) -> AudioStreamWAV:
	var stream := AudioStreamWAV.new()
	stream.mix_rate = RATE
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	if looping:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = FRAMES
	stream.data = data
	return stream
