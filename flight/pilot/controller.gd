extends RefCounted
## One stick or gamepad at a time: the one used last. Its profile says what each button and
## axis does; the layouts hold the profiles that the game starts with.
signal disconnected

const Functions := preload("res://flight/pilot/functions.gd")
const Layouts := preload("res://flight/pilot/layouts.gd")
const DEAD_ZONE := .14
const STOP := .02 # Of a lever's travel at each end, where it counts as held against the stop.
const TAKE := .05 # Movement that puts a lever in command: past its own noise and out of a stop.
const FOLLOW := .41 # Power that a lever adds in a second, the same as a held key in flight.
var device := -1
var layout: Dictionary = Layouts.GAMEPAD
var profile: Dictionary = Layouts.profile(Layouts.GAMEPAD)
var chosen := {} # Profiles that the pilot changed, by the name of the device.
var axes := {} # Without the dead zone in the middle.
var raw := {}
var buttons := {}
var action := 0 # The function of the last event.
var _lever := -1 # The axis of the lever in command, once it has moved. -1 leaves the power to the keys.
var _rest := {} # Where each axis stood when it was not.

func joy_name(id: int) -> String:
	return Input.get_joy_name(id)

## Tests and other senders without a real device count as gamepads.
func is_gamepad(id: int) -> bool:
	return Input.is_joy_known(id) or not id in Input.get_connected_joypads()

func layout_of(id: int) -> Dictionary:
	return Layouts.find(joy_name(id), is_gamepad(id))

func profile_of(id: int) -> Dictionary:
	return chosen.get(joy_name(id), Layouts.profile(layout_of(id))).duplicate(true)

func remember(id: int, changed: Dictionary) -> void:
	chosen[joy_name(id)] = changed.duplicate(true)
	refresh()

func forget(id: int) -> void:
	chosen.erase(joy_name(id))
	refresh()

func refresh() -> void:
	if device >= 0:
		layout = layout_of(device)
		profile = profile_of(device)

func connection(id: int, connected: bool) -> void:
	if connected:
		_separate_hat(id)
	elif id == device:
		disconnected.emit()
		device = -1
		layout = Layouts.GAMEPAD
		profile = Layouts.profile(layout)
		axes.clear()
		raw.clear()
		buttons.clear()
		_rest.clear()
		_lever = -1

func _separate_hat(id: int) -> void:
	var guid := Input.get_joy_guid(id)
	var kind := layout_of(id)
	if kind.has("apart") and guid != "":
		var device_name := joy_name(id)
		Input.remove_joy_mapping(guid)
		Input.add_joy_mapping(Layouts.mapping(guid, device_name, kind), true)

## Take an event, and return the key that the rest of the game should see for it.
func accept(event: InputEvent) -> int:
	action = Functions.NONE
	if not (event is InputEventJoypadMotion or event is InputEventJoypadButton):
		return KEY_NONE
	if event is InputEventJoypadMotion and absf(event.axis_value) < DEAD_ZONE and device != event.device:
		return KEY_NONE
	if event.device != device:
		connection(device, false)
		device = event.device
		for axis in JOY_AXIS_SDL_MAX:
			_rest[axis] = Input.get_joy_axis(device, axis)
		refresh()
	if event is InputEventJoypadMotion:
		var v: float = event.axis_value
		raw[event.axis] = v
		if _job(event.axis) == Layouts.Axis.LEVER and absf(v - _rest.get(event.axis, 0.0)) > TAKE:
			_lever = event.axis
		axes[event.axis] = signf(v) * clampf((absf(v) - DEAD_ZONE) / (1 - DEAD_ZONE), 0, 1)
	else:
		buttons[event.button_index] = float(event.pressed)
		var does: int = profile.buttons.get(event.button_index, Functions.NONE)
		if event.pressed or does == KEY_SPACE: # Only fire needs to know the release.
			action = does
	return Functions.key(action)

func _job(axis: int) -> int:
	return profile.axes[axis][0] if profile.axes.has(axis) else Layouts.Axis.NONE

## How far a button with this function is pressed.
func holding(function: int) -> float:
	var most := 0.0
	for index in profile.buttons:
		if profile.buttons[index] == function:
			most = maxf(most, buttons.get(index, 0.0))
	return most

## Both sticks of a gamepad clicked in: the ejection handle, unless the pilot gave them other work.
func sticks_pressed() -> bool:
	if layout.stick:
		return false
	for index in [JOY_BUTTON_LEFT_STICK, JOY_BUTTON_RIGHT_STICK]:
		if buttons.get(index, 0) == 0 or not profile.buttons.get(index, Functions.NONE) in [Functions.FLARES, Functions.CHAFF]:
			return false
	return true

func hat() -> Vector2:
	return Vector2(holding(Functions.LOOK_RIGHT) - holding(Functions.LOOK_LEFT),
		holding(Functions.LOOK_DOWN) - holding(Functions.LOOK_UP)).normalized()

func stick() -> Vector3:
	var sum := Vector3(holding(KEY_D) - holding(KEY_A), holding(KEY_DOWN) - holding(KEY_UP), holding(KEY_E) - holding(KEY_Q))
	for index in profile.axes:
		var job := _job(index)
		if job in [Layouts.Axis.BANK, Layouts.Axis.PITCH, Layouts.Axis.YAW]:
			sum[job - Layouts.Axis.BANK] += axes.get(index, 0.0) * (-1 if profile.axes[index][1] else 1)
	return sum.clamp(-Vector3.ONE, Vector3.ONE)

## Command to the engine, -1 to 1, as from held keys. A lever holds one only against its stops.
func power() -> float:
	var up := holding(KEY_W)
	var down := holding(KEY_S)
	for index in profile.axes:
		var pull: float = axes.get(index, 0.0) * (-1 if profile.axes[index][1] else 1)
		match _job(index):
			Layouts.Axis.MORE: up = maxf(up, pull)
			Layouts.Axis.LESS: down = maxf(down, pull)
	if up > 0 or down > 0:
		release_lever()
		return up - down
	var asked := _asked()
	return 1.0 if asked > 1 - STOP else (-1.0 if asked >= 0 and asked < STOP else 0.0)

## Between its stops, a lever takes the throttle to where it stands.
func follow(throttle: float, dt: float) -> float:
	var asked := _asked()
	return throttle if asked < STOP or asked > 1 - STOP else move_toward(throttle, asked, dt * FOLLOW)

## Power that the lever asks for, or -1 without one.
func _asked() -> float:
	if _lever < 0 or _job(_lever) != Layouts.Axis.LEVER:
		return -1.0
	var v: float = raw.get(_lever, 0.0)
	return clampf((v if profile.axes[_lever][1] else -v) * .5 + .5, 0, 1)

## Until it moves again, so that keys and a new flight keep the power they set.
func release_lever() -> void:
	if _lever >= 0:
		_rest[_lever] = raw.get(_lever, 0.0)
		_lever = -1
