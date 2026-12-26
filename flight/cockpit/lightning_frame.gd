extends Control
## The lines between the windows of the F-35's display and the keys on them: dotted triangles that open
## a window or join two, the names of the small windows, and the red border of a threat.
const Signs := preload("res://flight/cockpit/lightning_pages/signs.gd")
var stage: SubViewport # lightning_displays.gd, which knows the windows.
var _pen := Signs.Stroke.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	if not stage.lit():
		return
	for i in stage.MAINS:
		if not stage.screens[i].visible:
			continue
		var whole: Rect2 = stage.portal(i)
		_pen.box(whole.grow(-1.5))
		if stage.open[i]:
			var y: float = whole.end.y - stage.LOW
			_pen.line(Vector2(whole.position.x, y), Vector2(whole.end.x, y))
			_pen.line(Vector2(whole.get_center().x, y), Vector2(whole.get_center().x, whole.end.y))
	_pen.flush(self, Signs.RULE, 1, 2)
	for i in stage.MAINS:
		if stage.screens[i].visible:
			_keys(i)
	if stage.screens[stage.chosen].visible:
		var room: Rect2 = Rect2(stage.screens[stage.chosen].position, stage.screens[stage.chosen].room).grow(-4)
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			var at := room.position + corner * room.size
			var way := Vector2.ONE - corner * 2
			_pen.path([at + Vector2(way.x * 26, 0), at, at + Vector2(0, way.y * 26)])
		_pen.flush(self, Signs.LIME, 1, 3.4)
	# A radar that has locked the jet, or a missile on its way.
	if stage.see.warning == 1 or stage.see.warning > 1 and Signs.flash(stage.see, .36):
		draw_rect(Rect2(Vector2.ZERO, size).grow(-4), Signs.RED, false, 4 if stage.see.warning == 1 else 8)


func _keys(i: int) -> void:
	var up: bool = not stage.open[i]
	var fold: Rect2 = stage.fold_key(i).grow(-7)
	var tip := fold.position.y if up else fold.end.y
	var foot := fold.end.y if up else fold.position.y
	_dotted([Vector2(fold.position.x, foot), Vector2(fold.get_center().x, tip), Vector2(fold.end.x, foot)])
	var join: Rect2 = stage.join_key(i).grow(-6)
	var right: bool = (i % 2 == 0) != stage.wide[i / 2]
	tip = join.end.x if right else join.position.x
	foot = join.position.x if right else join.end.x
	_dotted([Vector2(foot, join.position.y), Vector2(tip, join.get_center().y), Vector2(foot, join.end.y)])
	for k in 2:
		var box: Rect2 = stage.tab(i, k)
		var words: String = stage.screens[stage.below(i, k)].titles[stage.screens[stage.below(i, k)].page]
		if up:
			_pen.path([Vector2(box.position.x, box.end.y), box.position + Vector2(12, 4), Vector2(box.end.x - 12, box.position.y + 4), box.end])
			_pen.flush(self, Signs.RULE, 1, 2.2)
		else: # Over a picture the name needs a ground of its own.
			draw_rect(Rect2(box.get_center().x - words.length() * 6.5 - 6, box.position.y + 6, words.length() * 13 + 12, 26), Color(Signs.NIGHT, .75))
		_pen.text(Vector2(box.get_center().x, box.end.y - 10), words, 15, .5)
		_pen.flush(self, Signs.LIME, 1, 2.8)


func _dotted(corners: Array) -> void:
	for i in corners.size():
		var a: Vector2 = corners[i]
		var b: Vector2 = corners[(i + 1) % corners.size()]
		var n := maxi(1, roundi(a.distance_to(b) / 7))
		for k in n:
			_pen.line(a.lerp(b, float(k) / n), a.lerp(b, (k + .55) / n))
	_pen.flush(self, Signs.AQUA, 1, 2.8)
