extends RefCounted
## Visual designations for the practice range. Never changes the gun or flight path.
const RangeField := preload("res://flight/gunnery/range.gd")
const NAMES := ["BOARD", "SHIP", "DRONE", "TANK"]
const SHADOW := Color(.012, .045, .032, .9)

class Contact:
	var id: int
	var kind: int
	var box: Rect2
	var distance: float
	var bearing: int
	var heading := -1

	func range_text() -> String:
		return "%d M" % roundi(distance) if distance < 1000 else "%.2f KM" % (distance / 1000)

var contacts: Array[Contact] = []
var _selection: Contact
var locked: int:
	get: return _selection.id if _selection else -1
var _manual := false
var _steps := 0

func clear() -> void:
	contacts.clear()
	_selection = null
	_manual = false
	_steps = 0

func cycle() -> void:
	_steps += 1

func _degrees(direction: Vector3) -> int:
	return posmod(roundi(rad_to_deg(atan2(direction.x, -direction.z))), 360)

func _project(target: RangeField.Target, camera: Camera3D, screen: Rect2, scale_ui: float) -> Rect2:
	var bounds := target.get_aabb()
	var pose := target.global_transform
	var center := pose * bounds.get_center()
	if camera.is_position_behind(center) or not screen.has_point(camera.unproject_position(center)):
		return Rect2()
	var box := Rect2(camera.unproject_position(center), Vector2.ZERO)
	for i in 8:
		var corner := pose * bounds.get_endpoint(i)
		if camera.is_position_behind(corner):
			return Rect2()
		box = box.expand(camera.unproject_position(corner))
	# Keep distant contacts legible, with a little room around the mesh.
	var extent := (box.size + Vector2.ONE * 8 * scale_ui).max(Vector2.ONE * 16 * scale_ui)
	return Rect2(box.get_center() - extent * .5, extent)

func update(field: RangeField, camera: Camera3D, aircraft: Vector3, time: float, size: Vector2, scale_ui: float) -> void:
	contacts.clear()
	for i in field.targets.size():
		var target := field.targets[i]
		if target.destroyed <= time or not target.visible:
			continue
		var box := _project(target, camera, Rect2(Vector2.ZERO, size), scale_ui)
		if not box.has_area():
			continue
		var contact := Contact.new()
		contact.id = i
		contact.kind = target.kind
		contact.box = box
		var offset := target.global_transform * target.get_aabb().get_center() - aircraft
		contact.distance = offset.length()
		contact.bearing = _degrees(offset)
		if target.kind in [RangeField.DRONE, RangeField.SHIP]:
			contact.heading = _degrees(-target.global_basis.z)
		contacts.append(contact)
	if contacts.is_empty():
		clear()
		return
	contacts.sort_custom(func(a: Contact, b: Contact): return a.distance < b.distance)
	var index := 0
	if _manual:
		index = contacts.find_custom(func(c: Contact): return c.id == locked)
		if index == -1:
			_manual = false
			index = 0
	if _steps:
		index = (index + _steps) % contacts.size()
		_manual = true
		_steps = 0
	_selection = contacts[index]

func draw(hud: Control, ink: Color, scale_ui: float) -> void:
	if not _selection:
		return
	var frame := _selection.box.grow(5 * scale_ui)
	hud.draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)

	var center := frame.get_center()
	var text := ["LOCK  %s %02d" % [NAMES[_selection.kind], locked + 1],
		"RNG   " + _selection.range_text(), "BRG   %03d°" % _selection.bearing]
	if _selection.heading >= 0:
		text.append("HDG   %03d°" % _selection.heading)
	var label_size := Vector2(148, text.size() * 18 + 10) * scale_ui
	var space := 42 * scale_ui + label_size.x
	var right := frame.position.x < space or (center.x >= hud.size.x * .5 - 8 * scale_ui and frame.end.x + space < hud.size.x)
	var edge := Vector2(frame.end.x if right else frame.position.x, center.y)
	var x := edge.x + 42 * scale_ui if right else edge.x - label_size.x - 42 * scale_ui
	var label := Vector2(x, center.y - label_size.y - 20 * scale_ui)
	label = label.clamp(Vector2.ONE * 6, (hud.size - label_size - Vector2.ONE * 6).max(Vector2.ZERO))
	var joint := label + Vector2(0 if right else label_size.x, label_size.y * .75)
	for outline in [true, false]:
		var pen := SHADOW if outline else ink
		var width := (4.0 if outline else 2.0) * scale_ui
		hud.draw_rect(frame, pen, false, width, true)
		hud.draw_line(edge, joint, pen, width * .75, true)
		var top := Vector2(center.x, frame.position.y)
		hud.draw_polyline(PackedVector2Array([top + Vector2(-6,-9)*scale_ui, top,
			top + Vector2(6,-9)*scale_ui]), pen, width, true)
	hud.draw_set_transform(label, 0, Vector2.ONE * scale_ui)
	hud.draw_rect(Rect2(Vector2.ZERO, label_size / scale_ui), Color(SHADOW, .72))
	hud.draw_rect(Rect2(0, 0, 2, label_size.y / scale_ui), ink)
	for i in text.size():
		hud.draw_string(ThemeDB.fallback_font, Vector2(10, 18 + 18*i), text[i],
			HORIZONTAL_ALIGNMENT_LEFT, -1, 14, ink)
