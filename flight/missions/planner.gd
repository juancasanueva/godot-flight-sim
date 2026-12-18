extends "res://flight/activity/chart.gd"
## Preflight only. The mission receives X/Z coordinates, never chart pixels.
signal confirmed(route: PackedVector2Array)
signal cancelled

const Field := preload("res://flight/gunnery/range.gd")
const RED := Color("ff716b")
const CRIMSON := Color("391722")
const BACK := Rect2(1370,29,190,53)
const UNDO := Rect2(1022,715,261,53)
const CLEAR := Rect2(1299,715,261,53)
const WEST := -9400.0
const EAST := 20500.0
const KINDS := [Field.DRONE,Field.TANK,Field.SHIP]
const NAMES := ["Fighters","Tanks","Warships"]
const MOVES := {KEY_UP:Vector2.UP,KEY_DOWN:Vector2.DOWN,KEY_LEFT:Vector2.LEFT,KEY_RIGHT:Vector2.RIGHT}
enum Action { ADD = -1, BACK, UNDO, CLEAR }
var draft := PackedVector2Array()
var totals := {}
var _groups: Array
var _origin: Vector2
var _cursor := Vector2.INF

func plan(start: Vector3, groups: Array, route: PackedVector2Array) -> void:
	_origin = location(start)
	_groups = groups
	totals = {Field.DRONE:0,Field.TANK:0,Field.SHIP:0}
	for group in groups:
		totals[group.kind] += group.count
	draft = route.duplicate()
	_cursor = Vector2.INF
	hover = -1
	show()
	queue_redraw()

func hit(p: Vector2) -> int:
	if LAUNCH.has_point(p):
		return FLY_BUTTON
	if BACK.has_point(p):
		return Action.BACK
	if UNDO.has_point(p):
		return Action.UNDO
	if CLEAR.has_point(p):
		return Action.CLEAR
	return Action.ADD

func _act(button: int) -> void:
	match button:
		FLY_BUTTON:
			hide()
			confirmed.emit(draft.duplicate())
		Action.BACK:
			hide()
			cancelled.emit()
		Action.UNDO:
			if not draft.is_empty():
				draft.remove_at(draft.size()-1)
		Action.CLEAR:
			draft.clear()
		Action.ADD:
			if _cursor.is_finite():
				draft.append(NW + (_cursor-MAP.position)*METERS)

func handle(event: InputEvent) -> void:
	if not visible:
		return
	var west := project(Vector2(WEST,NW.y))
	var east := Vector2(project(Vector2(EAST,0)).x,MAP.end.y)
	if event is InputEventMouse:
		var p: Vector2 = (event.position-offset())/scale_factor()
		hover = hit(p)
		_cursor = p if p == p.clamp(west,east) else Vector2.INF
		if event is InputEventMouseButton and event.pressed:
			if event.button_index == MOUSE_BUTTON_LEFT:
				_act(hover)
			elif event.button_index == MOUSE_BUTTON_RIGHT:
				_act(Action.UNDO)
	elif event is InputEventKey and event.pressed:
		hover = -1
		if MOVES.has(event.keycode):
			if not _cursor.is_finite():
				_cursor = _origin if draft.is_empty() else project(draft[-1])
			_cursor = (_cursor + MOVES[event.keycode]*10).clamp(west,east)
		elif not event.echo:
			match event.keycode:
				KEY_ESCAPE: _act(Action.BACK)
				KEY_ENTER, KEY_KP_ENTER, KEY_SPACE: _act(FLY_BUTTON)
				KEY_BACKSPACE: _act(Action.UNDO)
				KEY_C: _act(Action.CLEAR)
				KEY_W: _act(Action.ADD)
	queue_redraw()

# APP-6 hostile frames: the air frame is open below, land and sea are diamonds.
func _symbol(p: Vector2, kind: int) -> void:
	var frame := PackedVector2Array([p+Vector2.UP*22,p+Vector2.RIGHT*22,
		p+Vector2.DOWN*22,p+Vector2.LEFT*22])
	if kind == Field.DRONE:
		frame = PackedVector2Array([p+Vector2(-18,15),p+Vector2(-18,-6),p+Vector2.UP*21,
			p+Vector2(18,-6),p+Vector2(18,15)])
	draw_colored_polygon(frame,CRIMSON)
	if kind != Field.DRONE:
		frame.append(frame[0])
	draw_polyline(frame,INK,6,true)
	draw_polyline(frame,RED,3,true)
	match kind:
		Field.DRONE:
			draw_colored_polygon([p+Vector2(0,-12),p+Vector2(2,-4),p+Vector2(12,2),
				p+Vector2(12,5),p+Vector2(2,2),p+Vector2(2,7),p+Vector2(6,11),
				p+Vector2(-6,11),p+Vector2(-2,7),p+Vector2(-2,2),p+Vector2(-12,5),
				p+Vector2(-12,2),p+Vector2(-2,-4)],WHITE)
		Field.TANK:
			var oval := PackedVector2Array()
			for i in 33:
				oval.append(p+Vector2.from_angle(i*TAU/32)*Vector2(11,5.5))
			draw_polyline(oval,WHITE,2.5,true)
		Field.SHIP:
			draw_colored_polygon([p+Vector2(-13,0),p+Vector2(13,0),
				p+Vector2(7,6),p+Vector2(-8,6)],WHITE)
			draw_rect(Rect2(p-Vector2(6,4),Vector2(10,5)),WHITE)
			draw_line(p+Vector2(1,-9),p+Vector2(1,-3),WHITE,2)

# Keep the true position marked when the label must move off a nearby symbol.
func _place(point: Vector2, bounds: Rect2, occupied: Array[Rect2], color: Color) -> Vector2:
	var chosen := point
	for delta in [Vector2.ZERO,Vector2.DOWN,Vector2.UP,Vector2.LEFT,Vector2.RIGHT,
			Vector2(-1,1),Vector2(1,1),Vector2(-1,-1),Vector2(1,-1),Vector2(0,2),Vector2(0,-2)]:
		var candidate: Vector2 = point + delta*Vector2(76,54)
		var box := Rect2(candidate+bounds.position,bounds.size)
		if not MAP.encloses(box) or occupied.any(func(r: Rect2): return r.intersects(box)):
			continue
		chosen = candidate
		break
	occupied.append(Rect2(chosen+bounds.position,bounds.size))
	if chosen != point:
		draw_line(point,chosen,INK,4,true)
		draw_line(point,chosen,color,2,true)
		draw_circle(point,5,INK)
		draw_circle(point,3,color)
	return chosen

func _overlay() -> void:
	var previous := _origin
	var distance := 0.0
	for point in draft:
		var next := project(point)
		draw_line(previous,next,INK,6,true)
		draw_line(previous,next,GOLD,3,true)
		distance += previous.distance_to(next)*METERS
		previous = next
	if _cursor.is_finite() and _cursor != previous:
		draw_dashed_line(previous,_cursor,GOLD,2,7,true)
		draw_arc(_cursor,10,0,TAU,32,GOLD,2,true)
	var occupied: Array[Rect2] = [Rect2(278,338,164,28),Rect2(74,136,100,30),
		Rect2(675,357,95,28),Rect2(638,570,120,32),Rect2(110,608,120,28),
		Rect2(_origin-Vector2(23,24),Vector2(138,48))]
	draw_circle(_origin,20,INK)
	draw_arc(_origin,18,0,TAU,32,TEAL,2,true)
	draw_colored_polygon([_origin+Vector2.UP*13,_origin+Vector2(10,9),
		_origin+Vector2.DOWN*5,_origin+Vector2(-10,9)],TEAL)
	draw_rect(Rect2(_origin+Vector2(19,-14),Vector2(90,28)),INK)
	label(_origin+Vector2(28,6),"LAUNCH",16,TEAL,true)
	for group in _groups:
		var p := _place(project(group.center),Rect2(-25,-26,74,52),occupied,RED)
		draw_rect(Rect2(p+Vector2(17,-14),Vector2(30,28)),CRIMSON)
		_symbol(p,group.kind)
		label(p+Vector2(33,6),str(group.count),17,WHITE,true,true)
	for i in draft.size():
		var p := _place(project(draft[i]),Rect2(-19,-19,38,38),occupied,GOLD)
		draw_circle(p,18,INK,true,-1,true)
		draw_circle(p,15,GOLD,true,-1,true)
		label(p+Vector2.DOWN*6,str(i+1),17,INK,true,true)
	label(Vector2(1022,577),"%02d waypoints    /    %.1f km" % [draft.size(),distance/1000],25,WHITE,true)

func _button(box: Rect2, text: String, enabled := true) -> void:
	var hot := enabled and hit(box.get_center()) == hover
	draw_rect(box,Color("355468") if hot else Color("203447"))
	label(box.get_center()+Vector2.DOWN*6,text,18,TEAL if enabled else MUTED,true,true)

func _draw() -> void:
	if not visible:
		return
	var area := surface.get_rect()
	draw_rect(Rect2(0,0,size.x,area.position.y),INK)
	draw_rect(Rect2(0,area.end.y,size.x,size.y-area.end.y),INK)
	draw_rect(Rect2(0,area.position.y,area.position.x,area.size.y),INK)
	draw_rect(Rect2(area.end.x,area.position.y,size.x-area.end.x,area.size.y),INK)
	draw_set_transform(offset(),0,Vector2.ONE*scale_factor())
	for i in 3:
		draw_line(Vector2(40+12*i,68),Vector2(54+12*i,40),GOLD,7,true)
	label(Vector2(103,67),"TOTAL WAR",34,WHITE,true)
	label(Vector2(345,64),"SAN FRANCISCO BAY     /     MISSION PLANNING",17,MUTED,true)
	_button(BACK,"Esc    /    Back")
	backdrop()
	_overlay()
	label(Vector2(1022,125),"SOLO DEFENSE     /     12 MIN",17,GOLD,true)
	label(Vector2(1022,170),"Stop the Russian invasion",30,WHITE,true)
	label(Vector2(1022,205),"Defend San Francisco. Destroy all hostile units.",20)
	label(Vector2(1022,265),"HOSTILE FORCES     /     APP-6",16,RED,true)
	label(Vector2(1485,265),"TOTAL",16,MUTED,true)
	for i in KINDS.size():
		var y := 311+i*62
		draw_rect(Rect2(1022,y-29,538,58),Color("172838"))
		_symbol(Vector2(1059,y),KINDS[i])
		label(Vector2(1100,y+7),NAMES[i],21,WHITE,true)
		label(Vector2(1510,y+8),str(totals[KINDS[i]]),23,WHITE,true,true)
	label(Vector2(1022,491),"Numbers on the map show units per formation.",18,MUTED)
	label(Vector2(1022,537),"FLIGHT ROUTE     /     OPTIONAL",16,TEAL,true)
	label(Vector2(1022,621),"Click the map to add a waypoint.",20)
	label(Vector2(1022,652),"Arrow keys move the cursor. W adds a point.",18,MUTED)
	label(Vector2(1022,682),"Right-click to undo the last point.",18,MUTED)
	_button(UNDO,"Backspace    /    Undo",not draft.is_empty())
	_button(CLEAR,"C    /    Clear",not draft.is_empty())
	draw_rect(LAUNCH,Color("ffe1a1") if hover == FLY_BUTTON else GOLD)
	label(Vector2(1045,844),"Enter    /    Fly mission",22,INK,true)
	label(Vector2(1502,844),"→",25,INK,true)
