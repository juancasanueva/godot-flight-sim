extends RefCounted
## The keyboard of the campaign: Esc goes back or leaves, Space stops and goes on, 1 to 5
## are the speeds, Tab the next list, the arrows walk through the flights, Enter briefs.
## In the air Tab takes the next point of the route.
const Facts := preload("res://flight/campaign/screen/facts.gd")
const SPEEDS := [0, 1, 5, 30, 120]
const ENTER := [KEY_ENTER, KEY_KP_ENTER]


static func press(screen, event: InputEventKey) -> void:
	var code := event.keycode
	if screen.page == "campaign" and code in [KEY_UP, KEY_DOWN]:
		_step(screen, 1 if code == KEY_DOWN else -1)
		return
	if event.is_echo():
		return
	match screen.page:
		"campaign":
			_campaign(screen, code, event.shift_pressed)
		"flight":
			if code == KEY_TAB:
				screen.aloft.step(-1 if event.shift_pressed else 1)
			elif code == KEY_HOME:
				screen.aloft.map.whole()
			elif code == KEY_ESCAPE and screen.aloft.layers.visible:
				screen.aloft.layers.hide()
			elif code in [KEY_ESCAPE, screen.aloft.key]:
				screen.returned.emit()
		"briefing":
			if code == KEY_ESCAPE:
				screen.briefing.left.emit()
			elif code in ENTER and not screen.briefing.flying.disabled:
				screen.briefing.flying.pressed.emit()
		"debrief":
			if code in ENTER + [KEY_ESCAPE, KEY_SPACE]:
				screen.debriefing.left.emit()
		"start", "end":
			if code == KEY_ESCAPE:
				screen.go("leave")


static func _campaign(screen, code: Key, shift: bool) -> void:
	var planning: bool = screen.panel.tab == "plan" and screen.panel.visible
	match code:
		KEY_ESCAPE:
			if screen.ready_box.visible or screen.place_box.visible or screen.layers.visible:
				for box: Control in [screen.ready_box, screen.place_box, screen.layers]:
					box.hide()
			elif planning:
				screen.panel.turn("orders")
			else:
				screen.go("leave")
		KEY_SPACE: screen.pace(0 if screen.speed else screen.last_speed)
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5: screen.pace(SPEEDS[code - KEY_1])
		KEY_TAB: screen.panel.next(-1 if shift else 1)
		KEY_HOME: screen.map.whole()
		KEY_ENTER, KEY_KP_ENTER:
			if screen.ready_box.visible:
				screen.ready_box.go.pressed.emit()
			elif planning:
				if not screen.panel.plan.confirm.disabled:
					screen.panel.plan.confirm.pressed.emit()
			elif Facts.open_seats(screen.war, screen.war.flight(screen.selected)) > 0:
				screen.brief(screen.selected)
			elif screen.selected:
				screen.notice("No free seat in this flight: only the AI flies it.")


static func _step(screen, by: int) -> void:
	var list: Array = screen.panel.orders.listed()
	if screen.panel.tab == "orders" and list:
		var here := list.find(screen.selected)
		screen.select(list[clampi(here + by, 0, list.size() - 1)] if here >= 0 else list[0])
