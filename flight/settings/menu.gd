extends "res://flight/settings/preferences.gd"

const Title := preload("res://flight/title.gd")
const Hud := preload("res://flight/hud.gd")
const StickPage := preload("res://flight/settings/stick_page.gd")
const WHITE := Hud.CLOUD
const GOLD := Hud.GOLD
const TEAL := Color("94e2e0")
const INFO := Color("acbfce")
const BASE := Vector2(1600,900)
const APPLY := Rect2(475,782,246,60)
const RESET := Rect2(50,782,184,60)
const CANCEL := Rect2(246,782,206,60)
const PANEL := Rect2(0,0,770,900)
const TITLES := ["Graphics preset","3D resolution","Adaptive target","Performance overlay","Stick sensitivity","Airport radio","Sun date  /  PST",
	"Aircraft paint","Cinematic focus","Photo resolution","Flight controls","Mouse sensitivity","World scenery",
	"Scenery draw distance","Flight model"]
const TABS := ["Flight & graphics", "Keyboard", "Joystick"]
const DISTANCE_NAMES := ["Normal  ·  1×", "Extended  ·  1.5×", "Far  ·  2×", "Extreme  ·  3×"]
var strong := FontVariation.new()
var was_hud := false
var original := []
var previous_keys := []
var previous_sticks := {}
var keyboard := false
var page := StickPage.new() # The third tab draws itself.
var focus := 0
var listening := false
var hover := -1
var message := ""

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	strong.base_font = ThemeDB.fallback_font
	strong.variation_embolden = 0.9
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(queue_redraw)
	page.menu = self
	add_child(page)
	hide()

func open() -> void:
	var game := get_parent()
	was_hud = game.hud.visible
	game.hud.hide()
	values[0] = game.presentation.quality
	values[5] = int(game.audio.enabled)
	values[6] = game.weather.day_of_year
	values[7] = game.effects.livery
	values[8] = game.cinema.dof
	values[9] = game.cinema.capture_scale
	original = values.duplicate()
	previous_keys = keys.duplicate()
	previous_sticks = game.pad.chosen.duplicate(true)
	switch(0)
	show()

func switch(tab: int) -> void:
	keyboard = tab == 1
	if tab == 2:
		page.open()
	else:
		page.close()
	focus = 0
	hover = -1
	listening = false
	message = ""
	queue_redraw()

func done(keep: bool) -> void:
	if keep:
		var game := get_parent()
		if not save():
			message = "Could not save preferences. Try again or cancel."
			return
		# Network access starts only on confirmation, never on a preview.
		apply_scenery()
		game.sync_flight_model()
		if values[FLIGHT_CONTROLS] != original[FLIGHT_CONTROLS]:
			game.mouse_aim.reset()
		if values[7] != original[7] and not game.fleet.remember_paint(game.effects.trim.airframe, values[7]):
			message = "Settings saved, but aircraft paint could not be saved. Try again."
			return
	else:
		values = original
		keys = previous_keys
		get_parent().pad.chosen = previous_sticks
		get_parent().pad.refresh()
		apply()
	get_parent().hud.visible = was_hud
	page.close()
	hide()

## A stick was plugged in or taken out.
func device_changed(id: int, connected: bool) -> void:
	var game := get_parent()
	if page.visible:
		page.refresh()
		queue_redraw()
	elif connected and not visible:
		game.cinema.notice("%s connected    /    F2   Joystick setup" % game.pad.layout_of(id).title)

func zoom() -> float:
	return minf(size.x/BASE.x,size.y/BASE.y)

func origin() -> Vector2:
	return (size - BASE*zoom())*0.5

func screen(rect: Rect2) -> Rect2:
	return Rect2(origin() + rect.position*zoom(),rect.size*zoom())

func apply_rect() -> Rect2:
	return screen(APPLY)

func row(i: int) -> Rect2:
	if keyboard:
		return Rect2(50+int(i/10)*507,189+53*(i%10),478,47)
	return Rect2(50,175+36.6*i,671,36)

func binding_rect(i: int) -> Rect2:
	return screen(row(i))

func tab_rect(index: int) -> Rect2:
	return Rect2(50+index*224.5,110,222,55)

func count() -> int:
	return 0 if page.visible else (keys.size() if keyboard else values.size())

func reset() -> void:
	if page.visible:
		page.reset()
	else:
		defaults()

func change(delta: int) -> void:
	if keyboard:
		listening = true
		message = "Press a letter, [ or ], or F3–F10. Used keys swap.  Esc cancels."
	else:
		if focus == 6 and Input.is_key_pressed(KEY_SHIFT):
			delta *= 30
		var limits: Array = RANGES[focus]
		values[focus] = wrapi(values[focus]+delta,limits[0],limits[1]+1)
		apply()

func handle(event: InputEvent) -> void:
	if page.visible and page.handle(event):
		queue_redraw()
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if listening:
			if event.keycode == KEY_ESCAPE:
				listening = false
				message = ""
			elif valid_key(event.keycode):
				assign(focus,event.keycode)
				listening = false
				message = ""
		else:
			match event.keycode:
				KEY_F2,KEY_ESCAPE: done(false)
				KEY_TAB: switch(0 if page.visible else 2 if keyboard else 1)
				KEY_HOME: reset()
				KEY_ENTER,KEY_SPACE:
					if keyboard: change(1)
					else: done(true)
				KEY_UP,KEY_DOWN when not page.visible:
					focus = wrapi(focus + (1 if event.keycode == KEY_DOWN else -1),0,count())
				KEY_RIGHT,KEY_LEFT when not page.visible:
					var direction := 1 if event.keycode == KEY_RIGHT else -1
					if keyboard: focus = wrapi(focus+direction*10,0,count())
					else: change(direction)
	elif event is InputEventMouse:
		var p: Vector2 = (event.position-origin())/zoom()
		hover = -1
		for i in count():
			if row(i).has_point(p):
				hover = i
				break
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			listening = false
			message = ""
			if APPLY.has_point(p): done(true)
			elif CANCEL.has_point(p): done(false)
			elif RESET.has_point(p): reset()
			elif tab_rect(0).has_point(p): switch(0)
			elif tab_rect(1).has_point(p): switch(1)
			elif tab_rect(2).has_point(p): switch(2)
			elif hover >= 0:
				focus = hover
				change(-1 if p.x < 455 else 1)
	queue_redraw()

func label(pos: Vector2, text: String, px := 19, tint := WHITE, heavy := false, centered := false) -> void:
	var face: Font = strong if heavy else ThemeDB.fallback_font
	if centered:
		pos.x -= face.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x*0.5
	draw_string(face,pos,text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,tint)

func button(box: Rect2, text: String, primary := false) -> void:
	var over := screen(box).has_point(get_local_mouse_position())
	draw_rect(box,(Color("ffdc98") if over else GOLD) if primary else (Color("334f64") if over else Color("203447")))
	label(box.get_center()+Vector2(0,7),text,18,Hud.INK if primary else WHITE,true,true)

func date_label() -> String:
	# A fixed non-leap calendar matches the weather model.
	var date := Time.get_date_dict_from_unix_time((values[6]-1)*86400)
	var month: String = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][date.month-1]
	return "%s %02d" % [month,date.day]

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("0d1925") if keyboard or page.visible else Color(0.02,0.06,0.1,0.13))
	draw_set_transform(origin(),0,Vector2.ONE*zoom())
	if not keyboard and not page.visible:
		draw_rect(Rect2(-origin()/zoom(),Vector2(PANEL.size.x+origin().x/zoom(),size.y/zoom())),Color("0d1925"))
	for i in 3:
		draw_line(Vector2(51+i*12,74),Vector2(65+i*12,44),GOLD,7,true)
	label(Vector2(115,74),"Settings",36,WHITE,true)
	label(Vector2(465,69),Title.TEXT + "     /     OPTIONS",16,INFO,true)
	for i in TABS.size():
		var box := tab_rect(i)
		var active := i == (2 if page.visible else int(keyboard))
		draw_rect(box,Color("223648") if active else Color("142637"))
		if active:
			draw_rect(Rect2(box.position,Vector2(3,box.size.y)),GOLD)
		label(box.position+Vector2(22,35),TABS[i],20,GOLD if active else INFO,true)
	var names := [QUALITY[values[0]], "%d%%" % (10*values[1]), "%d FPS" % target if target else "Off",
		"On" if metrics else "Off", "%d%%" % (10*values[4]), "On" if values[5] else "Off", date_label(),
		get_parent().effects.livery_name(values[7]), ["Off","Soft","Shallow"][values[8]],
		"Native" if values[9] == 1 else "2× dimensions", CONTROL_MODES[values[FLIGHT_CONTROLS]],
		"%d%%" % (10 * values[MOUSE_SENSITIVITY]), [_region() + " only","Cache only","Online"][values[WORLD]],
		DISTANCE_NAMES[values[DRAW_DISTANCE]], FLIGHT_MODELS[values[FLIGHT_MODEL]]]
	for i in count():
		var box := row(i)
		var selected := focus == i
		var waiting := selected and listening
		if selected or hover == i:
			draw_rect(box,Color("274256") if selected else Color("1b3042"))
		var p := box.position + Vector2(15,32 if keyboard else 25)
		var name_text: String = ACTIONS[ACTIONS.keys()[i]] if keyboard else TITLES[i]
		label(p,name_text,19,GOLD if selected else WHITE,selected)
		if keyboard:
			var cap := Rect2(box.end-Vector2(103,39),Vector2(92,31))
			draw_rect(cap,GOLD if waiting else Color("192d40"))
			label(cap.get_center()+Vector2(0,6),"…" if waiting else key_name(keys[i]),17,Hud.INK if waiting else TEAL,true,true)
		else:
			label(p+Vector2(350,0),"‹",25,INFO)
			label(p+Vector2(490,0),names[i],19,TEAL,true,true)
			label(p+Vector2(630,0),"›",25,INFO)
	var hint := "Tab   Switch panel      ↑ ↓   Select      ← →   Adjust      Enter   Apply"
	var graphics := not keyboard and not page.visible
	if graphics and focus in [1,2]:
		hint = "Target trims clouds, then 3D resolution. Off keeps the selected scale."
	if graphics and focus == 6:
		hint = "← →   Adjust day      Shift + ← →   Jump 30 days      Enter   Apply"
	if graphics and focus == 9:
		hint = "2× renders four times the pixels. Use J in photo mode."
	if graphics and focus == FLIGHT_CONTROLS:
		hint = ["Keys or stick: roll and loop freely. Release to hold your attitude.",
			"Release the keys or center the stick to return to level flight.",
			"Leave the circle off-center to keep turning. Center it to fly straight.",
			"Point the circle where you want to fly. The turn stops automatically."][values[FLIGHT_CONTROLS]]
	if graphics and focus == FLIGHT_MODEL:
		hint = ["Forgiving: the throttle sets the speed and every jet handles alike. Applies on save.",
			"Each jet has its own climb, turn, stall and ceiling. Hard turns cost speed and sight. Applies on save."][values[FLIGHT_MODEL]]
	if graphics and focus == MOUSE_SENSITIVITY:
		hint = "Adjust pointer speed for Mouse Stick and Mouse Aim."
	var scenery_row := hover if hover in [WORLD, DRAW_DISTANCE] else focus
	if graphics and scenery_row == WORLD:
		var photos := "IGN" if get_parent().get("paris") else "USGS"
		hint = ["Offline %s  •  %s imagery  •  © OpenStreetMap contributors" % [_region(), photos],
			"Extend flight with previously downloaded tiles. No network.",
			"Cache nearby Mapzen terrain, %s imagery and OpenFreeMap tiles." % photos][values[WORLD]]
		if get_parent().get("rio") or get_parent().get("cape"):
			if values[WORLD] == 0:
				hint = "Offline %s  •  Contains modified Copernicus Sentinel data 2026  •  © OpenStreetMap contributors" % _region()
			elif values[WORLD] == 2:
				hint = "Cache Mapzen terrain, EOxCloudless satellite imagery and OpenFreeMap tiles."
	if graphics and scenery_row == DRAW_DISTANCE:
		hint = "Applies on save. Longer views use more memory and online data."
	if keyboard:
		hint = "Click an action or press Enter to rebind.   Tab   Joystick      Home   Reset all"
	if page.visible:
		hint = "Press a button on the stick to find it. Click one, or press Enter, to choose what it does.   Tab   Flight & graphics"
	label(Vector2(50,750),hint if message.is_empty() else message,17,INFO if message.is_empty() else GOLD)
	button(RESET,"Reset stick" if page.visible else "Reset all")
	button(CANCEL,"Esc    Cancel")
	button(APPLY,"Apply & save",true)

func _region() -> String:
	if get_parent().get("cape"):
		return "Cape Town"
	if get_parent().get("rio"):
		return "Rio"
	if get_parent().get("paris"):
		return "Paris"
	return "NYC" if get_parent().get("nyc") else "Bay"
