extends "res://flight/cockpit/viper_page.gd"
## The round scope of the radar warning receiver: who looks at the jet with a radar, by the side
## he is on. A near threat stands close to the middle. A click shows the five that matter most, or
## all of them.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const RADIUS := 244.0
const MOST := 5
enum { PRIORITY, OPEN }


func _init() -> void:
	titles = ["PRIORITY", "OPEN"]
	map_page = -1
	pod_page = -1
	engine_page = PRIORITY


## Fighters and missiles that the receiver hears, the most dangerous first.
func heard() -> Array:
	var threats := see.contacts.filter(func(contact: Picture.Contact) -> bool:
		return contact.kind == Picture.MISSILE or (contact.kind == Picture.HOSTILE and contact.speed > 0))
	threats.sort_custom(func(a: Picture.Contact, b: Picture.Contact) -> bool: return _danger(a) > _danger(b))
	return threats.slice(0, MOST) if page == PRIORITY else threats


static func _danger(contact: Picture.Contact) -> float:
	return (2e6 if contact.kind == Picture.MISSILE else (1e6 if contact.hunting else 0.0)) - contact.distance


func _draw_page() -> void:
	var middle := size * .5
	var pen := Look.Stroke.new()
	# The scale is printed on the glass: it never goes out.
	for radius in [34, 118]:
		pen.arc(middle, radius, 0, TAU, 60)
	for i in 24:
		var way := Vector2.UP.rotated(i * TAU / 24)
		pen.line(middle + way * (118 if i % 6 == 0 else (196 if i % 3 == 0 else 214)), middle + way * RADIUS)
	for i in 4:
		var way := Vector2.UP.rotated(i * TAU / 4)
		pen.line(middle + way * 34, middle + way * 118)
	pen.flush(_ink, Color(.42, .46, .42), 1, 2.4)
	if awake < 0:
		return
	if not shown():
		if awake > .8:
			pen.text(middle + Vector2(0, 90), "TEST", 40, .5)
			pen.flush(_ink, Look.GREEN, 1, 4)
		return
	# The cross in the middle beats while the receiver listens.
	var beat := 12 if fposmod(see.now, 1) < .5 else 20
	for i in 4:
		var way := Vector2.UP.rotated(i * TAU / 4)
		pen.line(middle + way * 8, middle + way * beat)
	pen.flush(_ink, Look.GREEN, 1, 4)
	var threats := heard()
	for i in threats.size():
		_threat(pen, threats[i], i == 0, middle)


func _threat(pen: Look.Stroke, contact: Picture.Contact, worst: bool, middle: Vector2) -> void:
	var at := middle + Faces.threat(contact) * (RADIUS - 34)
	if contact.kind == Picture.MISSILE:
		if fposmod(see.now, .3) < .2:
			pen.text(at + Vector2(0, 18), "M", 38, .5)
			pen.arc(at, 34, 0, TAU, 28)
	else:
		pen.text(at + Vector2(0, 18), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 38, .5)
		if contact.hunting:
			pen.arc(at, 38, 0, TAU, 28)
	if worst:
		pen.path([at + Vector2(0, -50), at + Vector2(50, 0), at + Vector2(0, 50), at + Vector2(-50, 0)], true)
	pen.flush(_ink, Look.GREEN, 1, 5)
