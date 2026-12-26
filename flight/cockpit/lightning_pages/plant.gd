extends "res://flight/cockpit/lightning_pages/signs.gd"
## ENG: dials of the engine and the hydraulics. FUEL: the tanks where the jet has them.
## Box of each tank, in pixels from the middle of the page and its top.
const TANKS := {"F1": Rect2(-56, 44, 112, 74), "F2L": Rect2(-56, 126, 53, 56), "F2R": Rect2(3, 126, 53, 56), "F3L": Rect2(-56, 194, 53, 62), "F3R": Rect2(3, 194, 53, 62),
	"F4L": Rect2(-56, 284, 53, 58), "F4R": Rect2(3, 284, 53, 58), "F5L": Rect2(-56, 352, 41, 84), "F5R": Rect2(15, 352, 41, 84)}
const WING := [Vector2(70, 268), Vector2(112, 206), Vector2(112, 384), Vector2(70, 340)] # The right one, its inner side first.


static func engine(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var drop := (room.y - 588) * .5
	var step := 172.0
	var mid := room.x * .5
	for i in 3:
		var top: Array = [["THRUST", str(roundi(jet.thrust)), jet.thrust / Systems.WET, INF], ["EGT", str(roundi(jet.ftit)), jet.ftit / 1200, .90], ["NOZZLE", str(roundi(jet.nozzle)), jet.nozzle / 100, INF]][i]
		var low: Array = [["N1 RPM", "%.1f" % jet.fan, jet.fan / 110, .94], ["N2 RPM", "%.1f" % jet.rpm, jet.rpm / 110, .94], ["OIL", "%.1f" % jet.oil, jet.oil / 110, .92]][i]
		gauge(on, pen, Vector2(mid + (i - 1) * step, 158 + drop * .7), 49, top[0], top[1], top[2], top[3])
		gauge(on, pen, Vector2(mid + (i - 1) * step, 446 + drop * 1.3), 49, low[0], low[1], low[2], low[3])
	for i in 3:
		var item: Array = [["FF", str(roundi(jet.flow / 50) * 50), false], ["HYDA", str(roundi(jet.hydraulic[0])), jet.lit("HYD A")], ["HYDB", str(roundi(jet.hydraulic[1])), jet.lit("HYD B")]][i]
		var y := 306 + drop
		var box := Rect2(mid + (i - 1) * step - 16, y - 24, 88, 34)
		pen.box(box)
		pen.text(Vector2(box.position.x - 8, y), item[0], 16, 1)
		pen.text(Vector2(box.end.x - 9, y + 1), item[1], 18, 1)
		pen.flush(on, YELLOW if item[2] else LIME, 1, 2.9)
	legend(pen, Vector2(room.x * .5, 28), ["A-ICE", "AUTO"], .5, 15)
	legend(pen, Vector2(room.x - 14, 28), ["IPP", "%d%%" % roundi(jet.package)], 1, 15)
	pen.flush(on, LIME, 1, 2.8)
	if jet.burning and flash(see, .6):
		block(on, pen, Rect2(mid - 100, 352 + drop, 200, 34), "ENGINE FIRE", RED, NIGHT, 20)
	title(on, pen, see, "ENG")


static func turning(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	gauge(on, pen, Vector2(room.x * .28, room.y * .42), 38, "THRUST", str(roundi(jet.thrust)), jet.thrust / Systems.WET)
	gauge(on, pen, Vector2(room.x * .74, room.y * .42), 38, "EGT", str(roundi(jet.ftit)), jet.ftit / 1200, .90)


static func fuel(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var drop := (room.y - 588) * .38
	var mid := Vector2(room.x * .5, 30 + drop)
	var held := jet.cells()
	for tank: String in TANKS:
		var box: Rect2 = TANKS[tank]
		box.position += mid
		_tank(on, pen, corners(box), box, held[tank], roundi(held[tank] * Systems.INTERNAL * Systems.CELLS[tank] / 10) * 10, tank)
	for side: int in [-1, 1]:
		var shape := half(WING, mid, 1, side)
		var box := Rect2(mid + Vector2(70 if side > 0 else -112, 206), Vector2(42, 178))
		var tank := "RW" if side > 0 else "LW"
		_tank(on, pen, shape, box, held[tank], roundi(held[tank] * Systems.INTERNAL * Systems.CELLS[tank] / 10) * 10, "")
		pen.text(mid + Vector2(side * 91, 200), tank, 13, .5)
		pen.flush(on, PALE, 1, 2.4)
	pen.text(mid + Vector2(0, 276), "CG %d" % (24 - roundi(9 * (1 - jet.fuel / Systems.INTERNAL))), 14, .5)
	legend(pen, Vector2(24, 150 + drop), ["GW: %s" % Systems.thousands(jet.weight()), "FLOW: %d" % (roundi(jet.flow / 100) * 100), "FEED: 45"], 0, 14)
	pen.flush(on, LIME, 1, 2.6)
	var total := Rect2(room.x - 170, 66, 156, 104)
	pen.box(total)
	legend(pen, total.position + Vector2(12, 30), ["TOT:%s" % Systems.thousands(jet.fuel), "INT:%s" % Systems.thousands(jet.fuel), "EXT:0.0"], 0, 18)
	pen.flush(on, YELLOW if jet.fuel < jet.bingo else LIME, 1, 2.9)
	for item in [["JOKER", Systems.JOKER, 262], ["BINGO", Systems.BINGO_FUEL, 330]]:
		legend(pen, Vector2(room.x - 14, item[2] + drop), [item[0], Systems.thousands(item[1])], 1, 16)
		pen.flush(on, YELLOW if jet.fuel < item[1] else LIME, 1, 2.8)
	var minutes := int(jet.fuel / maxf(jet.flow, 1) * 60)
	legend(pen, Vector2(14, 330 + drop), ["TIME", "%d:%02d" % [mini(minutes / 60, 9), minutes % 60]], 0, 16)
	pen.flush(on, LIME, 1, 2.8)
	for item in [[14.0, 0], [room.x - 14, 1]]:
		legend(pen, Vector2(item[0], 404 + drop), ["FUEL", "XFER", ["LEFT", "RIGHT"][item[1]]], item[1], 15)
	pen.flush(on, GREY, 1, 2.6)
	danger(on, pen, Rect2(14, 232 + drop * .6, 98, 56), ["DUMP"])
	danger(on, pen, Rect2(14, room.y - 76, 98, 62), ["MFSOV"])
	danger(on, pen, Rect2(room.x - 112, room.y - 76, 98, 62), ["EMER", "REFUEL"])
	title(on, pen, see, "FUEL")


# The level stands as high as the tank is full.
static func _tank(on: Control, pen: Stroke, shape: PackedVector2Array, box: Rect2, share: float, pounds: int, name_: String) -> void:
	var level := box.end.y - box.size.y * share
	if share > .01:
		for part in Geometry2D.intersect_polygons(shape, corners(Rect2(box.position.x - 1, level, box.size.x + 2, box.end.y - level + 1))):
			on.draw_colored_polygon(part, PURPLE)
	pen.path(shape, true)
	pen.flush(on, PALE, 1, 2.3)
	if name_:
		pen.text(box.position + Vector2(5, 16), name_, 11)
	pen.text(Vector2(box.get_center().x if box.size.x > 80 or not name_ else box.end.x - 4, box.get_center().y + 11), str(pounds), 13 if name_ else 12, .5 if box.size.x > 80 or not name_ else 1.0)
	pen.flush(on, PALE, 1, 2.5)


static func tanks(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var box := Rect2(room.x * .5 - 24, 24, 48, room.y - 72)
	var tall := box.size.y * jet.fuel / Systems.INTERNAL
	on.draw_rect(Rect2(box.position.x, box.end.y - tall, box.size.x, tall), PURPLE)
	pen.box(box)
	pen.flush(on, PALE, 1, 2.6)
	pen.text(Vector2(box.position.x - 12, 60), Systems.thousands(jet.fuel), 21, 1)
	pen.text(Vector2(box.end.x + 12, 60), "BGO %s" % Systems.thousands(jet.bingo), 13)
	pen.flush(on, YELLOW if jet.fuel < jet.bingo else LIME, 1, 3)
