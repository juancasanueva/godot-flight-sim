extends RefCounted
## What a button of a stick or gamepad can do. Most are the game's own keys, with Shift if
## it is part of the shortcut. The negative ones only exist on a controller.

const NONE := 0
const LOOK_UP := -1
const LOOK_DOWN := -2
const LOOK_LEFT := -3
const LOOK_RIGHT := -4
const MENU_UP := -5
const MENU_DOWN := -6
const MENU_LEFT := -7
const MENU_RIGHT := -8
const SELECT := -9
const FLARES := -10
const CHAFF := -11
const SHIFT := KEY_MASK_SHIFT

const GROUPS := [
	["FLIGHT", {
		KEY_W: "Throttle up", KEY_S: "Throttle down / brake", KEY_DOWN: "Pull up", KEY_UP: "Nose down",
		KEY_A: "Bank left", KEY_D: "Bank right", KEY_Q: "Yaw left", KEY_E: "Yaw right",
		KEY_BACKSPACE: "Eject (hold)", KEY_ESCAPE: "Pause / resume", KEY_R: "Restart", KEY_O: "Sightseeing tour",
	}],
	["COMBAT", {
		KEY_SPACE: "Fire", KEY_Z: "Next weapon", KEY_T: "Next target", FLARES: "Flares", CHAFF: "Chaff",
		KEY_COMMA: "Wingmen on / off", SHIFT | KEY_COMMA: "Change formation", KEY_PERIOD: "Formation shot",
	}],
	["VIEW", {
		LOOK_UP: "Look up", LOOK_DOWN: "Look down", LOOK_LEFT: "Look left", LOOK_RIGHT: "Look right",
		KEY_J: "Look at instruments", KEY_I: "Cockpit", KEY_C: "Cycle view", KEY_V: "Side view",
		KEY_G: "Flyby", SHIFT | KEY_G: "Next flyby", KEY_X: "Spotting camera", KEY_H: "Hide instruments",
	}],
	["COCKPIT & SKY", {
		KEY_MINUS: "Left display page", KEY_EQUAL: "Right display page", SHIFT | KEY_I: "Cockpit switches",
		SHIFT | KEY_N: "Night vision", KEY_U: "Lighting", KEY_Y: "Time lapse", KEY_BRACKETLEFT: "Earlier",
		KEY_BRACKETRIGHT: "Later", KEY_B: "Weather", KEY_F: "Fog", KEY_N: "Airport radio", KEY_K: "Graphics quality",
	}],
	["SCREENS", {
		SELECT: "Start / select", MENU_UP: "Menu up", MENU_DOWN: "Menu down", MENU_LEFT: "Menu left",
		MENU_RIGHT: "Menu right", KEY_M: "Flight map", KEY_F3: "Missions", KEY_TAB: "Hangar", KEY_P: "Photo mode",
		KEY_L: "Replay", SHIFT | KEY_L: "Replay highlights", KEY_F1: "Controls guide", KEY_F2: "Settings", KEY_F11: "Fullscreen",
	}],
]
## Keys of a keyboard that mean the same as one above.
const ALIASES := {
	KEY_LEFT: KEY_A, KEY_RIGHT: KEY_D, KEY_ENTER: SELECT, KEY_KP_ENTER: SELECT, SHIFT | KEY_X: CHAFF,
	SHIFT | KEY_M: KEY_F3, KEY_KP_ADD: KEY_EQUAL, KEY_KP_SUBTRACT: KEY_MINUS, KEY_PLUS: KEY_EQUAL,
}
## They work for as long as they are held, and only in flight.
const HELD := [KEY_W, KEY_S, KEY_DOWN, KEY_UP, KEY_A, KEY_D, KEY_Q, KEY_E, KEY_BACKSPACE]
const PRESSED := {
	LOOK_UP: KEY_UP, LOOK_DOWN: KEY_DOWN, LOOK_LEFT: KEY_LEFT, LOOK_RIGHT: KEY_RIGHT,
	MENU_UP: KEY_UP, MENU_DOWN: KEY_DOWN, MENU_LEFT: KEY_LEFT, MENU_RIGHT: KEY_RIGHT, SELECT: KEY_SPACE,
}

static func title(function: int) -> String:
	for group in GROUPS:
		if group[1].has(function):
			return group[1][function]
	var start := (function & KEY_CODE_MASK) - KEY_1
	return "Start location %d" % (start + 1) if function > 0 and start >= 0 and start < 9 and not function & SHIFT else ""

## The key that the rest of the game sees, or none.
static func key(function: int) -> int:
	return PRESSED.get(function, 0 if function < 0 or function in HELD else function)

## The function of a key press, once the keyboard's own changes are undone.
static func from_key(event: InputEventKey) -> int:
	var code: int = event.keycode | (SHIFT if event.shift_pressed else 0)
	code = ALIASES.get(code, code)
	if title(code) == "" and event.shift_pressed:
		code = ALIASES.get(event.keycode, event.keycode)
	return code if title(code) != "" else NONE
