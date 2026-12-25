extends RefCounted
## What the buttons and axes of each kind of controller do until the pilot changes them, and
## where they are. A button is the number that Godot reports; people count from one.

const Functions := preload("res://flight/pilot/functions.gd")
enum Axis { NONE, BANK, PITCH, YAW, LEVER, MORE, LESS }
const JOBS := ["Not used", "Bank", "Pitch", "Yaw", "Throttle lever", "Throttle up", "Throttle down"]
## A POV hat reports the same numbers as buttons 12-15, unless a mapping moves it here.
const POV := {"up": 21, "down": 22, "left": 23, "right": 24}
## For the setup page, a card for each control: its name, its part in the picture, the side of
## the page and its buttons. Those of a hat go up, right, down, left.
const PLAIN_CARDS := [
	["Trigger", "Trigger", 0, [0]], ["", "", 0, [1]], ["", "", 0, [2]], ["", "", 0, [3]], ["", "", 0, [4]], ["", "", 0, [5]],
	["POV hat", "HatPov", 1, [11, 14, 12, 13]], ["", "", 1, [6]], ["", "", 1, [7]], ["", "", 1, [8]], ["", "", 1, [9]], ["", "", 1, [10]],
]

const GAMEPAD := {
	"title": "Gamepad", "picture": "Gamepad", "stick": false,
	"buttons": {
		JOY_BUTTON_A: Functions.SELECT, JOY_BUTTON_B: KEY_R, JOY_BUTTON_X: KEY_C, JOY_BUTTON_Y: KEY_I,
		JOY_BUTTON_BACK: KEY_M, JOY_BUTTON_GUIDE: Functions.NONE, JOY_BUTTON_START: KEY_ESCAPE,
		JOY_BUTTON_LEFT_STICK: Functions.FLARES, JOY_BUTTON_RIGHT_STICK: Functions.CHAFF,
		JOY_BUTTON_LEFT_SHOULDER: KEY_S, JOY_BUTTON_RIGHT_SHOULDER: KEY_W,
		JOY_BUTTON_DPAD_UP: Functions.MENU_UP, JOY_BUTTON_DPAD_DOWN: Functions.MENU_DOWN,
		JOY_BUTTON_DPAD_LEFT: Functions.MENU_LEFT, JOY_BUTTON_DPAD_RIGHT: Functions.MENU_RIGHT,
	},
	"axes": {
		JOY_AXIS_LEFT_X: Axis.BANK, JOY_AXIS_LEFT_Y: Axis.PITCH, JOY_AXIS_RIGHT_X: Axis.YAW,
		JOY_AXIS_TRIGGER_LEFT: Axis.LESS, JOY_AXIS_TRIGGER_RIGHT: Axis.MORE,
	},
	"cards": [
		["Left shoulder", "ShoulderLeft", 0, [JOY_BUTTON_LEFT_SHOULDER]], ["Left stick click", "StickLeft", 0, [JOY_BUTTON_LEFT_STICK]],
		["Back", "Back", 0, [JOY_BUTTON_BACK]],
		["D-pad", "Cross", 0, [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT]],
		["Right shoulder", "ShoulderRight", 1, [JOY_BUTTON_RIGHT_SHOULDER]], ["Y", "Y", 1, [JOY_BUTTON_Y]], ["B", "B", 1, [JOY_BUTTON_B]],
		["X", "X", 1, [JOY_BUTTON_X]], ["A", "A", 1, [JOY_BUTTON_A]], ["Start", "Start", 1, [JOY_BUTTON_START]],
		["Guide", "Guide", 1, [JOY_BUTTON_GUIDE]], ["Right stick click", "StickRight", 1, [JOY_BUTTON_RIGHT_STICK]],
	],
	"levers": ["Left stick  ↔", "Left stick  ↕", "Right stick  ↔", "Right stick  ↕", "Left trigger", "Right trigger"],
}
## Any stick that nobody has described.
const JOYSTICK := {
	"title": "Joystick", "picture": "Stick", "stick": true,
	"buttons": {
		0: KEY_SPACE, 1: KEY_Z, 2: KEY_T, 3: KEY_J, 4: Functions.FLARES, 5: Functions.CHAFF, 6: KEY_ESCAPE,
		7: KEY_I, 8: KEY_C, 9: KEY_V, 10: KEY_G,
		11: Functions.LOOK_UP, 12: Functions.LOOK_DOWN, 13: Functions.LOOK_LEFT, 14: Functions.LOOK_RIGHT,
	},
	"axes": {0: Axis.BANK, 1: Axis.PITCH, 2: Axis.YAW, 3: Axis.LEVER},
	"cards": PLAIN_CARDS, "levers": ["Stick  ↔", "Stick  ↕", "Axis 3", "Axis 4", "Axis 5", "Axis 6"],
}
## Its third axis is the wheel, which has always been the rudder here.
const COMBATSTICK := {
	"title": "CH Combatstick", "picture": "Stick", "stick": true,
	"buttons": {
		0: KEY_SPACE, 1: KEY_Z, 2: KEY_C, 3: KEY_I, 4: KEY_M, 5: KEY_ESCAPE, 6: KEY_J,
		7: Functions.FLARES, 8: Functions.CHAFF, 9: KEY_S, 10: KEY_W,
		11: Functions.LOOK_UP, 12: Functions.LOOK_DOWN, 13: Functions.LOOK_LEFT, 14: Functions.LOOK_RIGHT,
	},
	"axes": {0: Axis.BANK, 1: Axis.PITCH, 2: Axis.YAW, 4: Axis.LESS, 5: Axis.MORE},
	"cards": PLAIN_CARDS, "levers": ["Stick  ↔", "Stick  ↕", "Wheel"],
}
## Numbers from the maker's sheet, which doesn't mention buttons 17-19.
const FIGHTERSTICK := {
	"title": "CH Fighterstick", "picture": "Stick", "stick": true, "apart": 19,
	"buttons": {
		0: KEY_SPACE, 1: KEY_Z, 2: KEY_T, 3: KEY_ESCAPE,
		4: KEY_J, 5: KEY_EQUAL, 6: KEY_MASK_SHIFT | KEY_N, 7: KEY_MINUS,
		8: KEY_I, 9: KEY_V, 10: KEY_C, 11: KEY_G,
		12: Functions.FLARES, 13: KEY_E, 14: Functions.CHAFF, 15: KEY_Q,
		POV.up: Functions.LOOK_UP, POV.down: Functions.LOOK_DOWN, POV.left: Functions.LOOK_LEFT, POV.right: Functions.LOOK_RIGHT,
	},
	"axes": {0: Axis.BANK, 1: Axis.PITCH, 2: Axis.LEVER},
	"cards": [
		["Red button", "Red", 0, [1]], ["Side button", "Side", 0, [2]], ["Trigger", "Trigger", 0, [0]],
		["Side hat", "HatSide", 0, [12, 13, 14, 15]], ["Pinky button", "Pinky", 0, [3]],
		["POV hat", "HatPov", 1, [POV.up, POV.right, POV.down, POV.left]],
		["Right hat", "HatRight", 1, [8, 9, 10, 11]], ["Left hat", "HatLeft", 1, [4, 5, 6, 7]],
	],
	"levers": ["Stick  ↔", "Stick  ↕", "Wheel"],
}
## Names of Godot's outputs in the order of their numbers.
const OUTPUTS := ["a", "b", "x", "y", "back", "guide", "start", "leftstick", "rightstick", "leftshoulder", "rightshoulder",
	"dpup", "dpdown", "dpleft", "dpright", "misc1", "paddle1", "paddle2", "paddle3", "paddle4", "touchpad"]

static func find(device: String, gamepad: bool) -> Dictionary:
	var wanted := device.to_upper()
	for layout in [FIGHTERSTICK, COMBATSTICK]:
		if wanted.contains(layout.title.trim_prefix("CH ").to_upper()):
			return layout
	return GAMEPAD if gamepad else JOYSTICK

## A copy that the pilot can change: the function of each button, and the job of each axis
## and whether it runs backward.
static func profile(layout: Dictionary) -> Dictionary:
	var axes := {}
	for index in layout.axes:
		axes[index] = [layout.axes[index], false]
	return {"buttons": layout.buttons.duplicate(), "axes": axes}

## Keep the numbers of the buttons and axes and move the POV hat away from them.
static func mapping(guid: String, device: String, layout: Dictionary) -> String:
	var parts := [guid, device.replace(",", " ")]
	for index in layout.apart:
		parts.append("%s:b%d" % [OUTPUTS[index], index])
	parts.append_array(["misc2:h0.1", "misc3:h0.4", "misc4:h0.8", "misc5:h0.2", "leftx:a0", "lefty:a1", "rightx:a2"])
	return ",".join(parts)

## Profiles as the settings file keeps them, by the name of the device.
static func unpack(data: Variant) -> Dictionary:
	var profiles := {}
	if not data is Dictionary:
		return profiles
	for device in data:
		var saved = data[device]
		if not saved is Dictionary or not saved.get("buttons") is Dictionary or not saved.get("axes") is Dictionary:
			continue
		var mine := {"buttons": {}, "axes": {}}
		for index in saved.buttons:
			var does = saved.buttons[index]
			if index.is_valid_int() and does is float and (does == Functions.NONE or Functions.title(int(does)) != ""):
				mine.buttons[int(index)] = int(does)
		for index in saved.axes:
			var job = saved.axes[index]
			if index.is_valid_int() and job is Array and job.size() == 2 and job[0] is float and job[1] is bool \
					and job[0] >= 0 and job[0] < JOBS.size():
				mine.axes[int(index)] = [int(job[0]), job[1]]
		profiles[device] = mine
	return profiles
