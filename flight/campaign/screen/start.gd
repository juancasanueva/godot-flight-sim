extends Control
## The first page: what is going on, the map of the first morning, how hard it shall be and
## what the player's own squadron flies.
const Look := preload("res://flight/campaign/screen/look.gd")
const Map := preload("res://flight/campaign/screen/map.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const JETS := "res://flight/campaign/screen/jets/"
const STORY := "In the night an invasion fleet has landed at Montara. By morning its army holds the peninsula with San Francisco International, and Marin and Richmond across the water. San Francisco, Oakland and Alameda stand.\n\nThe war goes on by the clock, with or without you. Take a seat in any flight, or plan a mission of your own. Take their airfields and the Bay is free. Lose Alameda and it is over."

signal begun(skill: int, type: String)
signal resumed
signal left

var skill := 1
var type := "Falcon"
var skills: Array[Button] = []
var cards := {}
var go := Look.button("Begin the campaign", "Primary")
var resume := Look.button("Continue the saved war")
var back := Look.button("Main menu")
var map := Map.new()
var _grid := GridContainer.new()
var _notes := {} # What each jet is good for, by the staff's own numbers.
var _early := {} # The first morning by difficulty.


func _init() -> void:
	map.still = true
	map.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(map)
	var group := ButtonGroup.new()
	for i in Roster.SKILLS.size():
		var card := Look.button("", "Choice", true)
		card.name = Roster.SKILLS[i]
		card.button_group = group
		card.pressed.connect(func(): choose_skill(i))
		card.draw.connect(_draw_skill.bind(card, i))
		skills.append(card)
		add_child(card)
	_grid.columns = 3
	add_child(_grid)
	group = ButtonGroup.new()
	for id: String in Aircraft.LABELS:
		_notes[id] = good_for(id)
		var card := Look.button("", "Choice", true)
		card.name = id
		card.button_group = group
		card.clip_contents = true
		card.size_flags_horizontal = SIZE_EXPAND_FILL
		card.size_flags_vertical = SIZE_EXPAND_FILL
		card.pressed.connect(func():
			type = id
			queue_redraw())
		var picture: Texture2D = load(JETS + id.to_lower() + ".webp")
		card.draw.connect(_draw_jet.bind(card, id, picture))
		cards[id] = card
		_grid.add_child(card)
	for button: Button in [go, resume, back]:
		add_child(button)
	go.add_theme_font_size_override("font_size", 23)
	go.pressed.connect(func(): begun.emit(skill, type))
	resume.pressed.connect(func(): resumed.emit())
	back.pressed.connect(func(): left.emit())
	resized.connect(_layout)


## One line from the numbers of the staff: against aircraft, the ground, radars, and unseen.
static func good_for(id: String) -> String:
	var values: Array = Roster.JETS[id]
	if values[1] == 0:
		return "Unarmed, brings pictures"
	# The two most telling of them.
	var words := []
	for row in [[values[3] >= .5, "hard to see"], [values[0] >= 1.2, "rules the air"], [values[1] >= 1.0, "best against the ground"], [values[2] >= .8, "hunts radars"],
			[values[0] >= .85 and values[0] < 1.2, "strong in the air"], [values[1] >= .7 and values[1] < 1, "good bomber"]]:
		if row[0] and words.size() < 2:
			words.append(row[1])
	if words.is_empty():
		words.append("old and weak in a fight" if values[0] < .5 else "a bit of everything")
	var out := ", ".join(PackedStringArray(words))
	return out[0].to_upper() + out.substr(1)


func open() -> void:
	resume.visible = Archive.exists()
	skills[skill].set_pressed_no_signal(true)
	cards[type].set_pressed_no_signal(true)
	choose_skill(skill)
	_layout()


func choose_skill(i: int) -> void:
	skill = i
	if not _early.has(i):
		var war := War.new()
		war.begin(i, "Falcon", 1)
		_early[i] = war
	map.show_war(_early[i])
	queue_redraw()


func _layout() -> void:
	var high := size.y
	var left := 420.0
	var right := minf(780.0, size.x * .46)
	map.position = Vector2(left, 0)
	map.size = Vector2(size.x - left - right, high)
	map.margins = Vector4(20, 40, 20, 40)
	map.whole(true)
	var y := high - 398
	for card in skills:
		card.position = Vector2(28, y)
		card.size = Vector2(left - 56, 70)
		y += 77
	go.position = Vector2(28, y + 14)
	go.size = Vector2(left - 56, 52)
	resume.position = Vector2(28, y + 76)
	back.size = Vector2(112, 42)
	if resume.visible:
		resume.size = Vector2(left - 56 - 120, 42)
		back.position = Vector2(left - 28 - 112, y + 76)
	else:
		back.position = Vector2(28, y + 76)
	_grid.position = Vector2(size.x - right + 24, 84)
	_grid.size = Vector2(right - 48, high - 112)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	var x := size.x - minf(780.0, size.x * .46)
	draw_line(Vector2(420.5, 0), Vector2(420.5, size.y), Look.LINE)
	draw_line(Vector2(x - .5, 0), Vector2(x - .5, size.y), Look.LINE)
	draw_rect(Rect2(28, 44, 44, 3), Look.AMBER)
	Look.write(self, Vector2(28, 98), "War for the Bay", 50, Look.WHITE, Look.BOLD)
	Look.write(self, Vector2(28, 128), War.stamp(0).insert(6, ","), 19, Look.AMBER, Look.MONO)
	Look.lines(self, Vector2(28, 166), STORY, 364, 20, Look.SOFT)
	Look.write(self, Vector2(28, size.y - 412), "How strong is the invasion", 20, Look.MUTED)
	Look.write(self, Vector2(x + 24, 46), "Your squadron flies", 20, Look.MUTED)
	Look.write(self, Vector2(x + 24, 72), "%s  %s" % [Aircraft.LABELS[type], Aircraft.NAMES[type]], 25, Look.AMBER, Look.BOLD)
	# Its numbers, side by side with the best of all.
	var at := size.x - 24 - 4 * 88 + 12
	for k in 4:
		Look.write(self, Vector2(at, 46), ["Air", "Ground", "Radars", "Stealth"][k], 17, Look.MUTED)
		var part: float = Roster.JETS[type][k] / [1.35, 1.0, 1.0, .75][k]
		for i in 5:
			draw_rect(Rect2(at + i * 15, 58, 12, 9), Look.AMBER if part > .2 * i + .02 else Look.LINE)
		at += 88


func _draw_skill(card: Button, i: int) -> void:
	var on := card.button_pressed
	for k in 3:
		card.draw_rect(Rect2(18 + k * 9, 38 - k * 7, 6, 12 + k * 7), (Look.AMBER if on else Look.SOFT) if k <= i else Look.LINE)
	Look.write(card, Vector2(56, 29), Roster.SKILLS[i], 22, Look.AMBER if on else Look.WHITE, Look.BOLD)
	Look.write(card, Vector2(56, 53), Roster.SKILL_NOTES[i], 17, Look.SOFT, Look.TEXT, card.size.x - 62)


func _draw_jet(card: Button, id: String, picture: Texture2D) -> void:
	var on := card.button_pressed
	var room := card.size
	var high := room.y - 34
	var wide := minf(room.x - 16, high * 2)
	card.draw_texture_rect(picture, Rect2(room.x - wide - 6, 5, wide, wide * .5), false, Color.WHITE if on or card.is_hovered() else Color(.8, .84, .88))
	Look.write(card, Vector2(12, 27), Aircraft.LABELS[id], 23, Look.AMBER if on else Look.WHITE, Look.BOLD)
	Look.write(card, Vector2(12, room.y - 12), _notes[id], 17, Look.SOFT if on else Look.MUTED, Look.TEXT, room.x - 20)
