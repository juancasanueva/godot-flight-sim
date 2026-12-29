extends "res://flight/cockpit/fulcrum_page.gd"
## ЭКРАН, the small tube that spells out what is wrong with the jet. Its other pages hold
## the engines, for the start-up, and the stores.
enum { STATE, ENGINES, STORES }
## Lamps that have words, the most serious first.
const FAULTS := [["FIRE R", ["ПОЖАР", "ПРАВ ДВИГ"]], ["FIRE L", ["ПОЖАР", "ЛЕВ ДВИГ"]], ["SINK", ["ВЫВОДИ", "ИЗ ПИКИР"]],
	["LOW", ["ВЫСОТА", "ОПАСНАЯ"]], ["HYDRAULIC", ["ГИДРО", "ОБЩ"]], ["FCS", ["ОТКАЗ", "СОС"]], ["R OIL", ["МАСЛО", "ПРАВ ДВИГ"]],
	["L OIL", ["МАСЛО", "ЛЕВ ДВИГ"]], ["R GEN", ["ГЕНЕРАТОР", "ПЕРЕМ"]], ["L GEN", ["ГЕНЕРАТОР", "ПОСТ"]],
	["FUEL LOW", ["ОСТАЛОСЬ", "550 КГ"]], ["MANEUVER", ["ПЕРЕГРУЗКА", "ВЕЛИКА"]], ["CRITICAL", ["УГОЛ АТАКИ", "ВЕЛИК"]],
	["BINGO", ["ТОПЛИВО", "ДОМОЙ"]]]


func _init() -> void:
	titles = ["ЭКРАН", "ДВИГ", "ОРУЖИЕ"]
	map_page = NONE
	pod_page = NONE
	engine_page = ENGINES
	area = Vector2(256, 152)
	super()


func _equipment() -> Array:
	return ["ЭКРАН", "ДВИГ", "ГИДРО"]


## What the tube says now, in two lines.
func message() -> Array:
	if see.warning > 1:
		return ["ПУСК", "РАКЕТЫ"]
	var wrong := FAULTS.filter(func(fault: Array) -> bool: return see.systems.lit(fault[0]))
	if wrong.is_empty():
		return ["ЭКРАН", "ГОДЕН"]
	# The first ones take turns.
	return wrong[int(see.now / 1.6) % mini(wrong.size(), 3)][1]


func _tabs(_pen: Look.Stroke) -> void:
	pass


# The words say enough.
func _alert(_pen: Look.Stroke) -> void:
	pass


func _body(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	match page:
		STATE:
			var words := message()
			for i in 2:
				say(pen, Vector2(area.x * .5, 68 + i * 48), words[i], 28 if words[i].length() < 9 else 23, Look.GREEN, .5, 4)
		ENGINES:
			for i in 2:
				say(pen, Vector2(120 + i * 118, 34), "ЛП"[i], 24, Look.GREEN, 1, 3.6)
				say(pen, Vector2(130 + i * 112, 74), str(roundi(jet.core[i])), 26, Look.GREEN, 1, 3.8)
				say(pen, Vector2(130 + i * 112, 108), str(roundi(jet.egt[i])), 26, Look.GREEN, 1, 3.8)
				say(pen, Vector2(130 + i * 112, 142), str(jet.bars(i)), 26, Look.GREEN, 1, 3.8)
			for row in 3:
				say(pen, Vector2(10, 74 + row * 34), ["Н%", "Т°", "ГС"][row], 20, Look.GREEN, 0, 3)
		STORES:
			for i in mini(see.weapons.size(), 4):
				var item: Dictionary = see.weapons[i]
				var y := 34 + i * 35
				if item.selected and see.nav.armed:
					_ink.draw_rect(Rect2(4, y - 27, area.x - 8, 33), Color(Look.GREEN, .28))
				say(pen, Vector2(12, y), "ПУШКА" if item.name == "GUN" else Sight.KINDS.get(Sight.CODES.get(item.name, ""), item.name), 24, Look.GREEN, 0, 3.6)
				say(pen, Vector2(area.x - 12, y), "-" if not item.carried else ("∞" if item.count < 0 else str(item.count)), 24, Look.GREEN, 1, 3.6)
