extends SceneTree

var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func axis(device: int, code: JoyAxis, value: float) -> InputEventJoypadMotion:
	var event := InputEventJoypadMotion.new()
	event.device = device
	event.axis = code
	event.axis_value = value
	return event

func _init() -> void:
	var handler = load("res://flight/pilot/controller.gd")
	if not handler:
		quit(1)
		return
	var pad = handler.new()
	pad.accept(axis(2,JOY_AXIS_LEFT_X,0.07))
	check(pad.stick() == Vector3.ZERO, "neutral stick dead zone")
	pad.accept(axis(2,JOY_AXIS_LEFT_X,-0.75))
	pad.accept(axis(2,JOY_AXIS_LEFT_Y,0.65))
	pad.accept(axis(2,JOY_AXIS_TRIGGER_RIGHT,1))
	check(pad.stick().x < -0.5 and pad.stick().y > 0.3 and pad.power() == 1, "analog controls")
	var button := InputEventJoypadButton.new()
	button.device = 2
	button.button_index = JOY_BUTTON_A
	button.pressed = true
	check(pad.accept(button) == KEY_SPACE, "primary button")
	pad.connection(2,false)
	check(pad.stick() == Vector3.ZERO and pad.power() == 0, "unplug clears axes")
	pad.accept(axis(1,JOY_AXIS_RIGHT_X,1))
	check(pad.stick().z == 1, "joystick twist")
	var mix = load("res://flight/pilot/mix.gd").new()
	mix.update(0.1, 180, 0.6, 90, false, false, 0.0)
	var outside: float = mix.engine_db
	check(mix.pitch > 1, "approaching flyby pitch")
	mix.update(0.1,180,0.6,-90,true,true,0.6)
	check(mix.engine_db < outside and mix.pitch < 1 and mix.bump > 0, "cockpit attenuation and roll")
	mix.update(0.1,0,0,0,true,true,0)
	check(mix.bump == 0, "no vibration at rest")
	print("Pilot checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
