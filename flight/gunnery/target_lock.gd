extends RefCounted
## One designation shared by the gun sight and the missile acquisition ring.
const Missiles := preload("res://flight/gunnery/missiles.gd")
const RangeField := preload("res://flight/gunnery/range.gd")
const NAMES := ["BOARD", "SHIP", "DRONE", "TANK"]
const SHADOW := Color(.012, .045, .032, .9)
const LOCK_SIZE := 32.0
const VIPER_RING_SCALE := .34  # Keep the largest ring between the HUD tapes.

class Contact:
	var id: int
	var kind: int
	var label: String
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
var ring_center: Vector2
var radius := 0.0
var acquired := false
var shoot := false
var _manual := false
var _steps := 0

func clear() -> void:
	radius = 0.0
	acquired = false
	shoot = false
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
	var center := pose * target.lock_center
	if camera.is_position_behind(center):
		return Rect2()
	var point := camera.unproject_position(center)
	if not screen.has_point(point):
		return Rect2()
	for i in 8:
		var corner := pose * bounds.get_endpoint(i)
		if camera.is_position_behind(corner):
			return Rect2()
	var extent := Vector2.ONE * LOCK_SIZE * scale_ui
	return Rect2(point - extent * .5, extent)

func _inside(contact: Contact) -> bool:
	return ring_center.distance_to(contact.box.get_center()) <= radius

func update(field: RangeField, camera: Camera3D, aircraft: Vector3, time: float,
		size: Vector2, scale_ui: float, missile: Missiles.Profile = null, chase := false,
		depression := 0.0) -> void:
	# The chase camera looks down at the jet; keep the ring near the forward horizon.
	ring_center = size * Vector2(.5, .36 if chase else .5)
	var ring_span := minf(size.x, size.y)
	if depression != 0.0:
		# Scale with the F-16 combiner as the camera widens on narrow screens.
		var focal_px := .5 * size.y / tan(deg_to_rad(camera.fov) * .5)
		ring_center.y -= focal_px * tan(depression)
		ring_span = focal_px * VIPER_RING_SCALE
	radius = ring_span * missile.ring_scale if missile else 0.0
	acquired = false
	shoot = false
	contacts.clear()
	for i in field.targets.size():
		var target := field.targets[i]
		if not field.visible or target.destroyed <= time or not target.visible:
			continue
		if missile and target.kind not in missile.kinds:
			continue
		var box := _project(target, camera, Rect2(Vector2.ZERO, size), scale_ui)
		if not box.has_area():
			continue
		var contact := Contact.new()
		contact.id = i
		contact.kind = target.kind
		contact.label = target.get_meta("contact_name", NAMES[target.kind])
		contact.box = box
		var offset := target.global_transform * target.lock_center - aircraft
		contact.distance = offset.length()
		contact.bearing = _degrees(offset)
		if target.kind in [RangeField.DRONE, RangeField.SHIP]:
			contact.heading = _degrees(-target.global_basis.z)
		contacts.append(contact)
	if contacts.is_empty():
		_selection = null
		_manual = false
		_steps = 0
		return
	contacts.sort_custom(func(a: Contact, b: Contact): return a.distance < b.distance)
	var index := 0
	if _manual:
		index = contacts.find_custom(func(c: Contact): return c.id == locked)
		if index == -1:
			index = 0
			_manual = false
	if not _manual and missile:
		index = maxi(0, contacts.find_custom(_inside))
	if _steps:
		index = (index + _steps) % contacts.size()
		_manual = true
		_steps = 0
	_selection = contacts[index]
	acquired = missile != null and _inside(_selection)
	shoot = acquired and _selection.distance <= missile.reach

func draw(hud: Control, ink: Color, scale_ui: float) -> void:
	hud.draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
	if radius > 0:
		for outline in [true, false]:
			var pen := SHADOW if outline else ink
			var width := (3.4 if outline else 1.6) * scale_ui
			hud.draw_arc(ring_center, radius, 0, TAU, 160, pen, width, true)
			for axis: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				var mark := ring_center + axis * radius
				hud.draw_line(mark, mark - axis * 10 * scale_ui, pen, width, true)
	if not _selection:
		return
	var frame := _selection.box

	var center := frame.get_center()
	var text := ["LOCK  %s %02d" % [_selection.label, locked + 1],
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
		if shoot:
			var r := 10.5 * scale_ui
			hud.draw_polyline(PackedVector2Array([center + Vector2.UP * r, center + Vector2.RIGHT * r,
				center + Vector2.DOWN * r, center + Vector2.LEFT * r, center + Vector2.UP * r]), pen, width, true)
			var top := Vector2(center.x - 46 * scale_ui, frame.position.y - 7 * scale_ui)
			var font_size := roundi(18 * scale_ui)
			if outline:
				hud.draw_rect(Rect2(top + Vector2(9, -18) * scale_ui, Vector2(74, 23) * scale_ui), pen)
			else:
				hud.draw_string(ThemeDB.fallback_font, top, "SHOOT", HORIZONTAL_ALIGNMENT_CENTER,
					92 * scale_ui, font_size, pen)
		hud.draw_line(edge, joint, pen, width * .75, true)
	hud.draw_set_transform(label, 0, Vector2.ONE * scale_ui)
	hud.draw_rect(Rect2(Vector2.ZERO, label_size / scale_ui), Color(SHADOW, .72))
	hud.draw_rect(Rect2(0, 0, 2, label_size.y / scale_ui), ink)
	for i in text.size():
		hud.draw_string(ThemeDB.fallback_font, Vector2(10, 18 + 18*i), text[i],
			HORIZONTAL_ALIGNMENT_LEFT, -1, 14, ink)
