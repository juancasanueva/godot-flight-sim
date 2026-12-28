extends Control
## Everybody who speaks to the pilot: one frequency that carries one call at a time, and
## the voice of the cockpit over it. The parts of the game say what they have to say with
## say(); what matters most goes first, and what comes too late is dropped.
const Bank := preload("res://flight/radio/bank.gd")
const Fight := preload("res://flight/radio/fight.gd")
const War := preload("res://flight/radio/war.gd")
const Fields := preload("res://flight/radio/fields.gd")
const Cockpit := preload("res://flight/radio/cockpit.gd")
const BANKS := "res://flight/radio/banks/%s.res"
enum { OFF, SUBTITLES, SOUND } # Values of the setting.
enum { CHAT, NEWS, CALL, URGENT, ALARM } # The last two cut others short.

const QUEUE := 5
const GAP := .22 # Seconds between two calls.
const READ := 1.3 # A subtitle stays a little longer than its call.
const LOUD := {"cockpit": -1.0, "chatter": -14.0} # dB; everybody else:
const NORMAL := -6.0
const OUTSIDE := 2.0 # The engine is louder there.
const UNDER := -9.0 # The frequency, while the cockpit speaks.
const GOLD := Color("ffd27d")
const WHITE := Color("f4f7f8")


class Call:
	var who: String
	var name: String
	var text: String
	var clips: Array[AudioStream] = []
	var length := 0.0
	var weight: int
	var until: float
	var topic: String


var mode := SUBTITLES:
	set(value):
		if value != OFF:
			_chosen = value
		mode = value
		if mode == OFF:
			clear()
		queue_redraw()
var enabled: bool: # Switched with a key; it comes back as it was set.
	get: return mode != OFF
	set(value): mode = _chosen if value else OFF
var clock := 0.0 # Seconds of flight that somebody could speak in.
var now: Call # On the frequency,
var warning: Call # and from the cockpit.
var queue: Array[Call] = []
var log: Array[Call] = [] # Everything said in this flight.
var callsign := "Skyline 1"
var fight := Fight.new()
var war := War.new()
var fields := Fields.new()
var cockpit := Cockpit.new()
var _chosen := SUBTITLES
var _net := AudioStreamPlayer.new()
var _speaker := AudioStreamPlayer.new()
var _over := 0.0 # When the frequency is free again,
var _warned := 0.0 # and the cockpit silent.
var _said := {} # Topic -> when it was last on.
var _since := 0.0 # Events up to this second of the sortie are known.
var _held := false
var _inside := false
var _bold := FontVariation.new()
static var _banks := {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bold.base_font = ThemeDB.fallback_font
	_bold.variation_embolden = .8
	add_child(_net)
	add_child(_speaker)
	for part in [fight, war, fields, cockpit]:
		part.radio = self


func _exit_tree() -> void:
	clear()


static func bank(who: String) -> Bank:
	if not _banks.has(who):
		_banks[who] = load(BANKS % who)
	return _banks[who]


## A new flight begins: nobody has said anything yet.
func begin(game: Node) -> void:
	clock = 0
	clear()
	log.clear()
	_said.clear()
	_since = 0
	callsign = "Skyline 1"
	if game.missions.sortied:
		callsign = game.missions.campaign.sortie.mine.title
	for part in [fight, war, fields, cockpit]:
		part.begin(game)


func clear() -> void:
	queue.clear()
	now = null
	warning = null
	_over = minf(_over, clock)
	_net.stop()
	_speaker.stop()
	hold(false)
	queue_redraw()


## Menus, the pause and photos stop everybody in the middle of a word.
func hold(on := true) -> void:
	if on == _held:
		return
	_held = on
	_net.stream_paused = on
	_speaker.stream_paused = on
	queue_redraw()


## The name of a flight in pieces: "Badger 1".
func hail(title := callsign) -> Array:
	if title == "Skyline 1":
		return ["call.Skyline"]
	var words := title.rsplit(" ", true, 1)
	return ["call." + words[0], "num." + words[1]]


## Whether this has not been said for so many seconds; then it counts as said now.
func fresh(topic: String, seconds: float) -> bool:
	if clock - _said.get(topic, -INF) < seconds:
		return false
	_said[topic] = clock
	return true


## A call in pieces. It is dropped when it has to wait longer than its life.
func say(who: String, lines: Array, weight := CALL, life := 6.0, name := "") -> bool:
	if mode == OFF:
		return false
	var call := _compose(who, lines)
	call.weight = weight
	call.until = clock + life
	call.name = name if name else (callsign if who == "you" else bank(who).title)
	if who == "cockpit":
		warning = call
		_warned = clock + call.length
		_play(_speaker, call)
		_level()
		return true
	if queue.any(func(c: Call) -> bool: return c.who == who and c.text == call.text):
		return false
	if weight == CHAT and (now or queue):
		return false
	if weight >= URGENT:
		queue = queue.filter(func(c: Call) -> bool: return c.weight >= CALL)
		if now and now.weight < weight:
			_net.stop()
			now = null
			_over = clock
	var place := 0
	while place < queue.size() and queue[place].weight >= weight:
		place += 1
	queue.insert(place, call)
	if queue.size() > QUEUE:
		queue.pop_back()
	return true


func _compose(who: String, lines: Array) -> Call:
	var call := Call.new()
	var from := bank(who)
	call.who = who
	var words := PackedStringArray()
	for id: String in lines:
		if not from.clips.has(id):
			push_error("%s has no line %s" % [who, id])
			continue
		var n := randi() % from.clips[id].size()
		words.append(from.texts[id][n])
		call.clips.append(from.clips[id][n])
	call.text = " ".join(words)
	if who != "cockpit":
		var air := bank("static")
		call.clips.push_front(air.clips.open[0])
		call.clips.push_back(air.clips.close[0])
	for clip in call.clips:
		call.length += clip.get_length()
	return call


## Two others talking to each other: no subtitles, and the first to go.
func chat(id: String) -> void:
	if mode == OFF or now or queue:
		return
	var talk := bank("chatter")
	var air := bank("static")
	var call := Call.new()
	call.who = "chatter"
	call.text = " / ".join(talk.texts[id])
	call.clips = [air.clips.open[0], talk.clips[id][0], air.clips.close[0], air.clips.open[0], talk.clips[id][1], air.clips.close[0]]
	for clip in call.clips:
		call.length += clip.get_length()
	call.weight = CHAT
	call.until = clock + 1
	queue.append(call)


func _play(player: AudioStreamPlayer, call: Call) -> void:
	log.append(call)
	var reel := AudioStreamPlaylist.new()
	reel.shuffle = false
	reel.loop = false
	reel.fade_time = 0
	reel.stream_count = call.clips.size()
	for i in call.clips.size():
		reel.set_list_stream(i, call.clips[i])
	player.stream = reel
	player.play()
	queue_redraw()


func _level() -> void:
	var out := 0.0 if _inside else OUTSIDE
	_speaker.volume_db = LOUD.cockpit + out
	_net.volume_db = (LOUD.get(now.who, NORMAL) if now else NORMAL) + out + (UNDER if warning else 0.0)


## Every frame of the flight, after everything has moved.
func advance(game: Node, dt: float) -> void:
	var reel = game.cinema
	if reel.replay:
		if now or queue or warning:
			clear()
		return
	var alive: bool = game.state == game.FLYING or (game.state == game.CRASH and game.ejection.active)
	hold(not alive or reel.photo or game.panel.switches.cold)
	if _held or mode == OFF:
		_since = game.cannon.rounds.elapsed
		return
	clock += dt
	var inside: bool = game.instruments and not game.profile_view and not reel.tracking
	if inside != _inside:
		_inside = inside
		queue_redraw()
	var to: float = game.cannon.rounds.elapsed
	var from := minf(_since, to)
	_since = to
	for part in [cockpit, fight, war, fields]:
		part.listen(game, from, to, dt)
	_next()
	_level()
	visible = mode == SUBTITLES and game.show_hud and not reel.movie


func _next() -> void:
	if warning and clock > _warned + READ:
		warning = null
		queue_redraw()
	if now and clock > _over + READ:
		now = null
		queue_redraw()
	if clock < _over:
		return
	while queue:
		var call: Call = queue.pop_front()
		if clock > call.until:
			continue
		now = call
		_over = clock + call.length + GAP
		_play(_net, call)
		return


## Whether somebody is on the frequency, or about to be.
func busy() -> bool:
	return clock < _over or not queue.is_empty()


## Seconds since the last call ended.
func quiet_for() -> float:
	return clock - _over


func _draw() -> void:
	if _held:
		return
	# Above the aiming circle in the cockpit, below the jet from outside.
	if now and now.who != "chatter":
		_line(now, 72.0 if _inside else size.y - 196)
	if warning:
		_line(warning, 32.0 if _inside else size.y - 236)


func _line(call: Call, y: float) -> void:
	var title: String = call.name.strip_edges().to_upper()
	var head := _bold.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + (14 if title else 0)
	var wide := head + _bold.get_string_size(call.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x
	var zoom := minf(1, (size.x - 60) / wide)
	draw_set_transform(Vector2((size.x - wide * zoom) * .5, y), 0, Vector2.ONE * zoom)
	draw_rect(Rect2(-13, -23, wide + 26, 33), Color(.02, .05, .08, .55))
	draw_string(_bold, Vector2.ZERO, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, GOLD)
	draw_string(_bold, Vector2(head, 0), call.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, WHITE)
	draw_set_transform(Vector2.ZERO)
