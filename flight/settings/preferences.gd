extends Control
## Keyboard events translate into the original shortcuts. Joypad actions are
## already canonical and skip the translation, even after a keyboard swap.
const ACTIONS := {
	KEY_A:"Bank left", KEY_D:"Bank right", KEY_W:"Throttle up", KEY_S:"Throttle down / brake",
	KEY_Q:"Yaw left", KEY_E:"Yaw right", KEY_C:"Cycle view", KEY_I:"Cockpit", KEY_V:"Side view",
	KEY_G:"Flyby", KEY_H:"Instruments", KEY_L:"Replay", KEY_P:"Photo mode", KEY_J:"Save photo or replay",
	KEY_T:"Cycle range target", KEY_Y:"Time lapse", KEY_B:"Weather", KEY_F:"Fog", KEY_K:"Graphics quality",
	KEY_N:"Radio", KEY_M:"Flight map", KEY_O:"Sightseeing", KEY_R:"Retry",
	KEY_BRACKETLEFT:"Earlier", KEY_BRACKETRIGHT:"Later", KEY_X:"Spotting camera",
	KEY_Z:"Cycle weapons", KEY_U:"Lighting",
}
const QUALITY := ["Performance","Balanced","Ultra"]
const TARGETS := [0,60,90,120,45,30]
# Append options so older saves keep their indexes and inherit new defaults.
const FLIGHT_CONTROLS := 10
const MOUSE_SENSITIVITY := 11
const WORLD := 12
const DRAW_DISTANCE := 13
const FLIGHT_MODEL := 14
const FLIGHT_MODELS := ["Arcade", "Realistic"]
const RADIO := ["Off", "Voices + text", "Voices only"]
const DISTANCE_SCALES := [1.0, 1.5, 2.0, 3.0]
enum FlightMode { RATE, LEVEL, MOUSE_STICK, MOUSE_AIM }
const CONTROL_MODES := ["Rate-based", "Auto-level", "Mouse Stick", "Mouse Aim"]
const DEFAULTS := [1,10,1,0,10,1,264,0,0,1,0,10,0,0,0]
const RANGES := [[0,2],[6,10],[0,5],[0,1],[3,20],[0,2],[1,365],[0,3],[0,2],[1,2],
	[FlightMode.RATE, FlightMode.MOUSE_AIM],[3,20],[0,2],[0,3],[0,1]]
var path := "user://bay-settings.json"
var values := DEFAULTS.duplicate()
var keys := ACTIONS.keys()
var target: int:
	get: return TARGETS[values[2]]
var metrics: bool:
	get: return values[3] == 1
var sensitivity: float:
	get: return values[4]*0.1
var rate_based: bool:
	get: return values[FLIGHT_CONTROLS] == FlightMode.RATE
var realistic: bool:
	get: return values[FLIGHT_MODEL] == 1
var mouse_controls: bool:
	get: return values[FLIGHT_CONTROLS] in [FlightMode.MOUSE_STICK, FlightMode.MOUSE_AIM]
var mouse_aim: bool:
	get: return values[FLIGHT_CONTROLS] == FlightMode.MOUSE_AIM
var mouse_sensitivity: float:
	get: return values[MOUSE_SENSITIVITY] * .1
var ceiling: float:
	get: return values[1]*0.1

func bound(action: int) -> int:
	var index := ACTIONS.keys().find(action)
	return keys[index] if index >= 0 else action

func translate(event: InputEventKey) -> InputEventKey:
	var i := keys.find(event.keycode)
	var action: int = ACTIONS.keys()[i] if i >= 0 else event.keycode
	if i < 0 and ACTIONS.has(action):
		return null
	if action == event.keycode:
		return event
	var mapped := event.duplicate() as InputEventKey
	mapped.keycode = action
	return mapped

func valid_key(code: int) -> bool:
	return (code >= KEY_A and code <= KEY_Z) or code in [KEY_BRACKETLEFT,KEY_BRACKETRIGHT] or (code >= KEY_F3 and code <= KEY_F10)

func assign(index: int, code: int) -> void:
	var other := keys.find(code)
	if other >= 0:
		keys[other] = keys[index]
	keys[index] = code

func defaults() -> void:
	values = DEFAULTS.duplicate()
	keys = ACTIONS.keys()
	apply()

func restore() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
	if not data is Dictionary:
		get_parent().monitor.configure()
		return
	var pad = get_parent().pad
	pad.chosen = pad.Layouts.unpack(data.get("sticks"))
	pad.refresh()
	var options = data.get("options")
	values[DRAW_DISTANCE] = DEFAULTS[DRAW_DISTANCE]
	if options is Array:
		for i in mini(options.size(),values.size()):
			if options[i] is float and options[i] >= RANGES[i][0] and options[i] <= RANGES[i][1]:
				values[i] = int(options[i])
	var bindings = data.get("keys")
	if bindings is Dictionary:
		var candidate := []
		for code in ACTIONS:
			var value = bindings.get(str(code),code)
			# New shortcuts may already be occupied in older profiles.
			# Use the vacated key rather than discarding the saved layout.
			if code in [KEY_Z, KEY_U] and not bindings.has(str(code)) and candidate.has(code):
				for spare in ACTIONS:
					if not candidate.has(spare):
						value = spare
						break
			if not (value is float or value is int) or not valid_key(int(value)) or candidate.has(int(value)):
				candidate.clear()
				break
			candidate.append(int(value))
		if not candidate.is_empty():
			keys = candidate
			if not data.has("key_layout"):
				_restore_light_and_target(bindings.has(str(KEY_U)))
	apply()
	apply_scenery()
	get_parent().sync_flight_model()

func apply_scenery() -> void:
	# Don't expand a live download window while the user is browsing options.
	var bay = get_parent().bay
	bay.set_draw_distance(DISTANCE_SCALES[values[DRAW_DISTANCE]])
	bay.set_world_mode(values[WORLD])

func _restore_light_and_target(had_target: bool) -> void:
	# Unversioned profiles stored lighting under T and, if present, targets under U.
	var light := bound(KEY_T)
	var cycle := bound(KEY_U)
	if light == KEY_T and (not had_target or cycle == KEY_U):
		return
	assign(ACTIONS.keys().find(KEY_U), light)
	# Adopt each new default only when free and not explicitly remapped.
	if (not had_target or cycle == KEY_U) and not keys.has(KEY_T):
		assign(ACTIONS.keys().find(KEY_T), KEY_T)
	if light == KEY_T and not keys.has(KEY_U):
		assign(ACTIONS.keys().find(KEY_U), KEY_U)

func save() -> bool:
	var bindings := {}
	for action in ACTIONS:
		bindings[str(action)] = bound(action)
	var file := FileAccess.open(path,FileAccess.WRITE)
	if not file:
		return false
	var ok := file.store_string(JSON.stringify({"options":values,"keys":bindings,"key_layout":2,"sticks":get_parent().pad.chosen}))
	file.close()
	return ok

func apply() -> void:
	var game := get_parent()
	for layer in [game.presentation,game.bay,game.life]:
		layer.set_quality(values[0])
	game.radio.mode = values[5]
	if game.weather.day_of_year != values[6]:
		game.weather.set_day(values[6])
		game.sync_lights()
	game.effects.set_livery(values[7])
	game.cinema.dof = values[8]
	game.cinema.capture_scale = values[9]
	game.monitor.configure()

func key_name(code: int) -> String:
	if code == KEY_BRACKETLEFT: return "["
	if code == KEY_BRACKETRIGHT: return "]"
	return OS.get_keycode_string(code)

# In this HUD shortcuts are single tokens, separated by spaces. Resolve
# each original token once so a swap cannot remap an already replaced key.
func hints(text: String) -> String:
	var words := text.split(" ")
	for i in words.size():
		if words[i].length() == 1:
			var code := words[i].unicode_at(0)
			if ACTIONS.has(code):
				words[i] = key_name(bound(code))
	return " ".join(words)
