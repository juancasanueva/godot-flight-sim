extends RefCounted
## One designation shared by the gun sight and the missile acquisition ring.
const Missiles := preload("res://flight/gunnery/missiles.gd")
const RangeField := preload("res://flight/gunnery/range.gd")
const NAMES := ["BOARD", "SHIP", "DRONE", "TANK", "SITE", "RADAR"]
const Stroke := preload("res://flight/gunnery/stroke.gd")
const CALM := Color("50ff70")
const LOCKED := Color("ff4a35")
const WANTED := Color("ffc23d")
const LOCK_SIZE := 32.0
const CROWD := 14 # Symbols of surface targets at once, the nearest ones.

class Contact:
	var id: int
	var kind: int
	var label: String
	var box: Rect2
	var distance: float
	var bearing: int
	var heading := -1
	var wanted := false

	func range_text() -> String:
		return "%d M" % roundi(distance) if distance < 1000 else "%.2f KM" % (distance / 1000)

var contacts: Array[Contact] = []
var _selection: Contact
var locked: int:
	get: return _selection.id if _selection else -1
var ring_center: Vector2
var anchor: Vector2 # Where the ring is through the usual lens, for the words around it.
var radius := 0.0
var acquired := false
var shoot := false # A missile can leave now.
var marked := false # Red square and diamond: ready to shoot, or a missile is on its way.
var _manual := false
var _crowded := false
var _steps := 0

func clear() -> void:
	radius = 0.0
	acquired = false
	shoot = false
	marked = false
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

## Whether a contact is on the screen; through a closer lens some are past its edge.
func in_sight(contact: Contact, size: Vector2) -> bool:
	return Rect2(Vector2.ZERO, size).has_point(contact.box.get_center())

func update(field: RangeField, camera: Camera3D, aircraft: Vector3, time: float,
		size: Vector2, scale_ui: float, missile: Missiles.Profile = null, chase := false,
		depression := 0.0, lens := camera.fov) -> void:
	# The chase camera looks down at the jet; keep the ring near the forward horizon.
	anchor = size * Vector2(.5, .36 if chase else .5)
	var usual := tan(deg_to_rad(lens) * .5)
	if depression != 0.0:
		anchor.y -= .5 * size.y / usual * tan(depression)
	# The same size in every view: the cockpit is not harder to aim from.
	radius = minf(size.x, size.y) * missile.ring_scale if missile else 0.0
	# The wheel enlarges the ring like the rest of the view, and targets past the edge of a
	# closer one still count: a look at the instruments does not change what can be locked.
	ring_center = anchor
	var area := Rect2(Vector2.ZERO, size)
	if lens != camera.fov:
		var larger := usual / tan(deg_to_rad(camera.fov) * .5)
		ring_center = size * .5 + (anchor - size * .5) * larger
		radius *= larger
		larger = maxf(1, larger)
		area = Rect2(size * .5 * (1 - larger), size * larger)
	acquired = false
	shoot = false
	marked = false
	contacts.clear()
	_crowded = field.crowded()
	for i in field.targets.size():
		var target := field.targets[i]
		if not field.visible or target.destroyed <= time or not target.visible or target.friend:
			continue
		if missile and target.kind not in missile.kinds:
			continue
		if aircraft.distance_to(target.global_position) > target.sight:
			continue
		var box := _project(target, camera, area, scale_ui)
		if not box.has_area():
			continue
		var contact := Contact.new()
		contact.id = i
		contact.kind = target.kind
		contact.label = target.get_meta("contact_name", NAMES[target.kind])
		contact.box = box
		contact.wanted = target.wanted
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
	# What the order is about comes first, then the nearest.
	contacts.sort_custom(func(a: Contact, b: Contact):
		return a.distance < b.distance if a.wanted == b.wanted else a.wanted)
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

## Squares mark aircraft and hexagons surface targets. The selected one is complete,
## with its name and range, and turns red once a missile can take it, until that missile arrives.
func draw(hud: Control, ink: Color, scale_ui: float) -> void:
	hud.draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
	var pen := Stroke.new()
	if radius > 0:
		pen.arc(ring_center, radius, 0, TAU, 120)
		for axis: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			pen.line(ring_center + axis * radius, ring_center + axis * (radius - 10 * scale_ui))
		pen.flush(hud, Color(ink, .8), scale_ui, 1.4)
	var crowd := 0
	var written := [_selection.box.get_center()] if _selection else []
	var gold := Stroke.new()
	for contact in contacts:
		if contact == _selection or not in_sight(contact, hud.size):
			continue
		if _crowded and contact.kind != RangeField.DRONE:
			crowd += 1
			if crowd > CROWD:
				continue
		var ink_pen := gold if contact.wanted else pen
		_container(ink_pen, contact, .62)
		var spot := contact.box.get_center()
		if contact.distance < 4000 and not (_crowded and written.any(func(at: Vector2) -> bool:
				return absf(at.y - spot.y) < 11 * scale_ui and absf(at.x - spot.x) < 90 * scale_ui)):
			written.append(spot)
			ink_pen.text(spot + Vector2(15, 4) * scale_ui, contact.label.to_upper(), 8 * scale_ui)
	pen.flush(hud, Color(CALM, .6), scale_ui, 1.2)
	gold.flush(hud, Color(WANTED, .9), scale_ui, 1.5)
	if not _selection or not in_sight(_selection, hud.size):
		return
	var color := LOCKED if marked else CALM
	var center := _selection.box.get_center()
	_container(pen, _selection, 1)
	if marked:
		var r := 10.5 * scale_ui
		pen.path([center + Vector2.UP * r, center + Vector2.RIGHT * r, center + Vector2.DOWN * r, center + Vector2.LEFT * r], true)
	# Keep the caption on screen: it moves to the other side near the right edge.
	var gap := _selection.box.size.x * .5 + 9 * scale_ui
	var text := _selection.label.to_upper()
	var left := center.x + gap + Stroke.width(text, 12 * scale_ui) > hud.size.x - 6
	var start := center + Vector2(-gap if left else gap, -1 * scale_ui)
	pen.text(start, text, 12 * scale_ui, 1.0 if left else 0.0)
	pen.text(start + Vector2(0, 17 * scale_ui), _selection.range_text(), 11 * scale_ui, 1.0 if left else 0.0)
	pen.flush(hud, color, scale_ui, 2)


func _container(pen: Stroke, contact: Contact, share: float) -> void:
	var center := contact.box.get_center()
	var half := contact.box.size.x * .5 * share
	if contact.kind == RangeField.DRONE:
		pen.box(Rect2(center - Vector2.ONE * half, Vector2.ONE * half * 2))
		return
	var hexagon := PackedVector2Array()
	for i in 6:
		hexagon.append(center + Vector2.from_angle(i * PI / 3) * half * 1.15)
	pen.path(hexagon, true)
