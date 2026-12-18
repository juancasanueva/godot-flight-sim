extends "res://tests/lighting.gd"

const Field := preload("res://flight/gunnery/range.gd")
const START := Vector3(12600,1200,16800)
const GROUPS := [
	{"kind":Field.DRONE, "center":Vector2(12600,11800), "count":4},
	{"kind":Field.DRONE, "center":Vector2(3000,-3500), "count":4},
	{"kind":Field.SHIP, "center":Vector2(-6500,1100), "count":2},
	{"kind":Field.SHIP, "center":Vector2(14800,8000), "count":2},
	{"kind":Field.TANK, "center":Vector2(1400,4600), "count":6},
	{"kind":Field.TANK, "center":Vector2(1700,5100), "count":6},
]
var planner := preload("res://flight/missions/planner.gd").new()
var actions := []

func press(code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	planner.handle(event)

func click(position: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.position = position
	event.pressed = true
	planner.handle(event)

func test() -> void:
	screen.size = Vector2i(1200,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	screen.add_child(planner)
	planner.confirmed.connect(func(route): actions.append(route))
	planner.cancelled.connect(func(): actions.append("back"))
	var saved := PackedVector2Array([Vector2(9600,12600)])
	planner.plan(START,GROUPS,saved)
	await shot("planning")
	check(planner.visible and planner.totals == {Field.DRONE:8,Field.TANK:12,Field.SHIP:4},
		"Planning shows all three domains, summed by type")
	var origin := Vector2(0,112.5)
	for outside in [Vector2(60,300),Vector2(900,300),Vector2(200,100),Vector2(200,870)]:
		click(origin + outside * 0.75)
	check(planner.draft == saved,"No waypoints in masked margins or outside map")
	click(origin + Vector2(436,352) * 0.75)
	click(origin + Vector2(536,452) * 0.75)
	click(origin + Vector2(536,452) * 0.75,MOUSE_BUTTON_RIGHT)
	check(planner.draft == PackedVector2Array([saved[0],Vector2(5000,4600)]),
		"Scaled clicks use chart coordinates and right-click undoes one point")
	press(KEY_BACKSPACE)
	check(planner.draft == saved,"Backspace removes only the last point")
	press(KEY_C)
	press(KEY_ESCAPE)
	check(actions == ["back"] and not planner.visible and saved == PackedVector2Array([Vector2(9600,12600)]),
		"Discarding edits leaves the previously committed route untouched")
	screen.size = Vector2i(1920,900)
	planner.plan(START,GROUPS,saved)
	await process_frame
	origin = Vector2(160,0)
	click(origin + planner.UNDO.get_center())
	check(planner.draft.is_empty(),"Undo works after aspect change")
	press(KEY_UP)
	press(KEY_W)
	check(planner.draft.size() == 1 and planner.draft[0].y < START.z,"Keyboard waypoint north of launch")
	click(origin + planner.CLEAR.get_center())
	click(origin + Vector2(436,352))
	click(origin + Vector2(536,452))
	await shot("planned_route")
	click(origin + planner.LAUNCH.get_center())
	var expected := PackedVector2Array([Vector2(5000,4600),Vector2(9000,8600)])
	check(actions == ["back",expected] and not planner.visible,"Fly commits ordered X/Z points")
	planner.plan(START,GROUPS,expected)
	press(KEY_C)
	press(KEY_ENTER)
	check(actions == ["back",expected,PackedVector2Array()],"Route is optional; clearing does not edit past flights")
	planner.plan(START,GROUPS,saved)
	click(origin + planner.BACK.get_center())
	check(actions.back() == "back" and not planner.visible,"Back button closes planner")
	quit(1 if failed else 0)
