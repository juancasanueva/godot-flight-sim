extends Control
const Title := preload("res://flight/title.gd")
## Reference only. The flight, chart and controller handlers own input.
const Hud := preload("res://flight/hud.gd")
const CANVAS := Vector2(1600, 900)
const CLOSE := Rect2(1310, 37, 232, 48)
const TEAL := Color("90dedc")
const KEY_BG := Color("22394b")
const LINE := Color("324859")
const FLIGHT := [
	["Enter / Esc", "Start, pause, resume or retry"],
	["R", "Restart route  (twice in flight)"],
	["Mouse", "Mouse Stick or Mouse Aim (F2)"],
	["A / D   or   ← / →", "Bank left / right"],
	["↓ / ↑", "Pull up / dive"],
	["Q / E", "Yaw left / right"],
	["W / S", "Throttle up / down"],
	["W + ↓", "Runway takeoff • Hold W on deck"],
	["Hold S", "Assist landing and brake"],
	["Z", "Guns → short → long → AGM → Safe"],
	["Space / left mouse", "Hold for guns • Tap for missile"],
	["T", "Next range target when armed"],
	["Hold Backspace", "Eject"],
]
const VIEWS := [
	["C", "Cycle chase and forward views"],
	["I / Shift + I", "Cockpit / switch panel (5–8)"],
	["V", "Side view • Hangar: walk (WASD)"],
	["Right drag", "Look around or orbit in photo"],
	["G / Shift + G", "Flyby / next • Hangar: service gear"],
	["X", "Spotter • Dogfight: flares / + Shift chaff"],
	["Comma / Shift + ,", "Wingmen / formation • War: attack"],
	["Period", "Formation shot • War: wingmen back"],
	["Wheel", "Cockpit: zoom in / out"],
	["J", "Cockpit: recenter, reset zoom • Lean in"],
	["- / =", "F-16: next left / right display page"],
	["H / Shift + N", "Instruments / cockpit night vision"],
]
const CINEMA := [
	["P / Esc", "Toggle photo mode / exit photo"],
	["Wheel / + / = / −", "Zoom photo  •  includes numpad"],
	["J", "Save photo without overlays"],
	["Tab", "Switch orbit / free drone"],
	["W S / A D", "Drone forward, back / strafe"],
	["Q / E", "Drone down / up"],
	["Shift", "Move drone faster"],
]
const REPLAY := [
	["L / Shift + L", "Replay / auto highlights"],
	["Enter / Esc / Space", "Pause or play / leave replay"],
	["← / →   or drag", "Seek by 1 second or drag bar"],
	["Home / End", "First / last frame"],
	["↓ / ↑", "Slower / faster playback"],
	["G", "Round / impact / director camera"],
	["J / Esc", "Export movie / cancel export"],
]
const WORLD := [
	["U", "Cycle lighting presets"],
	["Y", "Toggle time lapse"],
	["[ / ]", "Move time back / ahead 15 min"],
	["B", "Cycle fair, rain and storm"],
	["F", "Toggle fog bank"],
]
const DISPLAY := [
	["F3 / Shift + M", "Missions and medals"],
	["F1", "Show or hide this guide"],
	["K", "Cycle graphics quality"],
	["N", "Radio on / off"],
	["F11", "Toggle fullscreen"],
	["F2", "Settings and keybindings"],
	["Tab", "Hangar: ←/→ jet • 5 kit • U: crew • Y fold"],
	["Shift + F2", "Benchmark on start screen"],
]
const PITCH := {"FLIGHT": 20.5, "CAMERA": 22, "STARTING LOCATIONS": 25, "DISPLAY & AUDIO": 25, "PHOTO & DRONE": 27.5}
const MAP := [
	["M", "Flight map • 13–14 Carrier • 15 Range"],
	["Tab   •   ↑ / ↓", "Routes or airports • select a start"],
	["Click pin / row", "Select  •  double-click to fly"],
	["Click land / water", "Place a custom start"],
	["← / →   or   wheel", "Adjust custom heading by 5°"],
	["Enter / Space", "Launch selected flight"],
	["Esc", "Close without launching"],
]
const PAD := [
	["Left stick", "Bank and pitch  •  axes 0, 1"],
	["Right stick X", "Yaw  •  axis 2"],
	["RT, RB / LT, LB", "Throttle up / down"],
	["Gamepad A / Start", "Start, pause or resume flight"],
	["Gamepad B", "Restart route  (twice in flight)"],
	["X / Y", "Cycle camera / cockpit"],
	["Back / D-pad", "Toggle map / select route"],
	["F2 → Joystick", "See and change every button"],
]

var bold := FontVariation.new()
var routes := []

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bold.base_font = ThemeDB.fallback_font
	bold.variation_embolden = 0.9
	var starts: Array = get_parent().starts
	routes = [
		["1 / 2", starts[0][2] + " / " + starts[1][2]],
		["3 / 4", starts[2][2] + " / " + starts[3][2]],
		["5", starts[4][2]],
		["6 / 7", starts[5][2] + " / " + starts[6][2]],
		["Shift + 6", get_parent().panel.switches.field_name + " cold start • click or use 1–4"],
		["8 / 9", starts[7][2] + " / " + starts[8][2]],
		["0  (zero)", starts[9][2]],
		["O", "Start or switch sightseeing tour"],
	]
	resized.connect(queue_redraw)
	hide()

func scale_factor() -> float:
	return minf(size.x / CANVAS.x, size.y / CANVAS.y)

func offset() -> Vector2:
	return (size - CANVAS * scale_factor()) * 0.5

func close_rect() -> Rect2:
	return Rect2(offset() + CLOSE.position * scale_factor(), CLOSE.size * scale_factor())

func handle(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		hide()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if close_rect().has_point(event.position):
			hide()
	elif event is InputEventMouseMotion:
		queue_redraw()

func label(p: Vector2, text: String, px: int, color: Color, heavy := false) -> void:
	var face: Font = bold if heavy else ThemeDB.fallback_font
	draw_string(face, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

func group(x: float, y: float, title: String, rows: Array) -> void:
	draw_line(Vector2(x,y), Vector2(x+468,y), LINE, 1)
	draw_line(Vector2(x,y), Vector2(x+40,y), Hud.GOLD, 3)
	label(Vector2(x,y+26), title, 18, Hud.GOLD, true)
	for row in rows:
		var cap_text: String = row[0] if title == "GAMEPAD & JOYSTICK" else get_parent().settings.hints(row[0])
		var width := bold.get_string_size(cap_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		var pitch: float = PITCH.get(title, 30)
		var tall := minf(24, pitch-1.5)
		var cap := Rect2(x, y+48-tall*0.5, maxf(34,width+18), tall)
		draw_rect(cap, KEY_BG)
		label(Vector2(cap.get_center().x-width*0.5,y+54), cap_text, 16, TEAL, true)
		label(Vector2(x+174,y+54), row[1], 17, Hud.CLOUD)
		y += pitch

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size), Color("0d1925"))
	draw_set_transform(offset(), 0, Vector2.ONE * scale_factor())
	for i in 3:
		draw_line(Vector2(60+i*12,77), Vector2(74+i*12,47), Hud.GOLD, 7, true)
	label(Vector2(121,76), "Controls", 36, Hud.CLOUD, true)
	label(Vector2(325,72), Title.TEXT + "     /     KEYBOARD, MOUSE & GAMEPAD", 16, Color("a3b8c5"), true)
	draw_rect(CLOSE, Color("ffe1a1") if close_rect().has_point(get_local_mouse_position()) else Hud.GOLD)
	label(CLOSE.position + Vector2(31,31), "F1  /  Esc      Close", 19, Hud.INK, true)
	group(58, 112, "FLIGHT", FLIGHT)
	group(58, 422, "STARTING LOCATIONS", routes)
	group(58, 666, "LIGHT & WEATHER", WORLD)
	group(566, 112, "CAMERA", VIEWS)
	group(566, 419, "PHOTO & DRONE", CINEMA)
	group(566, 650, "REPLAY", REPLAY)
	group(1074, 112, "FLIGHT MAP", MAP)
	group(1074, 374, "GAMEPAD & JOYSTICK", PAD)
	group(1074, 666, "DISPLAY & AUDIO", DISPLAY)
