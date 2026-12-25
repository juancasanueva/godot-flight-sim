extends Control
## The Joystick tab of the settings: the stick or gamepad in use, as a picture that follows it,
## and what each of its buttons and axes does. Choose one here or press it on the stick; then
## press a key, or pick a function by name.

const Hud := preload("res://flight/hud.gd")
const Picture := preload("res://flight/settings/stick_picture.gd")
const Functions := preload("res://flight/pilot/functions.gd")
const Layouts := preload("res://flight/pilot/layouts.gd")
const TEAL := Color("94e2e0")
const INFO := Color("acbfce")
const BACK := Color("0d1925")
const VIEW := Rect2(548, 226, 504, 500)
const PICKER := Rect2(140, 184, 1320, 544)
const SIDES := [Vector2(50, 184), Vector2(1072, 184)]
const WIDE := 478.0
const ROW := 38.0
const HAT_ROW := 31.0
const STRAY := Rect2(561, 698, WIDE, ROW)
const ARROWS := ["↑", "→", "↓", "←"]
const SIGNS := {KEY_UP: "↑", KEY_DOWN: "↓", KEY_ESCAPE: "Esc", KEY_MINUS: "−", KEY_EQUAL: "=", KEY_COMMA: ",", KEY_PERIOD: "."}
const PUSHES := [Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(-1, 0, 0)]
var menu: Control # Its parent, which owns the frame, the fonts and the keyboard's keys.
var device := -1
var layout := {}
var profile := {}
var rows: Array[Dictionary] = []
var cards: Array[Dictionary] = []
var focus := -1
var choosing := false
var pressed := {}
var axes := {}
var stray := -1 # The last button pressed that has no card.
var picture: Picture
var _hover := -1
var _offer := {} # The function under the pointer.

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()

func open() -> void:
	if not picture:
		picture = Picture.new()
		add_child(picture)
	picture.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	choosing = false
	focus = -1
	refresh()
	_sync()
	show()

func close() -> void:
	if picture:
		picture.render_target_update_mode = SubViewport.UPDATE_DISABLED
	hide()

## Follow the controller used last, or the first one there is.
func refresh() -> void:
	var pad = menu.get_parent().pad
	var connected := Input.get_connected_joypads()
	var next: int = pad.device
	if next < 0:
		next = device if device in connected else (connected[0] if connected.size() > 0 else -1)
	if next != device:
		device = next
		_sync()
		stray = -1
		focus = -1
		choosing = false
	layout = pad.layout_of(device) if device >= 0 else Layouts.JOYSTICK
	profile = pad.profile_of(device) if device >= 0 else Layouts.profile(layout)
	picture.show_kind(layout.picture)
	_arrange()

## Where its buttons and axes are now.
func _sync() -> void:
	var pad = menu.get_parent().pad
	pressed.clear()
	axes.clear()
	for axis in 6:
		axes[axis] = Input.get_joy_axis(device, axis) if device in Input.get_connected_joypads() else 0.0
	if device == pad.device:
		axes.merge(pad.raw, true)
		for index in pad.buttons:
			pressed[index] = pad.buttons[index] > 0

func _arrange() -> void:
	rows.clear()
	cards.clear()
	if device < 0:
		return
	var below := [SIDES[0], SIDES[1]]
	var levers: Array = layout.levers
	for card in layout.cards:
		var at: Vector2 = below[card[2]]
		var hat: bool = card[3].size() > 1
		var box := Rect2(at, Vector2(WIDE, 27 + HAT_ROW * 4 if hat else ROW))
		cards.append({"title": card[0], "part": card[1], "rect": box, "side": card[2], "hat": hat, "buttons": card[3]})
		for i in card[3].size():
			rows.append({"button": card[3][i], "part": card[1], "arrow": ARROWS[i] if hat else "", "title": "" if hat else card[0],
				"rect": Rect2(at + Vector2(0, 27 + HAT_ROW * i), Vector2(WIDE, HAT_ROW - 1)) if hat else box})
		below[card[2]] = at + Vector2(0, box.size.y + 6)
	var at: Vector2 = below[0]
	for axis in levers.size():
		rows.append({"axis": axis, "part": _axis_part(axis), "title": levers[axis], "rect": Rect2(at, Vector2(WIDE, HAT_ROW - 1))})
		at.y += HAT_ROW
	if stray >= 0:
		rows.append({"button": stray, "part": "", "arrow": "", "title": "", "rect": STRAY})
	focus = mini(focus, rows.size() - 1)

func _axis_part(axis: int) -> String:
	if layout.picture == "Gamepad":
		return ["StickLeft", "StickLeft", "StickRight", "StickRight", "TriggerLeft", "TriggerRight"][axis]
	return "Wheel" if layout.levers[axis] == "Wheel" else ""

func find_button(index: int) -> int:
	for i in rows.size():
		if rows[i].get("button", -1) == index:
			return i
	return -1

func find_axis(index: int) -> int:
	for i in rows.size():
		if rows[i].get("axis", -1) == index:
			return i
	return -1

## An event of the controller itself.
func sense(event: InputEvent) -> void:
	if event.device != device:
		refresh()
		if event.device != device:
			return
	if event is InputEventJoypadMotion:
		axes[event.axis] = event.axis_value
		return
	pressed[event.button_index] = event.pressed
	if event.pressed:
		if find_button(event.button_index) < 0:
			stray = event.button_index
			_arrange()
		focus = find_button(event.button_index)
		menu.message = ""
		menu.queue_redraw()

## Keys and mouse. True when the page used the event.
func handle(event: InputEvent) -> bool:
	if event is InputEventKey:
		return event.pressed and not event.echo and _key(event)
	if not event is InputEventMouse:
		return false
	var p: Vector2 = (event.position - menu.origin()) / menu.zoom()
	_hover = -1
	_offer = {}
	if choosing:
		for offer in _offers():
			if offer.rect.has_point(p):
				_offer = offer
	else:
		for i in rows.size():
			if rows[i].rect.has_point(p):
				_hover = i
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return choosing
	if choosing:
		if not _offer.is_empty():
			_give(_offer.function)
		elif not PICKER.has_point(p):
			choosing = false
		return true
	if _hover < 0:
		return false
	menu.message = ""
	focus = _hover
	if rows[focus].has("button"):
		choosing = true
	elif reverse_rect(focus).has_point(p):
		_change_axis(0)
	else:
		_change_axis(-1 if p.x < next_rect(focus).position.x - 60 else 1)
	return true

func _key(event: InputEventKey) -> bool:
	menu.message = ""
	if choosing:
		if event.keycode == KEY_ESCAPE:
			choosing = false
		elif event.keycode not in [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META]:
			var plain: InputEventKey = menu.translate(event)
			var function := Functions.from_key(plain) if plain else Functions.NONE
			if function == Functions.NONE:
				menu.message = "That key does nothing in the game. Press another, or click a function."
			else:
				_give(function)
		return true
	if rows.is_empty() or event.keycode not in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]:
		return false
	var axis: bool = focus >= 0 and rows[focus].has("axis")
	match event.keycode:
		KEY_UP: focus = wrapi(focus - 1, 0, rows.size())
		KEY_DOWN: focus = wrapi(focus + 1, 0, rows.size())
		KEY_LEFT, KEY_RIGHT:
			if axis:
				_change_axis(1 if event.keycode == KEY_RIGHT else -1)
		_:
			if axis:
				_change_axis(0)
			elif focus >= 0:
				choosing = true
	return true

func _give(function: int) -> void:
	profile.buttons[rows[focus].button] = function
	choosing = false
	_keep()

## Step through the jobs of an axis, or reverse it with 0.
func _change_axis(step: int) -> void:
	var axis: int = rows[focus].axis
	var now: Array = profile.axes.get(axis, [Layouts.Axis.NONE, false])
	profile.axes[axis] = [now[0], not now[1]] if step == 0 else [wrapi(now[0] + step, 0, Layouts.JOBS.size()), now[1]]
	_keep()

func _keep() -> void:
	menu.get_parent().pad.remember(device, profile)

func reset() -> void:
	if device >= 0:
		menu.get_parent().pad.forget(device)
		choosing = false
		refresh()

func reverse_rect(index: int) -> Rect2:
	var box: Rect2 = rows[index].rect
	return Rect2(box.end.x - 88, box.position.y + 3, 82, box.size.y - 6)

func next_rect(index: int) -> Rect2:
	var box: Rect2 = rows[index].rect
	return Rect2(box.end.x - 122, box.position.y, 26, box.size.y)

func _offers() -> Array[Dictionary]:
	var offers: Array[Dictionary] = []
	for column in Functions.GROUPS.size():
		var functions: Dictionary = Functions.GROUPS[column][1]
		for i in functions.size():
			offers.append({"function": functions.keys()[i], "title": functions.values()[i],
				"rect": Rect2(PICKER.position + Vector2(20 + column * 258, 116 + i * 30), Vector2(248, 28))})
	offers.append({"function": Functions.NONE, "title": "Nothing", "rect": Rect2(PICKER.position + Vector2(1052, 24), Vector2(248, 28))})
	return offers

func choice_rect(function: int) -> Rect2:
	for offer in _offers():
		if offer.function == function:
			return offer.rect
	return Rect2()

func _process(dt: float) -> void:
	if not visible:
		return
	var scale_: float = menu.zoom()
	# Twice as fine as the screen: bright edges against the dark page need it.
	var wanted := Vector2i((VIEW.size * minf(scale_, 1.4) * 2).round())
	if picture.size != wanted:
		picture.size = wanted
	var down := {}
	for card in cards:
		for i in card.buttons.size():
			if pressed.get(card.buttons[i], false):
				down[card.part] = down.get(card.part, Vector3.ZERO) + (PUSHES[i] if card.hat else Vector3(0, 0, 1))
	var chosen: String = rows[focus].part if focus >= 0 else ""
	picture.pose(axes, down, chosen, dt)
	queue_redraw()

# --- Drawing ----------------------------------------------------------------------------------------

func _text(at: Vector2, words: String, px := 17, tint := Hud.CLOUD, heavy := false, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0) -> void:
	var face: Font = menu.strong if heavy else ThemeDB.fallback_font
	draw_string(face, at, words, align, wide, px, tint)

## The key of the keyboard that does the same, as the pilot has it now.
func key_text(function: int) -> String:
	if function == Functions.FLARES or function == Functions.CHAFF:
		return ("Shift " if function == Functions.CHAFF else "") + menu.key_name(menu.bound(KEY_X))
	if function <= 0:
		return "Enter" if function == Functions.SELECT else ""
	var code: int = menu.bound(function & KEY_CODE_MASK)
	return ("Shift " if function & Functions.SHIFT else "") + SIGNS.get(code, menu.key_name(code))

func _cap(box: Rect2, words: String, tint := TEAL, back := Color("192d40")) -> void:
	draw_rect(box, back)
	_text(Vector2(box.position.x, box.get_center().y + 5), words, 14, tint, true, HORIZONTAL_ALIGNMENT_CENTER, box.size.x)

func _draw() -> void:
	draw_set_transform(menu.origin(), 0, Vector2.ONE * menu.zoom())
	draw_texture_rect(picture.get_texture(), VIEW, false, Color.WHITE if device >= 0 else Color(1, 1, 1, .35))
	if device < 0:
		_text(Vector2(550, 470), "No joystick connected", 26, Hud.CLOUD, true, HORIZONTAL_ALIGNMENT_CENTER, 500)
		_text(Vector2(550, 502), "Plug one in and it appears here.", 17, INFO, false, HORIZONTAL_ALIGNMENT_CENTER, 500)
		return
	_text(Vector2(VIEW.position.x, 207), layout.title, 24, Hud.GOLD, true, HORIZONTAL_ALIGNMENT_CENTER, VIEW.size.x)
	_text(Vector2(VIEW.position.x, 229), menu.get_parent().pad.joy_name(device), 13, INFO, false, HORIZONTAL_ALIGNMENT_CENTER, VIEW.size.x)
	for card in cards:
		_draw_card(card)
	for i in rows.size():
		_draw_row(i)
	if choosing:
		_draw_choices()

func _draw_card(card: Dictionary) -> void:
	var box: Rect2 = card.rect
	var used: bool = focus >= 0 and rows[focus].part == card.part and card.part != ""
	var down := false
	for index in card.buttons:
		down = down or pressed.get(index, false)
	draw_rect(box, Color("14263680"))
	if card.hat:
		_text(box.position + Vector2(12, 19), card.title, 15, Hud.GOLD if used else INFO, true)
	if card.part == "" or not picture.has_part(card.part):
		return
	# A line to the part in the picture.
	var tint := TEAL if down else (Hud.GOLD if used else Color("4d6b80"))
	var right: bool = card.side == 1
	var from := Vector2(box.position.x if right else box.end.x, box.get_center().y)
	var to := VIEW.position + picture.place(card.part) * VIEW.size
	var elbow := Vector2(from.x + (-26 if right else 26), from.y)
	draw_polyline([from, elbow, to], tint, 1.6 if used or down else 1.0, true)
	draw_circle(to, 3.5 if used or down else 2.5, tint, true, -1, true)

func _draw_row(index: int) -> void:
	var row: Dictionary = rows[index]
	var box: Rect2 = row.rect
	var chosen := index == focus
	var down: bool = row.has("button") and pressed.get(row.button, false)
	draw_rect(box, Color("2c6470") if down else (Color("274256") if chosen else Color("1b3042") if index == _hover else Color("142637")))
	if chosen:
		draw_rect(Rect2(box.position, Vector2(3, box.size.y)), Hud.GOLD)
	var base := box.get_center().y + 6
	if row.has("axis"):
		_draw_axis(row, index, base)
		return
	var number: int = row.button + 1
	var numbered: bool = layout.stick and row.button < 21 and not (row.arrow != "" and layout == Layouts.JOYSTICK)
	if numbered or row.arrow != "":
		_cap(Rect2(box.position.x + 10, box.position.y + 5, 30, box.size.y - 10), str(number) if numbered else row.arrow, INFO)
	var x := box.position.x + (52 if numbered or row.arrow != "" else 14)
	if row.arrow != "":
		if numbered:
			_text(Vector2(x, base), row.arrow, 17, INFO, true)
			x += 28
	else:
		var title: String = row.title if row.title != "" else "Button %d" % number
		_text(Vector2(x, base), title, 16, Hud.GOLD if chosen else INFO)
		x = box.position.x + 192
	var function: int = profile.buttons.get(row.button, Functions.NONE)
	var words := Functions.title(function)
	_text(Vector2(x, base), words if words != "" else "—", 17, Hud.CLOUD, chosen, HORIZONTAL_ALIGNMENT_LEFT, box.end.x - 104 - x)
	var key := key_text(function)
	if key != "":
		_cap(Rect2(box.end.x - 98, box.position.y + 4, 90, box.size.y - 8), key)

func _draw_axis(row: Dictionary, index: int, base: float) -> void:
	var box: Rect2 = row.rect
	var now: Array = profile.axes.get(row.axis, [Layouts.Axis.NONE, false])
	_text(Vector2(box.position.x + 12, base), row.title, 15, Hud.GOLD if index == focus else INFO)
	# Where the axis stands, from its middle; a lever and a trigger, from their end.
	var bar := Rect2(box.position.x + 118, box.get_center().y - 3, 92, 6)
	var value: float = clampf(axes.get(row.axis, 0.0), -1, 1) * (-1 if now[1] else 1)
	draw_rect(bar, Color("0b151f"))
	if now[0] == Layouts.Axis.LEVER:
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * (.5 - value * .5), bar.size.y)), TEAL)
	elif now[0] in [Layouts.Axis.MORE, Layouts.Axis.LESS]:
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * maxf(0, value), bar.size.y)), TEAL)
	else:
		var middle := bar.get_center().x
		draw_rect(Rect2(minf(middle, middle + value * bar.size.x * .5), bar.position.y, absf(value) * bar.size.x * .5, bar.size.y), TEAL)
		draw_rect(Rect2(middle - 1, bar.position.y - 2, 2, bar.size.y + 4), INFO)
	_text(Vector2(box.position.x + 222, base), "‹", 20, INFO)
	_text(Vector2(box.position.x + 236, base), Layouts.JOBS[now[0]], 16, Hud.CLOUD if now[0] else INFO, index == focus, HORIZONTAL_ALIGNMENT_CENTER, 122)
	_text(next_rect(index).position + Vector2(8, base - box.position.y), "›", 20, INFO)
	_cap(reverse_rect(index), "Reversed" if now[1] else "Reverse", Hud.INK if now[1] else INFO, Hud.GOLD if now[1] else Color("192d40"))

func _draw_choices() -> void:
	var row: Dictionary = rows[focus]
	draw_rect(Rect2(0, 172, 1600, 572), Color(BACK, .82))
	draw_rect(PICKER, Color("12222f"))
	draw_rect(PICKER, Color("3a566a"), false, 1.0)
	draw_rect(Rect2(PICKER.position, Vector2(PICKER.size.x, 3)), Hud.GOLD)
	var title: String = row.title
	for card in cards:
		if row.button in card.buttons and card.hat:
			title = card.title + "  " + row.arrow
	if title == "":
		title = "Button %d" % (row.button + 1)
	_text(PICKER.position + Vector2(24, 44), title, 26, Hud.CLOUD, true)
	_text(PICKER.position + Vector2(24, 72), "Press the key it should be, or click what it should do.   Esc   Leave it as it is", 16, INFO)
	for column in Functions.GROUPS.size():
		_text(PICKER.position + Vector2(28 + column * 258, 106), Functions.GROUPS[column][0], 14, Hud.GOLD, true)
	var now: int = profile.buttons.get(row.button, Functions.NONE)
	for offer in _offers():
		var box: Rect2 = offer.rect
		var current: bool = offer.function == now
		var over: bool = _offer.get("function", 1) == offer.function and not _offer.is_empty()
		draw_rect(box, Color("334f64") if over else (Color("274256") if current else Color("192d40")))
		if current:
			draw_rect(Rect2(box.position, Vector2(3, box.size.y)), Hud.GOLD)
		_text(Vector2(box.position.x + 10, box.get_center().y + 6), offer.title, 15, Hud.GOLD if current else Hud.CLOUD, current)
		_text(Vector2(box.position.x, box.get_center().y + 5), key_text(offer.function), 12, TEAL, false, HORIZONTAL_ALIGNMENT_RIGHT, box.size.x - 8)
