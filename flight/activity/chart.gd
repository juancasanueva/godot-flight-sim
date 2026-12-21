extends Control
## North-up chart in the same local metres as the terrain. Draw and hit-test
## in one 1600 x 900 coordinate system, independent of the window's aspect.
const Bay := preload("res://scenery/bay.gd")
const South := preload("res://scenery/airport/peninsula.jpg")
const Runway := preload("res://flight/runway.gd")
const NYC := preload("res://scenery/nyc/geo.gd")
const Cape := preload("res://scenery/cape/geo.gd")
const Rio := preload("res://scenery/rio/geo.gd")
const Paris := preload("res://scenery/paris/geo.gd")
# SFO already has its own field, route IDs and scoring. Only the chart
# combines it with the satellite airports; don't build a second SFO.
const SFO := {"code":"KSFO", "title":"San Francisco", "strips":Runway.Field.STRIPS}
const AIRPORTS := Runway.Sites.FIELDS + [SFO]
const SFO_ROUTES := [5,6]
const MAP := Rect2(36,102,951,766)
const LAUNCH := Rect2(1022,804,538,62)
const SWITCH := Rect2(1022,30,260,52)
const PAGE_BUTTON := -3
const NW := Vector2(-11000,-5400)
const METERS := 40.0
const GOLD := Color("ffc462")
const TEAL := Color("88dedb")
const WHITE := Color("f2f7fa")
const MUTED := Color("a3b8c5")
const INK := Color("0d1925")
const OFFSETS := [Vector2(7,-36),Vector2(-20,-26),Vector2(4,-37),Vector2(-32,14),
	Vector2(-44,15),Vector2(8,-55),Vector2(-39,-28),Vector2(37,-8),
	Vector2(41,-18),Vector2(44,-10),Vector2(-13,63),Vector2(-54,9),
	Vector2(39,-16),Vector2(37,13),Vector2(39,-12)]
const FLY_BUTTON := -2
var regional_city := false
var paris := false
var rio := false
var cape := false
var bounds := Rect2()
var sites := AIRPORTS
var offsets := OFFSETS
var surface := ColorRect.new()
var selected := 0
var regional := false
var northwest := NW
var metres := METERS
var heading := 0.0
var custom := Vector3.ZERO
var starts: Array[Vector3] = []
var airport_routes: Array[int] = []
var hover := -1
var font := ThemeDB.fallback_font
var bold := FontVariation.new()

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://flight/activity/basemap.gdshader")
	mat.set_shader_parameter("bay",Bay.BAY)
	mat.set_shader_parameter("peninsula",South)
	mat.set_shader_parameter("north_height",Bay.RELIEF)
	mat.set_shader_parameter("south_height",Bay.SOUTH)
	regional_city = get_parent().get("regional_city") == true
	if regional_city:
		sites = get_parent().regional_fields
		paris = get_parent().paris
		rio = get_parent().rio
		cape = get_parent().cape
		bounds = get_parent().flight_bounds
		offsets = [Vector2(-45,30),Vector2(45,0),Vector2(-40,-20),Vector2(-20,-20),
			Vector2(51,19),Vector2(4,-48),Vector2(44,0),Vector2(35,-7),
			Vector2(-44,5),Vector2(-20,40),Vector2(-80,-10),Vector2(17,45),
			Vector2(33,4),Vector2(27,-36),Vector2(-46,-35)]
		if paris:
			offsets = [Vector2(-30,20),Vector2(-15,-38),Vector2(12,48),Vector2(-25,-15),
				Vector2(0,0),Vector2(-10,-40),Vector2(21,8),Vector2(36,20),
				Vector2(-35,0),Vector2(1,48),Vector2(-36,58),Vector2(12,-52),
				Vector2(28,-44),Vector2(-28,-26),Vector2(19,63)]
		if rio:
			offsets = [Vector2(-20,-8),Vector2(12,-35),Vector2(4,36),Vector2(-25,-15),
				Vector2(31,-29),Vector2(0,39),Vector2(-31,-22),Vector2(-14,38),
				Vector2(45,5),Vector2(20,-29),Vector2(-40,31),Vector2(52,12),
				Vector2(-17,-30),Vector2(-22,18),Vector2(-18,-31)]
		if cape:
			offsets = [Vector2(-30,-25),Vector2(-28,15),Vector2(52,12),Vector2(-10,-24),
				Vector2(31,-35),Vector2(-35,-16),Vector2(40,0),Vector2(-36,8),
				Vector2(-44,16),Vector2(-30,34),Vector2(-35,-13),Vector2(32,-10),
				Vector2(29,20),Vector2(36,-31),Vector2(36,31)]
		mat.set_shader_parameter("bay",get_parent().bay.map_texture)
		mat.set_shader_parameter("north_height",get_parent().bay.elevation)
	surface.material = mat
	_page(false)
	surface.show_behind_parent = true
	surface.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(surface)
	resized.connect(layout_map)
	layout_map()
	bold.base_font = font
	bold.variation_embolden = 0.88
	hide()

func _page(airports: bool) -> void:
	regional = airports
	northwest = Vector2(-17500,-4000) if regional else NW
	metres = 52.0 if regional else METERS
	var uv := (northwest + Bay.ORIGIN)/Bay.SPAN
	var extent := MAP.size * metres/Bay.SPAN
	if regional_city:
		metres = maxf(bounds.size.x/MAP.size.x,bounds.size.y/MAP.size.y)
		northwest = bounds.get_center() - MAP.size * metres * .5
		uv = (northwest - bounds.position) / bounds.size
		extent = MAP.size * metres / bounds.size
	surface.material.set_shader_parameter("bounds",Vector4(uv.x,uv.y,extent.x,extent.y))

func _switch_page() -> void:
	_page(not regional)
	if regional_city or selected not in SFO_ROUTES:
		selected = airport_routes[0] if regional else 0
	hover = -1

func open() -> void:
	var game := get_parent()
	selected = game.route
	_page(selected >= game.REGIONAL or (not regional_city and regional and selected in SFO_ROUTES))
	airport_routes.assign(range(game.REGIONAL, game.REGIONAL + game.regional_fields.size()*2))
	if not regional_city:
		airport_routes.append_array(SFO_ROUTES)
	starts.clear()
	for i: int in game.CUSTOM:
		var pos: Vector3 = game.starts[i][0]
		if i in [5,6,9]:
			var plane := preload("res://flight/motion.gd").new()
			var strip := Runway.new()
			if regional_city:
				strip.use_airports(sites)
			strip.start(plane,i!=5)
			pos = plane.position
		if not regional_city and i in [game.LAUNCH,game.RECOVERY]:
			var preview := preload("res://flight/motion.gd").new()
			var deck := preload("res://flight/deck.gd").new(game.deck.enterprise)
			deck.start(preview,i==game.RECOVERY)
			pos = preview.position
		starts.append(pos)
	hover = -1
	show()
	queue_redraw()

func project(point: Vector2) -> Vector2:
	return MAP.position + (point-northwest)/metres

func location(p: Vector3) -> Vector2:
	return project(Vector2(p.x,p.z))

func pin(index: int) -> Vector2:
	return location(starts[index])+offsets[index]

func row(i: int) -> Rect2:
	if regional:
		return Rect2(1022,143+i*48,538,44)
	return Rect2(1022,141+i*32,538,31)

func airport_pin(site: Dictionary) -> Rect2:
	# Keep the pin above every runway, including the north field at Oakland.
	var center := project(site.strips[0][0])
	for strip in site.strips:
		center.y = minf(center.y, minf(project(strip[0]).y, project(strip[1]).y))
	center.y -= 40
	return Rect2(center - Vector2(40,16), Vector2(80,32))

func hit(p: Vector2) -> int:
	var game := get_parent()
	if LAUNCH.has_point(p):
		return FLY_BUTTON
	if SWITCH.has_point(p):
		return PAGE_BUTTON
	if regional:
		for i in sites.size():
			if airport_pin(sites[i]).has_point(p):
				return airport_routes[i*2]
		for i in airport_routes.size():
			if row(i).has_point(p):
				return airport_routes[i]
		return -1
	for i: int in game.CUSTOM:
		if row(i).has_point(p) or p.distance_to(pin(i)) <= 19:
			return i
	return -1

func scale_factor() -> float:
	return minf(size.x/1600,size.y/900)

func offset() -> Vector2:
	return (size-Vector2(1600,900)*scale_factor())/2.0

func handle(event: InputEvent) -> void:
	var game := get_parent()
	if event is InputEventMouse:
		var p: Vector2 = (event.position-offset())/scale_factor()
		hover = hit(p)
		if event is InputEventMouseButton and event.pressed:
			if event.button_index == MOUSE_BUTTON_LEFT:
				if hover == FLY_BUTTON:
					launch()
				elif hover == PAGE_BUTTON:
					_switch_page()
				elif hover >= 0:
					selected = hover
					if event.double_click:
						launch()
				elif MAP.has_point(p) and not regional:
					var world: Vector2 = northwest + (p-MAP.position)*metres
					var inside := bounds.has_point(world) if regional_city else (world.x >= -9400 and world.x <= 20500)
					if inside:
						selected = game.CUSTOM
						custom = Vector3(world.x,game.bay.height_at(world.x,world.y)+(650 if regional_city else 420),world.y)
						var aim := Vector2(3100,900)
						if rio:
							aim = Rio.project(-43.21049,-22.95191)
						elif cape:
							aim = Cape.project(18.403,-33.9574)
						elif regional_city:
							aim = Paris.project(2.29450,48.85826) if paris else NYC.project(-73.9857,40.7484)
						heading = wrapf(rad_to_deg(atan2(aim.x-world.x,world.y-aim.y)),0,360)
			elif selected == game.CUSTOM and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				heading = wrapf(heading + (5 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -5),0,360)
	if event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_ESCAPE,KEY_M: hide()
			KEY_ENTER,KEY_SPACE: launch()
			KEY_TAB:
				if not event.echo:
					_switch_page()
			KEY_UP,KEY_DOWN:
				var step := 1 if event.keycode == KEY_DOWN else -1
				if regional:
					var next := airport_routes.find(selected) + step
					selected = airport_routes[wrapi(next,0,airport_routes.size())]
				else:
					selected = wrapi(selected + step,0,game.CUSTOM)
			KEY_LEFT,KEY_RIGHT:
				if selected == game.CUSTOM:
					heading = wrapf(heading + (5 if event.keycode == KEY_RIGHT else -5),0,360)
				elif not event.echo:
					_switch_page()
			KEY_0,KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9:
				_page(false)
				selected = 9 if event.keycode == KEY_0 else event.keycode-KEY_1
	queue_redraw()

func launch() -> void:
	hide()
	var game := get_parent()
	game.start(selected,game.FLYING)

func label(p: Vector2, title: String, px := 18, color := WHITE, heavy := false, centered := false) -> void:
	var face: Font = bold if heavy else font
	if centered:
		p.x -= face.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x*0.5
	draw_string(face,p+Vector2(0,1),title,HORIZONTAL_ALIGNMENT_LEFT,-1,px,Color(0,0,0,0.42))
	draw_string(face,p,title,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func layout_map() -> void:
	surface.position = offset()+MAP.position*scale_factor()
	surface.size = MAP.size*scale_factor()
	queue_redraw()

func backdrop() -> void:
	for i in range(-4 if regional_city else -2,8 if regional else 6):
		var c := project(Vector2(i,i)*5000)
		if c.x > MAP.position.x and c.x < MAP.end.x:
			draw_line(Vector2(c.x,102),Vector2(c.x,868),Color(1,1,1,0.095))
		if c.y > 102 and c.y < 868:
			draw_line(Vector2(36,c.y),Vector2(987,c.y),Color(1,1,1,0.095))
	if regional_city:
		var labels := {"BRONX":Vector2(-73.855,40.876), "NEW JERSEY":Vector2(-74.16,40.805),
			"QUEENS":Vector2(-73.81,40.734), "BROOKLYN":Vector2(-73.941,40.645),
			"STATEN ISLAND":Vector2(-74.14,40.58), "MANHATTAN":Vector2(-73.995,40.777)}
		if paris:
			labels = {"VERSAILLES":Vector2(2.13,48.783), "NANTERRE":Vector2(2.15,48.92),
				"SAINT-DENIS":Vector2(2.35,48.959), "CRÉTEIL":Vector2(2.46,48.767),
				"VINCENNES":Vector2(2.48,48.843), "MASSY":Vector2(2.27,48.72)}
		if rio:
			labels = {"DUQUE DE CAXIAS":Vector2(-43.31,-22.766), "SÃO GONÇALO":Vector2(-43.047,-22.819),
				"TIJUCA":Vector2(-43.277,-22.922), "NITERÓI":Vector2(-43.076,-22.896),
				"BARRA":Vector2(-43.387,-23.058), "ATLANTIC OCEAN":Vector2(-43.171,-23.068)}
		if cape:
			labels = {"TABLE BAY":Vector2(18.447,-33.823), "ATLANTIC OCEAN":Vector2(18.345,-34.0),
				"BELLVILLE":Vector2(18.63,-33.895), "DURBANVILLE":Vector2(18.65,-33.831),
				"KHAYELITSHA":Vector2(18.67,-34.049), "FALSE BAY":Vector2(18.59,-34.126)}
		for title in labels:
			var ll: Vector2 = labels[title]
			var projection := Cape if cape else (Rio if rio else (Paris if paris else NYC))
			var point: Vector2 = projection.project(ll.x,ll.y)
			label(project(point), title, 15, WHITE, true, true)
		_compass()
		return
	var edge := project(Vector2(26500 if regional else 20500,0)).x
	draw_rect(Rect2(edge,102,987-edge,766),Color(0.04,0.08,0.15,0.6))
	draw_rect(Rect2(36,102,project(Vector2(-9400,0)).x-36,766),Color(0.04,0.08,0.15,0.6))
	draw_rect(MAP,Color(0.6,0.8,0.94,0.3),false,1)
	label(Vector2(90,158),"M A R I N",16,WHITE,true)
	label(Vector2(117,628),"P A C I F I C",15,MUTED,true)
	if regional:
		label(project(Vector2(2500,5300)),"SAN FRANCISCO",17,WHITE,true,true)
		label(project(Vector2(15600,17200)),"S F    B A Y",15,WHITE,true,true)
	else:
		label(Vector2(284,359),"SAN FRANCISCO",17,WHITE,true)
		label(Vector2(679,377),"OAKLAND",15,WHITE,true)
		label(Vector2(647,594),"S F    B A Y",15,WHITE,true)
		label(Vector2(368,793),"SFO",18,WHITE,true)
	_compass()

func _compass() -> void:
	draw_colored_polygon([Vector2(937,143),Vector2(929,169),Vector2(937,164),Vector2(945,169)],WHITE)
	label(Vector2(937,135),"N",14,WHITE,true,true)
	draw_line(Vector2(79,822),Vector2(79+5000/metres,822),WHITE,3)
	label(Vector2(79,811),"5 km",15)
	if rio or cape:
		label(Vector2(510,835), "Contains modified Copernicus Sentinel data 2026    /    © OpenStreetMap contributors", 13, MUTED, true, true)
		label(Vector2(510,855), "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016) • CC BY 4.0", 12, MUTED, false, true)
	elif regional_city:
		label(Vector2(540,842),("IGN" if paris else "USGS") + "    /    © OpenStreetMap contributors",13,MUTED,true)
	else:
		label(Vector2(410 if regional else 737,842),"USGS    /    USDA     •     AERIAL",13,MUTED,true)

func airports() -> void:
	for i in sites.size():
		var site: Dictionary = sites[i]
		var index := airport_routes[i*2]
		var active := selected in [index,index+1]
		var box := airport_pin(site)
		var tint := GOLD if active else TEAL
		for strip in site.strips:
			draw_line(project(strip[0]),project(strip[1]),tint,3,true)
		draw_line(box.get_center(),project(site.strips[0][0]),tint,1.5,true)
		draw_rect(box,INK)
		draw_rect(box,tint,false,2)
		label(box.get_center()+Vector2(0,6),site.code,17,tint,true,true)
		for j in 2:
			var chosen := selected == index+j
			var slot := row(i*2+j)
			var end := Runway.departure_end(site) if j == 0 else 0
			var runway: String = Runway.Field.Surface.SFO_ENDS[0][0] if site == SFO else site.strips[0][3+end]
			var kind := "DEPART" if j == 0 else "APPROACH"
			draw_rect(slot,Color("2a3945") if chosen or hover == index+j else Color("172838"))
			var base := slot.position + Vector2(16,29)
			label(base,site.code,17,GOLD if chosen else TEAL,true)
			label(base + Vector2(88,0),site.title,20,GOLD if chosen else WHITE,chosen)
			label(base + Vector2(325,0),kind + "   /   " + runway,16,GOLD if chosen else MUTED,true)

func routes() -> void:
	var game := get_parent()
	var origin := location(custom if selected == game.CUSTOM else starts[selected])
	if not regional_city and selected == game.RECOVERY:
		draw_dashed_line(origin,location(starts[game.LAUNCH]),GOLD,2,5,true)
	if selected in [10,11]:
		var last := origin
		for point in game.book.tours[selected-10]:
			var target := location(point)
			draw_line(last,target,TEAL,3,true)
			draw_circle(target,6,INK)
			draw_circle(target,4,TEAL)
			last = target
	if selected == game.CUSTOM:
		var d := Vector2.UP.rotated(deg_to_rad(heading))
		var tip := origin+d*50
		draw_line(origin,tip,GOLD,3,true)
		draw_colored_polygon([tip+d*7,tip-d*8+d.orthogonal()*6,tip-d*8-d.orthogonal()*6],GOLD)
	for i: int in game.CUSTOM:
		var here := pin(i)
		var base := location(starts[i])
		var col := GOLD if i == selected else (TEAL if hover == i or i > 8 else WHITE)
		draw_line(base,here,col,1.5,true)
		draw_circle(base,3,col)
		draw_circle(here,17,INK)
		draw_circle(here,15,col,i == selected,-1 if i == selected else 2,true)
		label(here+Vector2.DOWN*5,"%02d"%(i+1),14,INK if selected == i else col,true,true)
	draw_arc(origin,10,0,TAU,32,GOLD,2,true)
	draw_circle(origin,4,GOLD)

func fighter(position_on_map: Vector2, course: float) -> void:
	if not MAP.has_point(position_on_map):
		return
	var zoom := Vector2.ONE * scale_factor()
	draw_set_transform(offset() + position_on_map * zoom, course, zoom)
	# Swept wings, stabilizers and a pointed nose, oriented north at zero yaw.
	var outline := PackedVector2Array([
		Vector2(0,-21), Vector2(2.6,-13), Vector2(3.2,-6),
		Vector2(16,3), Vector2(16,6), Vector2(3.5,4), Vector2(3,10),
		Vector2(8,14), Vector2(8,16), Vector2(2,15), Vector2(1.5,17),
		Vector2(-1.5,17), Vector2(-2,15), Vector2(-8,16), Vector2(-8,14),
		Vector2(-3,10), Vector2(-3.5,4), Vector2(-16,6), Vector2(-16,3),
		Vector2(-3.2,-6), Vector2(-2.6,-13), Vector2(0,-21)])
	draw_polyline(outline,INK,5,true)
	draw_colored_polygon(outline,Color("53ddff"))
	draw_polyline(outline,WHITE,1.3,true)
	draw_colored_polygon([Vector2(0,-13),Vector2(1.6,-7),Vector2(0,-3),Vector2(-1.6,-7)],INK)
	draw_line(Vector2(0,1),Vector2(0,13),WHITE,1.5,true)
	draw_set_transform(offset(),0,zoom)

func _draw() -> void:
	if not visible:
		return
	var game := get_parent()
	var area := surface.get_rect()
	draw_rect(Rect2(0,0,size.x,area.position.y),INK)
	draw_rect(Rect2(0,area.end.y,size.x,size.y-area.end.y),INK)
	draw_rect(Rect2(0,area.position.y,area.position.x,area.size.y),INK)
	draw_rect(Rect2(area.end.x,area.position.y,size.x-area.end.x,area.size.y),INK)
	draw_set_transform(offset(),0,Vector2.ONE*scale_factor())
	for i in 3:
		draw_line(Vector2(40+12*i,68),Vector2(54+12*i,40),GOLD,7,true)
	label(Vector2(103,67),"Flight map",34,WHITE,true)
	var hint := "SELECT AN AIRPORT OR APPROACH" if regional else "SELECT A ROUTE OR CLICK THE MAP"
	var city := "PARIS" if paris else ("NEW YORK" if regional_city else "SAN FRANCISCO BAY")
	if rio:
		city = "RIO DE JANEIRO"
	elif cape:
		city = "CAPE TOWN"
	label(Vector2(320,64),city + "     /     " + hint,16,MUTED,true)
	draw_rect(SWITCH,Color("355468") if hover == PAGE_BUTTON else Color("203447"))
	label(SWITCH.get_center()+Vector2(0,6),"Tab   /   Routes" if regional else "Tab   /   Airports",19,TEAL,true,true)
	label(Vector2(1414,63),game.settings.hints("M   /   ESC    Close"),17,TEAL,true)
	backdrop()
	label(Vector2(1024,126),"AIRPORTS" if regional else "DEPARTURES",16,GOLD,true)
	label(Vector2(1347,126),"↑  ↓    Select       Enter    Fly",16,MUTED)
	if regional:
		airports()
	else:
		routes()
		departures()
	fighter(location(game.plane.position),-game.plane.yaw)
	footer()

func departures() -> void:
	var game := get_parent()
	var book = game.book
	for i: int in game.CUSTOM:
		var box := row(i)
		var chosen: bool = selected == i
		var col := GOLD if chosen else (TEAL if i > 8 else MUTED)
		if chosen or i == hover:
			draw_rect(box,Color("2a3945") if chosen else Color("1c3041"))
		if chosen:
			draw_rect(Rect2(box.position,Vector2(4,box.size.y)),GOLD)
		var baseline := box.position+Vector2(16,23)
		label(baseline,"%02d"%(i+1),15,col,true)
		label(baseline+Vector2(52,0),game.starts[i][2],19,GOLD if chosen else WHITE,chosen)
		var kind := "TOUR" if i >= 10 else ("LANDING" if i in [6,9] else "FREE FLIGHT")
		if regional_city and i >= game.LAUNCH:
			kind = "FREE FLIGHT"
		elif i == game.RANGE:
			kind = "WEAPONS TRAINING"
		elif i >= game.LAUNCH:
			kind = "CATAPULT" if i == game.LAUNCH else "ARRESTED"
		var tag: String = {6:"Arrival",9:"Dusk",10:"Strait",11:"Peninsula"}.get(i,"")
		if book.best.has(tag):
			kind = ("BEST   %.1f s" if i >= 10 else "BEST   %d pts") % book.best[tag]
		label(baseline+Vector2(386,0),kind,14,col,true)

func footer() -> void:
	var game := get_parent()
	var book = game.book
	draw_line(Vector2(1022,632),Vector2(1560,632),Color("3c5060"))
	label(Vector2(1023,662),"CURRENT FLIGHT",15,TEAL,true)
	var stats := "%.1f km    /    %02d:%02d    /    %d kt peak    /    %d ft high"
	label(Vector2(1023,694),stats % [book.distance/1000,int(book.seconds/60),int(book.seconds)%60,book.peak*1.94384,book.highest*3.28084],19,WHITE,true)
	label(Vector2(1023,738),"COMPLETED ACTIVITIES",15,TEAL,true)
	label(Vector2(1023,769),"%d flights    /    %.1f km    /    %d kt best" % [book.flights,book.total_m/1000,book.fastest*1.94384],18)
	draw_rect(LAUNCH,Color("ffe1a1") if hover == FLY_BUTTON else GOLD)
	var name_text: String = game.start_name(selected)
	if selected == game.CUSTOM:
		name_text = "Custom    %03d°    •    ←  →  Heading" % heading
	label(Vector2(1045,844),"Fly    /    "+name_text,22,INK,true)
	label(Vector2(1502,844),"→",25,INK,true)
