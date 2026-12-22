extends Control
## Sortie selection, in-flight guidance and after-action report.
signal launch(id: int)
signal leave

const Title := preload("res://flight/title.gd")
const WAR := 4
const DUEL := 5
const TITLES := ["Breakaway", "Iron Valley", "Guardian", "Ravine Marin", "TOTAL WAR", "Dogfight"]
const GOALS := [3, 4, 40, 8, preload("res://flight/missions/invasion.gd").TOTAL, 4]
const LIMITS := [150, 120, 60, 90, 720, 600]
const GOLD := [45, 40, 55, 25, 360, 0]
const SILVER := [80, 70, 48, 40, 540, 0]
const TYPES := ["AIR TO AIR", "GROUND ATTACK", "ESCORT", "LOW LEVEL", "SOLO DEFENSE", "AIR COMBAT"]
const UNITS := ["Drones", "Tanks", "Seconds close", "Gates", "Destroyed", "Bandits"]
const ORDERS := [
	"Destroy all three drones before time runs out.\nKeep each aircraft in the seeker ring as it breaks.",
	"Destroy four tanks before time runs out.\nFire your Mavericks when the sight reads SHOOT.",
	"Escort the commuter for the full 60 seconds.\nStay within 550 m for at least 40 seconds in total.",
	"Fly through all eight gates in order.\nCross each gate below 120 m above the terrain.",
	"Defend San Francisco alone against Russian forces.\nDestroy 16 Su-35s, 24 tanks and 8 ships in 12 minutes.",
	"Shoot down four enemy fighters that hunt you.\nBetter pilots turn harder and earn a better medal."
]
const FIRE := "Space   Fire       T   Next target       Z   Change weapon"
const TIPS := [FIRE, FIRE, "Match the commuter’s speed to hold formation.",
	"Follow the marker to the next gate.", "Z   Switch from air missiles to Mavericks for tanks and ships.",
	"X   Flares       Shift + X   Chaff       Hold Backspace   Eject"]
const SKILLS := [{title = "Rookies", label = "MiG-29"}, {title = "Veterans", label = "Su-35"}, {title = "Aces", label = "Su-57"}]
const Hud := preload("res://flight/hud.gd")
const AMBER := Hud.GOLD
const WHITE := Hud.CLOUD
const DIM := Color("aec3d3")
const BLUE := Color("203447")
const TEAL := Color("94e2e0")
const METAL := [DIM, Color("ea9b70"), Color("dce6f5"), AMBER]
const AWARD := ["No medal", "Bronze", "Silver", "Gold"]
const PANEL := Vector2(1120,646)
const START := Rect2(810,552,270,58)
const SECONDARY := Rect2(556,552,238,58)
const EXIT := Rect2(302,552,238,58)

## Missions offered here, and the enemy pilots chosen for the dogfight.
var choices: Array = range(TITLES.size())
var skill := 0
var framed := true # The combat HUD shows the tally and clock itself.
var modal := false
var planner := preload("res://flight/missions/planner.gd").new()
var waypoint := ""
var remaining := ""
var hints: Callable
var _face := FontVariation.new()
var _id := 0
var _bests := []
var _result := false
var _medal := 0
var _reason := ""
var _saved := true
var _progress := 0
var _elapsed := 0.0
var _marker: Vector3
var _distance: float
var _camera: Camera3D
var _choice := 0
var _hover := -1

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.base_font = ThemeDB.fallback_font
	_face.variation_embolden = 0.9
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(queue_redraw)
	add_child(planner)
	planner.visibility_changed.connect(queue_redraw)
	hide()

func show_board(id: int, bests: Array) -> void:
	modal = true
	_result = false
	_id = id
	_bests = bests
	_choice = 0
	_hover = -1
	show()
	queue_redraw()

func debrief(id: int, progress: int, elapsed: float, medal: int, reason: String, bests: Array, saved: bool) -> void:
	show_board(id,bests)
	_result = true
	_progress = progress
	_elapsed = elapsed
	_medal = medal
	_reason = reason
	_saved = saved

func live(id: int, progress: int, elapsed: float, marker: Vector3, camera: Camera3D, plane := Vector3.INF) -> void:
	modal = false
	_id = id
	_progress = progress
	_elapsed = elapsed
	_marker = marker
	_camera = camera
	_distance = plane.distance_to(marker)
	show()
	queue_redraw()

func close() -> void:
	modal = false
	planner.hide()
	waypoint = ""
	remaining = ""
	hide()

func _row(i: int) -> Rect2:
	return Rect2(40,138 + 67*i,370,61)

func _layout() -> Transform2D:
	var zoom := minf(1.0,minf(size.x/PANEL.x,size.y/PANEL.y))
	return Transform2D(0,Vector2.ONE*zoom,0,(size-PANEL*zoom)*0.5)

func _activate(index: int) -> void:
	match index:
		0: launch.emit(_id)
		1: show_board(_id,_bests)
		2: leave.emit()

func handle(event: InputEvent) -> void:
	if not modal:
		return
	if planner.visible:
		planner.handle(event)
		return
	if event is InputEventKey and event.pressed and not event.echo:
		_hover = -1
		match event.keycode:
			KEY_ESCAPE, KEY_F3: leave.emit()
			KEY_ENTER, KEY_KP_ENTER: _activate(_choice)
			KEY_UP, KEY_LEFT, KEY_DOWN, KEY_RIGHT:
				var step := 1 if event.keycode in [KEY_DOWN, KEY_RIGHT] else -1
				if _result:
					_choice = wrapi(_choice - step,0,3)
				elif _id == DUEL and event.keycode in [KEY_LEFT, KEY_RIGHT]:
					skill = wrapi(skill + step,0,SKILLS.size())
				else:
					_id = choices[wrapi(choices.find(_id) + step,0,choices.size())]
	elif event is InputEventMouse:
		var p: Vector2 = _layout().affine_inverse() * event.position
		var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
		_hover = -1
		if START.has_point(p):
			_hover = 0
		elif SECONDARY.has_point(p):
			_hover = 1 if _result else 2
		elif _result and EXIT.has_point(p):
			_hover = 2
		if click and _hover >= 0:
			_activate(_hover)
		elif not _result:
			for i in choices.size():
				if _row(i).has_point(p):
					_hover = i + 3
					if click:
						_id = choices[i]
			for i in SKILLS.size():
				if _id == DUEL and _pilot(i).has_point(p) and click:
					skill = i
	queue_redraw()

func _label(x: float, y: float, text: String, px := 18, color := WHITE, bold := false, centered := false) -> void:
	var font: Font = _face if bold else ThemeDB.fallback_font
	if centered:
		x -= font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x * 0.5
	draw_string(font,Vector2(x,y),text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func _ribbon(p: Vector2, medal: int) -> void:
	var color: Color = METAL[medal]
	draw_colored_polygon([p+Vector2(-10,-16),p+Vector2(10,-16),p+Vector2(6,-2),p+Vector2(-6,-2)],color.darkened(.35))
	draw_line(p+Vector2.UP*16,p,color,5)
	p.y += 8
	draw_circle(p,12,color,true,-1,true)
	draw_circle(p,9,Hud.INK,false,1,true)
	_label(p.x,p.y+5,str(4-medal),13,Hud.INK,true,true)

func _draw() -> void:
	if planner.visible:
		return
	if not modal:
		_objective()
		return
	draw_rect(Rect2(Vector2.ZERO,size),Color("0613209e"))
	draw_set_transform_matrix(_layout())
	draw_rect(Rect2(Vector2.ZERO,PANEL),Hud.INK)
	draw_rect(Rect2(0,0,PANEL.x,3),AMBER)
	for i in 3:
		var a := Vector2(42+12*i,52)
		draw_line(a,a+Vector2(10,-19),AMBER,6,true)
	_label(92,50,Title.TEXT + "     /     MISSIONS",16,AMBER,true)
	_label(39,104,"After action" if _result else "Mission board",38,WHITE,true)
	_label(888,98,"COMPLETED    %02d / %02d" % [choices.filter(func(i): return _bests[i] > 0).size(),choices.size()],17,TEAL,true)
	if _result:
		_report()
	else:
		for i in choices.size():
			var id: int = choices[i]
			var box := _row(i)
			var active := id == _id
			draw_rect(box,Color("2a4256") if active or i+3 == _hover else BLUE)
			if active:
				draw_rect(Rect2(box.position,Vector2(5,box.size.y)),AMBER)
			var y := box.get_center().y
			_label(62,y+7,"%02d" % (i+1),20,AMBER if active else DIM,true)
			_label(116,y-8,TYPES[id],13,AMBER if active else DIM,true)
			_label(115,y+18,TITLES[id],22,WHITE,true)
			if _bests[id]:
				_ribbon(Vector2(369,y),_bests[id])
	_brief()
	_label(40,587,"← →   Select     Enter   Confirm" if _result else ("↑  ↓     Mission       ←  →     Pilots" if _id == DUEL else "↑  ↓     Choose a mission"),16,DIM)
	var action := "Retry" if _result else "Launch     /     Enter"
	_button(0,START,"Plan route     /     Enter" if _id == WAR else action)
	if _result:
		_button(1,SECONDARY,"Missions")
		_button(2,EXIT,"Free flight")
	else:
		_button(2,SECONDARY,"Close     /     Esc")

func _button(index: int, rect: Rect2, text: String) -> void:
	var active := index == _choice
	draw_rect(rect,AMBER if active else BLUE)
	if index == _hover:
		draw_rect(rect,WHITE,false,3)
	var p := rect.get_center()
	_label(p.x,p.y+7,text,19,Hud.INK if active else WHITE,true,true)

func _brief() -> void:
	draw_rect(Rect2(434,138,646,396),Color("192c3d"))
	_label(468,184,"BRIEFING     /     %02d" % (_id+1),16,TEAL,true)
	_label(467,240,TITLES[_id],40,WHITE,true)
	_label(912,184,_time_limit(LIMITS[_id])+"   LIMIT",16,TEAL,true)
	var lines: PackedStringArray = ORDERS[_id].split("\n")
	for i in lines.size():
		_label(468,286+30*i,lines[i],21)
	var tip: String = TIPS[_id]
	if hints.is_valid():
		tip = hints.call(tip)
	_label(468,360,tip,17,AMBER,true)
	draw_line(Vector2(468,392),Vector2(1046,392),BLUE,2)
	if _id == DUEL:
		_pilots()
		return
	_label(468,427,"TIME IN FORMATION" if _id == 2 else "FINISH WITHIN",14,DIM,true)
	var bronze: int = GOALS[_id] if _id == 2 else LIMITS[_id]
	for i in 3:
		var x := 484 + i*200
		_ribbon(Vector2(x,479),3-i)
		_label(x+30,472,AWARD[3-i],16,METAL[3-i],true)
		_label(x+30,500,_time_limit([GOLD[_id],SILVER[_id],bronze][i]),22,WHITE,true)

func _pilot(i: int) -> Rect2:
	return Rect2(468 + i*196,440,184,74)

# Pick the opposition; each level shows the medal it is worth.
func _pilots() -> void:
	_label(468,427,"ENEMY PILOTS",14,DIM,true)
	for i in SKILLS.size():
		var box := _pilot(i)
		draw_rect(box,Color("2a4256") if i == skill else BLUE)
		if i == skill:
			draw_rect(box,AMBER,false,2)
		_ribbon(box.position + Vector2(26,33),i+1)
		_label(box.position.x+50,box.position.y+32,SKILLS[i].title,19,WHITE,true)
		_label(box.position.x+50,box.position.y+56,SKILLS[i].label,15,DIM)

func _time_limit(seconds: int) -> String:
	return "%d min" % (seconds / 60) if _id in [WAR, DUEL] else "%d s" % seconds

func _report() -> void:
	draw_rect(Rect2(40,138,370,396),BLUE)
	_label(66,184,"MISSION COMPLETE" if _medal else "MISSION FAILED",16,TEAL if _medal else Color("ff9c89"),true)
	_label(65,240,AWARD[_medal],36,METAL[_medal],true)
	if _medal:
		_ribbon(Vector2(359,226),_medal)
	var values := [_count(),"%.1f s" % _elapsed,AWARD[_bests[_id]]]
	for i in 3:
		_label(66,292+i*42,[UNITS[_id],"Flight time","Personal best"][i],18,DIM)
		_label(270,292+i*42,values[i],18,WHITE,true)
	draw_multiline_string(ThemeDB.fallback_font,Vector2(66,432),_reason,HORIZONTAL_ALIGNMENT_LEFT,320,18,3,WHITE)
	if not _saved:
		_label(66,508,"Progress not saved",17,AMBER,true)

func _count() -> String:
	if _id == 2 and _progress >= GOALS[_id]:
		return "%d s" % _progress
	return "%d / %d" % [_progress,GOALS[_id]]

func _objective() -> void:
	if framed:
		_panel()
	if not is_instance_valid(_camera) or not _marker.is_finite():
		return
	_waypoint()

func _panel() -> void:
	var x := size.x-392
	draw_rect(Rect2(x,32,360,70),Color("101b26de"))
	draw_rect(Rect2(x,32,4,70),AMBER)
	_label(x+20,60,TITLES[_id],19,AMBER,true)
	_label(x+20,86,UNITS[_id]+"    "+_count(),17,WHITE,true)
	var left := maxi(0,ceili(LIMITS[_id]-_elapsed))
	_label(x+266,76,"%02d:%02d" % [floori(left/60.0),left%60],22,AMBER if left <= 10 else WHITE,true)
	if not waypoint.is_empty():
		_label(x+163,60,waypoint,16,TEAL,true)
	if _id == WAR:
		draw_rect(Rect2(x,102,360,35),BLUE)
		_label(x+20,125,remaining,16,WHITE,true)

func _waypoint() -> void:
	var offset := _camera.to_local(_marker)
	var center := size*0.5
	var bounds := (center - Vector2(80,180)).max(center * 0.5)
	var delta := Vector2(offset.x,-offset.y)
	var behind := _camera.is_position_behind(_marker)
	if not behind:
		delta = _camera.unproject_position(_marker) - center
		# The weapon sight already frames visible targets.
		if (_id < 2 or _id == DUEL) and Rect2(Vector2.ZERO,size).has_point(center+delta):
			return
	elif delta.is_zero_approx():
		delta = Vector2.RIGHT
	var ratios := (delta / bounds).abs()
	var scale_to_edge := maxf(ratios.x,ratios.y)
	if behind or scale_to_edge > 1:
		delta /= scale_to_edge
		var d := delta.normalized()
		var tip := center + delta
		var base := tip - d*20
		var arrow := PackedVector2Array([base+d.orthogonal()*11,tip,base-d.orthogonal()*11])
		draw_polyline(arrow,Hud.INK,3,true)
		draw_colored_polygon(arrow,AMBER)
	else:
		draw_circle(center+delta,16,Hud.INK,false,4,true)
		draw_circle(center+delta,16,AMBER,false,2,true)
	var label := center + delta + Vector2(0,34)
	draw_rect(Rect2(label-Vector2(48,13),Vector2(96,26)),Color("101b26de"))
	var meters := _distance if is_finite(_distance) else offset.length()
	var distance_text := "%.1f km" % (meters/1000) if _id in [WAR, DUEL] and meters >= 1000 else "%.0f m" % meters
	_label(label.x,label.y+6,distance_text,16,WHITE,true,true)
