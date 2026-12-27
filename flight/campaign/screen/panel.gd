extends Control
## The right half: four tabs, and the page for a mission of one's own in their place.
const Look := preload("res://flight/campaign/screen/look.gd")
const War := preload("res://flight/campaign/war.gd")
const TABS := {"orders": "Tasking order", "forces": "Forces", "diary": "War diary", "strength": "Strength"}

signal turned(tab: String)

var tab := "orders"
var tabs := {}
var orders := preload("res://flight/campaign/screen/orders.gd").new()
var forces := preload("res://flight/campaign/screen/forces.gd").new()
var diary := preload("res://flight/campaign/screen/diary.gd").new()
var strength := preload("res://flight/campaign/screen/strength.gd").new()
var plan := preload("res://flight/campaign/screen/plan.gd").new()
var _row := HBoxContainer.new()


func _init() -> void:
	_row.add_theme_constant_override("separation", 0)
	add_child(_row)
	var group := ButtonGroup.new()
	for id in TABS:
		var button := Look.button(TABS[id], "Tab", true)
		button.size_flags_horizontal = SIZE_EXPAND_FILL
		button.button_group = group
		button.pressed.connect(func(): turn(id))
		tabs[id] = button
		_row.add_child(button)
	for page: Control in [orders, forces, diary, strength, plan]:
		page.hide()
		add_child(page)
	resized.connect(_layout)


func _layout() -> void:
	_row.position = Vector2.ZERO
	_row.size = Vector2(size.x, 44)
	for page: Control in [orders, forces, diary, strength]:
		page.position = Vector2(12, 54)
		page.size = Vector2(size.x - 24, size.y - 60)
	plan.position = Vector2(16, 8)
	plan.size = Vector2(size.x - 32, size.y - 18)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	draw_line(Vector2(.5, 0), Vector2(.5, size.y), Look.LINE)


func show_war(war: War) -> void:
	for page in [orders, forces, diary, strength, plan]:
		page.show_war(war)
	turn("orders")


func page() -> Control:
	return {"orders": orders, "forces": forces, "diary": diary, "strength": strength, "plan": plan}[tab]


func turn(to: String) -> void:
	tab = to
	_row.visible = to != "plan"
	for id in ["orders", "forces", "diary", "strength", "plan"]:
		{"orders": orders, "forces": forces, "diary": diary, "strength": strength, "plan": plan}[id].visible = id == to
	for id in tabs:
		tabs[id].set_pressed_no_signal(id == to)
	page().refresh()
	turned.emit(to)


func next(by := 1) -> void:
	var all := TABS.keys()
	turn(all[posmod(all.find(tab) + by, all.size())] if tab in all else "orders")


## What is in view follows the war, the rest when it is turned to.
func refresh() -> void:
	page().refresh()
