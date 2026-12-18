extends Control
## One transparent texture for the combiner, data display and four steam gauges.
const FlightPanel := preload("res://flight/cockpit/panel.gd")
const GREEN := Color("78ff75")
const BLACK := Color("10161a")
const GOLD := Color("ffc332")
var panel: FlightPanel
var ink: Color

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _draw() -> void:
	if not panel.powered:
		return
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	_combiner()
	_meter(Vector2(624,112), false)
	_meter(Vector2(848,112), true)
	_attitude(Vector2(624,336))
	_compass(Vector2(848,336))
	draw_set_transform(Vector2(512,448))
	draw_rect(Rect2(0,0,448,156), Color("06150e"))
	var nav := panel.avionics
	_text(224, 29, "UHF  305.00     STPT  %s" % (nav.guidance if nav.guidance else "1"), 26, GREEN)
	_text(224, 77, "VHF  127.00      HDG  %03d" % panel.heading, 26, GREEN)
	_text(224, 125, "M  4    %02d KM     %s" % [nav.km, "ARM" if nav.armed else "NAV"], 26, GREEN)

func _text(x: float, y: float, value: String, px: int, color: Color) -> void:
	var font := panel.face
	var w := font.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var at := Vector2(x-w*.5,y+px*.35)
	if color == GREEN:
		draw_string(font, at + Vector2(1,2), value, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color("00190cb0"))
	draw_string(font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

func _line(a: Vector2, b: Vector2, color: Color, width := 3.0) -> void:
	draw_line(a, b, color, width, true)

func _combiner() -> void:
	draw_set_transform(Vector2(256,256))
	var hdg := panel.heading
	for i in range(-10,11):
		var x := i*10
		_line(Vector2(x,-148), Vector2(x,-148-(12 if (hdg+i)%5 == 0 else 6)), GREEN)
		if (hdg+i)%10 == 0:
			_text(x,-180,"%02d" % (wrapi(hdg+i,0,360)/10),20,GREEN)
	draw_rect(Rect2(-30,-146,60,30),GREEN,false,2.5)
	_text(0,-131,"%03d" % hdg,22,GREEN)
	for s in [-1,1]:
		var reading := panel.speed_kt if s < 0 else panel.altitude_ft
		var step := 10 if s < 0 else 100
		for i in range(-4,5):
			var value: int = roundi(float(reading)/step) + i
			var y: float = (float(reading)/step-value) * 23
			if absf(y) > 95 or value < 0:
				continue
			_line(Vector2(s*130,y),Vector2(s*(149 if value%5==0 else 140),y),GREEN)
			if value%5 == 0 and absf(y)>24:
				_text(181*s,y,str(value*step),19,GREEN)
		draw_rect(Rect2(s*181-44,-17,88,34),GREEN,false,3)
		_text(s*181,0,str(reading),23,GREEN)
		_line(Vector2(14*s,0),Vector2(45*s,0),GREEN)
	draw_arc(Vector2.ZERO,14,0,TAU,32,GREEN,3,true)
	_line(Vector2(0,-15),Vector2(0,-32),GREEN)
	_text(-152,151,"ARM" if panel.avionics.armed else "NAV",24,GREEN)
	_text(134,151,"R %05d" % panel.clearance_ft,21,GREEN)
	if panel.sink_warning:
		_text(0,110,"PULL UP",25,GOLD)
	draw_set_transform(Vector2(256,256), panel.bank)
	var pitch := rad_to_deg(panel.pitch)
	for i in range(-18,19):
		var y := (pitch-i*5)*17
		if absf(y)>101:
			continue
		for s in [-1,1]:
			var end := 86 if i else 115
			_line(Vector2(38*s,y),Vector2(end*s,y),GREEN,2)
			if i:
				_line(Vector2(end*s,y),Vector2(end*s,y+signi(i)*9),GREEN,2)
				_text(103*s,y,str(absi(i*5)),18,GREEN)

func _meter(center: Vector2, altimeter: bool) -> void:
	draw_set_transform(center)
	draw_circle(Vector2.ZERO,111,BLACK)
	var divisions := 10 if altimeter else 8
	for i in divisions*5:
		var v := Vector2.UP.rotated(i*TAU/(divisions*5))
		_line(v*107,v*(90 if i%5==0 else 99),ink,4 if i%5==0 else 2)
		if i%5 == 0:
			var p := v*77
			_text(p.x,p.y,str(i/5 if i or altimeter else 8),23,ink)
	_text(0,-37,"ALT" if altimeter else "KNOTS",17,ink)
	_text(0,38,"1013" if altimeter else "× 100",14,ink)
	var value := panel.altitude_ft if altimeter else panel.speed_kt
	var angle := value*TAU/(1000 if altimeter else 800)
	var n := Vector2.UP.rotated(angle)
	_line(n*22,n*99,ink,5)
	draw_colored_polygon([n*101, n*69+n.orthogonal()*6, n*69-n.orthogonal()*6],ink)
	draw_rect(Rect2(-51,-17,102,34),Color.BLACK)
	draw_rect(Rect2(-51,-17,102,34),ink,false,1.5)
	_text(0,0,"%05d" % value if altimeter else str(value),24,ink)

func _attitude(center: Vector2) -> void:
	draw_set_transform(center, panel.bank)
	draw_circle(Vector2.ZERO,110,Color("748fae"))
	var cut := acos(clampf(rad_to_deg(panel.pitch)/35.0,-.999,.999))
	var earth := PackedVector2Array()
	for i in 65:
		earth.append(Vector2.DOWN.rotated(lerpf(-cut,cut,i/64.0))*110)
	draw_colored_polygon(earth,Color("734539"))
	for i in range(-8,9):
		var y := (rad_to_deg(panel.pitch)-i*10)*3.14
		if absf(y) < 88:
			var w := 58 if i%2==0 else 31
			_line(Vector2(-w,y),Vector2(w,y),ink)
			if i:
				_text(-w-13,y,str(absi(i*10)),13,ink)
	draw_set_transform(center)
	draw_polyline([Vector2(-94,0),Vector2(-32,0),Vector2(-15,15),Vector2.ZERO,
		Vector2(15,15),Vector2(32,0),Vector2(94,0)], GOLD,5,true)

func _compass(center: Vector2) -> void:
	draw_set_transform(center)
	draw_circle(Vector2.ZERO,110,BLACK)
	for i in 72:
		var v := Vector2.UP.rotated(deg_to_rad(i*5-panel.heading))
		_line(v*107,v*(91 if i%2==0 else 100),ink,2.5)
		if i%6 == 0:
			var p := v*79
			_text(p.x,p.y,"NESW"[i/18] if i%18==0 else str(i/2),19,ink)
	_line(Vector2(0,-40),Vector2(0,42),ink,5)
	_line(Vector2(-32,-12),Vector2(32,-12),ink,5)
	_line(Vector2(-14,28),Vector2(14,28),ink,4)
	draw_colored_polygon([Vector2(-8,-108),Vector2(8,-108),Vector2(0,-87)],GOLD)
