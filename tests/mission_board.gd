extends "res://tests/lighting.gd"

var board := preload("res://flight/missions/board.gd").new()
var actions := []

func press(code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	board.handle(event)

func select_at(offset: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = board.size * 0.5 + offset
	event.pressed = true
	board.handle(event)

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	screen.add_child(board)
	board.launch.connect(func(id): actions.append(id))
	board.leave.connect(func(): actions.append("exit"))
	var bests := [3,0,2,1,0,0]
	board.show_board(board.WAR,bests)
	check(board.modal and board.visible, "Briefing holds flight")
	press(KEY_DOWN)
	await shot("briefing")
	press(KEY_ENTER)
	check(actions == [0], "Selection wraps to Breakaway")
	press(KEY_UP)
	check(board._id == board.WAR, "TOTAL WAR is the last mission")
	await shot("war")
	press(KEY_UP)
	check(board._id == board.DUEL, "The Dogfight comes before it")
	select_at(Vector2(-300,180))
	check(board._id == board.WAR, "The last row opens the campaign")
	select_at(Vector2(-300,-20))
	await shot("escort")
	select_at(Vector2(400,260))
	check(actions == [0,2], "Launch selected escort with mouse")
	var camera := Camera3D.new()
	screen.add_child(camera)
	board.live(2,35,42.4,Vector3(120,12,-347),camera,Vector3(0,0,-12))
	check(board.visible and not board.modal, "Live objective releases flight")
	await shot("objective")
	board.live(3,5,21.2,Vector3(-420,80,540),camera)
	await shot("behind")
	board.debrief(3,5,24.4,0,"Missed gate 6",bests,true)
	check(board.modal and board.visible, "Failure holds flight")
	await shot("missed")
	press(KEY_ENTER)
	check(actions == [0,2,3], "Retry same mission by default")
	board.debrief(2,55,60,3,"",[3,0,3,1,0,0],false)
	await shot("gold")
	press(KEY_LEFT)
	press(KEY_ENTER)
	screen.size = Vector2i(960,540)
	press(KEY_UP)
	await shot("attack")
	press(KEY_ENTER)
	check(actions == [0,2,3,1], "Missions restores previous selection")
	press(KEY_ESCAPE)
	board.debrief(0,3,45,3,"",bests,true)
	press(KEY_RIGHT)
	press(KEY_ENTER)
	check(actions == [0,2,3,1,"exit","exit"], "Esc and Free flight leave modal")
	# The Dogfight counts what was shot down.
	board.tops = [12,0,3,41,0,0]
	board.show_board(board.DUEL,bests)
	await shot("dogfight")
	press(KEY_Z)
	check(board.unlimited, "Z asks for unlimited ammo")
	await shot("unlimited")
	select_at(board._layout() * board.AMMO.get_center() - board.size * .5)
	check(not board.unlimited, "So does a click")
	press(KEY_DOWN)
	press(KEY_Z)
	select_at(board._layout() * board.AMMO.get_center() - board.size * .5)
	check(not board.unlimited, "But only for the Dogfight")
	board.waves = 3
	board.previous = 12
	board.debrief(board.DUEL,14,412.4,1,"Aircraft lost",[3,0,3,1,0,1],true)
	check(board._count() == "14", "No goal to reach: %s" % board._count())
	await shot("record")
	board.previous = 20
	board.endless = true
	board.skill = 1
	board.debrief(board.DUEL,2,75,0,"Ejected safely",bests,true)
	press(KEY_Z)
	check(board.unlimited and board.endless, "Also before a retry, and the page keeps to the fight it is about")
	await shot("fight-over")
	board.live(board.DUEL,5,75.2,Vector3.INF,camera)
	await shot("fight")
	board.close()
	check(not board.modal and not board.visible, "Closed board is inactive")
	quit(1 if failed else 0)
