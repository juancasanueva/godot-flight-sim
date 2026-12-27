extends VBoxContainer
## What has happened, the latest first. A click shows where.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Sheet := preload("res://flight/campaign/screen/sheet.gd")
const War := preload("res://flight/campaign/war.gd")

signal pointed(at: Vector2)

var war: War
var list := List.new()
var _count := -1
var _last := -1.0


class List extends Sheet:
	func _tall(row: Variant) -> float:
		return 40.0 if row.has("head") else 32.0


	func _live(i: int, _at: Vector2) -> bool:
		return rows[i].get("at", Vector2.INF) != Vector2.INF


	func _paint(i: int, r: Rect2) -> void:
		var row: Dictionary = rows[i]
		if row.has("head"):
			Look.write(sheet, Vector2(12, r.position.y + 29), row.head, 20, Look.WHITE, Look.BOLD)
			sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Look.LINE)
			return
		if i == over and _live(i, spot):
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		var color: Color = [Look.RED, Look.FAINT, Look.BLUE][row.good + 1]
		sheet.draw_rect(Rect2(12, r.position.y + 7, 3, 18), color)
		Look.write(sheet, Vector2(26, r.position.y + 22), War.hour(row.time), 17, Look.MUTED, Look.MONO)
		Look.write(sheet, Vector2(80, r.position.y + 22), row.text, 19, Look.WHITE if row.good else Look.SOFT, Look.TEXT, r.size.x - 90)


func _init() -> void:
	add_child(list)
	list.pressed.connect(func(i, _at):
		if list.rows[i].get("at", Vector2.INF) != Vector2.INF:
			pointed.emit(list.rows[i].at))


func show_war(new: War) -> void:
	war = new
	_count = -1
	refresh()


func refresh() -> void:
	if war == null or war.diary.size() == _count and (war.diary.is_empty() or war.diary[-1].time == _last):
		return
	_count = war.diary.size()
	_last = war.diary[-1].time if war.diary else -1.0
	var news := Facts.news(war)
	news.reverse()
	var rows := []
	var day := ""
	for row in news:
		var here := War.stamp(row.time).left(-5)
		if here != day:
			day = here
			rows.append({"head": here.replace("Jun", "June")})
		rows.append(row)
	list.fill(rows)
