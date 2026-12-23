extends RefCounted
## Standard gamepads and the first three raw axes of a generic joystick.
signal combatstick_disconnected

const BUTTONS := {
	JOY_BUTTON_A: KEY_SPACE, JOY_BUTTON_START: KEY_ESCAPE, JOY_BUTTON_B: KEY_R,
	JOY_BUTTON_X: KEY_C, JOY_BUTTON_Y: KEY_I, JOY_BUTTON_BACK: KEY_M,
	JOY_BUTTON_DPAD_UP: KEY_UP, JOY_BUTTON_DPAD_DOWN: KEY_DOWN,
	JOY_BUTTON_DPAD_LEFT: KEY_LEFT, JOY_BUTTON_DPAD_RIGHT: KEY_RIGHT,
}
## Its buttons 2, 6 and 7, in the raw order that the stick reports: weapons, pause, and a look
## at the instruments.
const COMBATSTICK := {JOY_BUTTON_B: KEY_Z, JOY_BUTTON_GUIDE: KEY_ESCAPE, JOY_BUTTON_START: KEY_J}
var device := -1
var combatstick := false
var axes := {}
var buttons := {}

func joy_name(id: int) -> String:
	return Input.get_joy_name(id)

func connection(id: int, connected: bool) -> void:
	if not connected and id == device:
		if combatstick:
			combatstick_disconnected.emit()
		combatstick = false
		device = -1
		axes.clear()
		buttons.clear()

func accept(event: InputEvent) -> Key:
	if not (event is InputEventJoypadMotion or event is InputEventJoypadButton):
		return KEY_NONE
	if event is InputEventJoypadMotion and absf(event.axis_value) < 0.14 and device != event.device:
		return KEY_NONE
	if event.device != device:
		connection(device,false)
		device = event.device
		combatstick = joy_name(device).to_upper().contains("COMBATSTICK")
	if event is InputEventJoypadMotion:
		var v: float = event.axis_value
		axes[event.axis] = signf(v)*clampf((absf(v)-0.14)/0.86,0,1)
	else:
		buttons[event.button_index] = float(event.pressed)
		if combatstick and event.pressed and COMBATSTICK.has(event.button_index):
			return COMBATSTICK[event.button_index]
		if event.pressed or (combatstick and event.button_index == JOY_BUTTON_A):
			return BUTTONS.get(event.button_index,KEY_NONE)
	return KEY_NONE

## Both sticks clicked in: the ejection handle.
func sticks_pressed() -> bool:
	return not combatstick and buttons.get(JOY_BUTTON_LEFT_STICK, 0) > 0 and buttons.get(JOY_BUTTON_RIGHT_STICK, 0) > 0

func hat() -> Vector2:
	if not combatstick:
		return Vector2.ZERO
	return Vector2(
		buttons.get(JOY_BUTTON_DPAD_RIGHT, 0) - buttons.get(JOY_BUTTON_DPAD_LEFT, 0),
		buttons.get(JOY_BUTTON_DPAD_DOWN, 0) - buttons.get(JOY_BUTTON_DPAD_UP, 0)
	).normalized()

func stick() -> Vector3:
	return Vector3(axes.get(JOY_AXIS_LEFT_X,0),axes.get(JOY_AXIS_LEFT_Y,0),axes.get(JOY_AXIS_RIGHT_X,0))

func power() -> float:
	var up := maxf(axes.get(JOY_AXIS_TRIGGER_RIGHT,0),buttons.get(JOY_BUTTON_RIGHT_SHOULDER,0))
	var down := maxf(axes.get(JOY_AXIS_TRIGGER_LEFT,0),buttons.get(JOY_BUTTON_LEFT_SHOULDER,0))
	return up-down
