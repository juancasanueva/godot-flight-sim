extends Node2D
## Battalions and batteries. Each is a small node that draws itself when it changes and is
## otherwise only moved. They stand beside each other, never upon each other.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")

var map
var marks := {} # By the id of the unit.
var _spots: Array[Vector2] = [Vector2.ZERO]


class Mark extends Node2D:
	var row := {}
	var goal := Vector2.ZERO
	var from := Vector2.ZERO # Where the unit really is, when there was no room for its sign.
	var picked := false
	var _was := []

	func take(new: Dictionary, chosen: bool) -> void:
		row = new
		picked = chosen
		modulate.a = 1.0 if row.side == Theatre.BLUE else .38 + .62 * clampf(row.known, 0, 1)
		tell()

	func tell() -> void:
		var now := [row.kind, snappedf(row.strength, .05), picked, from.round()]
		if now != _was:
			_was = now
			queue_redraw()

	func _draw() -> void:
		if from.length() > 20:
			draw_line(Vector2.ZERO, from, Color(Look.INK, .6), 3, true)
			draw_line(Vector2.ZERO, from, Color(Look.SIDES[row.side], .55), 1.1, true)
			draw_circle(from, 2, Look.SIDES[row.side], true, -1, true)
		Symbols.unit(self, Vector2.ZERO, row.side, row.kind, row.strength, picked)


func _init() -> void:
	# Below the place first, then round it, wider and wider.
	for r: Vector2 in [Vector2(34, 32), Vector2(50, 40), Vector2(66, 56), Vector2(92, 76)]:
		for i in 12:
			_spots.append(Vector2.from_angle(PI / 2 + TAU * ((i + 1) / 2) / 12 * (1 if i % 2 else -1)) * r)


func clear() -> void:
	for id in marks:
		marks[id].queue_free()
	marks.clear()


func refresh() -> void:
	var seen := {}
	if not map.still:
		for row in Facts.units(map.war):
			if not map.shown["defences" if row.battery else "ground"]:
				continue
			seen[row.id] = true
			if not marks.has(row.id):
				var mark := Mark.new()
				mark.row = row
				marks[row.id] = mark
				add_child(mark)
				mark.position = Vector2.INF
			marks[row.id].take(row, false)
	for id in marks.keys():
		if not seen.has(id):
			marks[id].queue_free()
			marks.erase(id)


func arrange(room) -> void:
	for id in marks:
		var mark: Mark = marks[id]
		var at: Vector2 = mark.row.at / map.metres
		var half: Vector2 = (Vector2(16, 17) if mark.row.side == Theatre.BLUE else Vector2(16, 20)) * map.grain
		var goal := at
		for spot in _spots:
			goal = at + spot * map.grain
			if room.open(Rect2(goal - half, half * 2)):
				break
		room.take(Rect2(goal - half, half * 2))
		mark.goal = goal
		mark.from = (at - goal) / map.grain
		mark.scale = Vector2.ONE * map.grain
		# After a change of scale they are there at once.
		if map.metres != _scale or not mark.position.is_finite():
			mark.position = goal
		mark.tell()
	_scale = map.metres


var _scale := 0.0


func move(delta: float) -> void:
	var share := 1 - exp(-7 * delta)
	for id in marks:
		var mark: Mark = marks[id]
		if mark.position.distance_squared_to(mark.goal) > .04:
			mark.position = mark.position.lerp(mark.goal, share)


func unit_at(at: Vector2) -> int:
	for id in marks:
		if absf(at.x - marks[id].position.x) < 15 and absf(at.y - marks[id].position.y) < 14:
			return id
	return 0


func about(id: int) -> Array:
	if not marks.has(id):
		return []
	var row: Dictionary = marks[id].row
	var out := [[row.title, Look.SIDES[row.side]], [Facts.kind_title(row.kind), Look.SOFT], [Facts.doing(map.war, row), Look.WHITE]]
	if row.count >= 0:
		out.append(["%d of %d vehicles" % [row.count, row.full], Look.SOFT])
	if row.battery:
		out.append(["Reaches %s, down to %s" % [Facts.miles(Roster.DEFENCES[row.kind].reach), Facts.feet(maxf(1, Roster.DEFENCES[row.kind].floor))], Look.SOFT])
	if row.side == Theatre.RED:
		out.append(["Seen " + Facts.ago(row.ago), Look.MUTED])
	return out
