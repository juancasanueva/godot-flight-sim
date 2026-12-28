extends Control

const Title := preload("res://flight/title.gd")
const GOLD := Color("ffbf52")
const CLOUD := Color("eef4f7")
const INK := Color("101b26")
var font := ThemeDB.fallback_font
var heavy := FontVariation.new()
var city_rect := Rect2(58,80,198,44)
var fly_rect := Rect2()
var hangar_rect := Rect2()
var missions_rect := Rect2()
var controls_rect := Rect2()
var settings_rect := Rect2()
var fade := GradientTexture2D.new()

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	heavy.base_font = font
	heavy.variation_embolden = 0.9
	fade.fill_from = Vector2(0,0)
	fade.fill_to = Vector2(0,1)
	fade.gradient = Gradient.new()
	fade.gradient.colors = PackedColorArray([Color(0.01,0.03,0.06,0),Color(0.01,0.03,0.06,0.86)])

func label_at(p: Vector2, text: String, px := 18, color := CLOUD, bold := false, center := false) -> void:
	if text.contains(" "):
		text = get_parent().settings.hints(text)
	var face: Font = heavy if bold else font
	if center:
		p.x -= face.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x * 0.5
	draw_string(face,p+Vector2(1,2),text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,Color(0,0,0,0.24))
	draw_string(face,p,text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func deck_prompt(game: Node) -> String:
	var deck = game.deck
	if deck.restrained:
		return "CATAPULT    /    Hold W to launch"
	if deck.launching:
		return "CATAPULT    /    Launching"
	if deck.landed or deck.arresting:
		var action := "Hold W to relaunch" if deck.landed else "Arresting"
		return "WIRE %d    /    %s" % [deck.wire+1,action]
	var p: Vector3 = game.plane.position - deck.CENTER
	if deck.nearby(game.plane.position) and p.z > deck.AIM and cos(game.plane.yaw-deck.angle) > .9:
		var offset: float = p.x-deck.lane(p.z)
		if deck.assist:
			return "CARRIER ASSIST    /    Steer to cancel"
		if absf(offset) <= 20 and cos(game.plane.yaw-deck.angle) >= .995:
			return "CARRIER    /    Hold S for assisted landing"
		if absf(offset) < 280:
			return "LINE UP    /    %d m %s of center" % [roundi(absf(offset)), "right" if offset > 0 else "left"]
	return ""

func _draw() -> void:
	var game := get_parent()
	var plane = game.plane
	var x := size.x * 0.5
	var y := size.y
	var pad := 58.0
	var mode = game.cinema
	if game.bay.stream:
		label_at(Vector2(x,y-10),"Mapzen  •  USGS imagery  •  OpenFreeMap © OpenMapTiles  •  Data from OpenStreetMap",12,CLOUD,false,true)
	if mode.photo or mode.replay or (mode.tracking and game.state == game.FLYING):
		if mode.hint_time > 0:
			label_at(Vector2(x,65),mode.hint,18,GOLD,true,true)
		var title := "FLYBY     /     Shift + G   Next shot      G   Exit"
		draw_texture_rect(fade,Rect2(0,y-135,size.x,135),false,Color(1,1,1,0.74))
		if game.formation.shot >= 0:
			title = game.formation.title()
		if mode.station:
			title = "SPOTTER   %d / 2     •     X   Next / exit" % mode.station
		if mode.photo:
			var style := "DRONE    /    W A S D   Move    Q E   Height    Tab   Orbit" if mode.drone else "PHOTO    /    Tab   Drone"
			title = style + "    •    %d mm    RMB   Drag    J   Save %d×    P   Exit" % [roundi(mode.lens),mode.capture_scale]
			var sky = game.weather
			var stamp := "%02d:%02d" % [int(sky.hour),int(sky.hour*60)%60]
			var climate: String = ["Fair","Rain","Storm"][sky.condition]
			label_at(Vector2(x,y-72),stamp+"    [ ]   Time      "+climate+"    B   Weather",17,GOLD,true,true)
		elif mode.replay:
			var bar: Rect2 = mode.timeline(size)
			draw_rect(bar,Color(1,1,1,0.34))
			bar.size.x *= mode.play_time / mode.duration()
			draw_rect(bar,GOLD)
			draw_circle(Vector2(bar.end.x,bar.get_center().y),7,CLOUD)
			if game.cannon.rounds.count:
				label_at(Vector2(x,y-108),"G    /    Round   •   Impact   •   Director",16,GOLD,true,true)
			var action := "Play" if mode.paused else "Pause"
			var label := "HIGHLIGHTS" if mode.edit else "REPLAY"
			title = label + "    %.1f / %.1f s    •    ← →   Seek     ↑ ↓   %.2f×     Enter   %s     J   Export     L   Exit" % [mode.play_time,mode.duration(),mode.rate,action]
		label_at(Vector2(x,y-38),title,17,CLOUD,true,true)
		return
	if mode.hint_time > 0:
		var hint_y := y - 150 if mode.hint in game.cannon.WEAPON_NOTICES or game.cannon.missile_range > 0 else 108.0
		label_at(Vector2(x,hint_y),mode.hint,18,GOLD,true,true)
	var cruising: bool = game.state == game.FLYING
	var fighting: bool = game.cannon.combat.visible # Speed, height and course are on the combat HUD.
	draw_texture_rect(fade,Rect2(0,y-310,size.x,310),false,Color(1,1,1,0.49 if cruising else 0.89))
	if not fighting:
		draw_set_transform(Vector2(size.x,180),PI)
		draw_texture_rect(fade,Rect2(0,0,size.x,180),false,Color(1,1,1,0.32))
		draw_set_transform(Vector2.ZERO)
	if cruising and not fighting:
		var course := wrapf(-rad_to_deg(plane.yaw),0,360)
		for tick in range(int(course)-28,int(course)+29):
			if tick % 5 == 0:
				var pos := Vector2(x + (tick-course)*9, 38)
				draw_line(pos,pos+Vector2.DOWN*(11 if tick%10==0 else 6),CLOUD,2)
				if tick%10==0:
					label_at(pos+Vector2(0,32),"%03d" % wrapi(tick,0,360),14,CLOUD,false,true)
		draw_colored_polygon([Vector2(x-6,23),Vector2(x+6,23),Vector2(x,33)],GOLD)
		label_at(Vector2(pad,y-102),"AIRSPEED    /    KT",15,GOLD,true)
		label_at(Vector2(pad,y-50),"%03d" % roundi(plane.indicated * 1.94384),46,CLOUD,true)
		label_at(Vector2(size.x-214,y-102),"ALTITUDE    /    FT",15,GOLD,true)
		label_at(Vector2(size.x-214,y-50),str(roundi(plane.position.y * 3.28084)),46,CLOUD,true)
		if plane.aero:
			label_at(Vector2(pad+124,y-72),"M  %.2f" % plane.aero.mach,16,CLOUD,true)
			label_at(Vector2(pad+124,y-51),"G  %.1f" % plane.aero.load,16,GOLD if plane.aero.load > .9 * plane.aero.jet.g else CLOUD,true)
		draw_rect(Rect2(pad,y-34,144,4),Color(1,1,1,0.35))
		draw_rect(Rect2(pad,y-34,144*plane.throttle,4),GOLD)
	if cruising:
		var book = game.book
		if book.finished:
			label_at(Vector2(x,137),book.result,20,GOLD,true,true)
		elif not book.points().is_empty():
			var target: Vector3 = book.points()[book.gate] - plane.position
			var heading := wrapf(rad_to_deg(atan2(target.x,-target.z)),0,360)
			var line := "GATE  %02d / %02d      •      %03d°      %.2f km      •      %.1f s"
			label_at(Vector2(x,134),line % [book.gate+1,book.points().size(),heading,target.length()/1000,book.seconds],18,GOLD,true,true)
		var guidance := "" if game.regional_city else deck_prompt(game)
		if guidance:
			label_at(Vector2(x,y-112),guidance,18,GOLD,true,true)
		elif game.runway.rolling:
			var prompt := "W   Accelerate      ↓   Lift off"
			if game.runway.landed:
				prompt = "LANDED    /    S   Brake" if plane.speed > 0 else "LANDED    /    W   Go again"
			if game.runway.code != "SFO":
				prompt = game.runway.code + "    /    " + prompt
			label_at(Vector2(x,y-112),prompt,18,GOLD,true,true)
		elif game.runway.arrival and plane.position.y < 240:
			var help := "Hold S   Assisted landing" if not game.runway.assist else "LANDING ASSIST    /    Steer to cancel"
			if game.route >= game.REGIONAL:
				help = game.runway.code + "    /    " + help
			label_at(Vector2(x,y-112),help,18,GOLD,true,true)
			var knots := roundi(game.runway.crosswind(game.presentation.wind)*1.94384)
			if knots != 0:
				var cue := "CROSSWIND    %d KT FROM %s" % [absi(knots), "LEFT" if knots > 0 else "RIGHT"]
				label_at(Vector2(x,y-84),cue,15,CLOUD,true,true)
		elif not game.regional_city and game.route == game.RANGE and game.missions.id < 0:
			if game.cannon.rounds.elapsed < 4.0:
				var guns := "Space / left mouse   Fire    •    T   Next target" if game.cannon.armed else "Z   Cycle weapons"
				label_at(Vector2(x,y-112),"SF BAY RANGE    /    %s    •    R   Reset" % guns,17,GOLD,true,true)
		elif game.clearance < 65:
			label_at(Vector2(x,y-112),"LOW ALTITUDE",18,GOLD,true,true)
		if game.missions.id >= 0 and game.clock < 6:
			label_at(Vector2(x,y-48),game.settings.hints("Shift + M   Missions      R   Retry      Esc   Pause"),17,CLOUD,false,true)
		elif game.clock < 10:
			label_at(Vector2(x,y-48),"F1   Controls     M   Map     I   Cockpit     G   Flyby     Z   Weapons     L   Replay     P   Photo     Esc   Pause",17,CLOUD,false,true)
		return

	for i in 3:
		var a := Vector2(pad+i*12,60)
		draw_line(a,a+Vector2(12,-22),GOLD,7,true)
	label_at(Vector2(pad+52,60),Title.TEXT,23,CLOUD,true)
	var city_hover := city_rect.has_point(get_local_mouse_position())
	draw_rect(city_rect, INK if city_hover else Color("101b26bf"))
	draw_rect(city_rect, GOLD if city_hover else Color(1,1,1,0.35), false, 1)
	label_at(city_rect.get_center()+Vector2(0,7),"←   Change city",18,GOLD if city_hover else CLOUD,true,true)
	var airframe: String = game.effects.trim.aircraft_label
	var activity: String = "FREE FLIGHT" if game.missions.id < 0 else "TRAINING"
	if game.missions.id == game.missions.Board.WAR:
		activity = "CAMPAIGN"
	elif game.missions.id == game.missions.Board.DUEL:
		activity = "DOGFIGHT"
	label_at(Vector2(size.x-pad-235,58),airframe + "    /    " + activity,17,CLOUD,true)
	if game.state == game.READY:
		label_at(Vector2(size.x-pad-210,86),"Shift + F2    Benchmark",16,CLOUD)
	var contact := "Water impact" if game.state == game.CRASH and game.impact.water else "Ground contact"
	if game.ejection.active:
		contact = game.ejection.title(game.sortie_time())
	var titles := [game.start_name(game.route),"","Flight paused",contact,"Flight area limit"]
	var city := "PARIS" if game.paris else ("NEW YORK" if game.nyc else "SAN FRANCISCO")
	if game.rio:
		city = "RIO DE JANEIRO"
	elif game.cape:
		city = "CAPE TOWN"
	var location := city + "    /    " + ("CUSTOM" if game.route == game.CUSTOM else "%02d   —   %02d" % [game.route+1,game.CUSTOM])
	if game.route >= game.REGIONAL:
		location = game.start_name(game.route).to_upper()
	elif game.missions.id >= 0:
		location = game.missions.board.TITLES[game.missions.id].to_upper()
	label_at(Vector2(pad,y-155),location,17,GOLD,true)
	label_at(Vector2(pad-3,y-78),titles[game.state],60,CLOUD,true)
	var shortcuts := "M   Flight map      0   Dusk landing      O   Tours      I   Cockpit      U   Light"
	if size.x < 1400:
		shortcuts = "M   Map      O   Tours      I   Cockpit" if size.x > 1080 else ""
	label_at(Vector2(pad,y-35),game.settings.hints(shortcuts),17)
	fly_rect = Rect2(size.x-pad-222,y-139,222,64)
	draw_rect(fly_rect,Color.WHITE if fly_rect.has_point(get_local_mouse_position()) else GOLD)
	var verb := "FLY" if game.state == game.READY else ("RESUME" if game.state == game.PAUSED else "RETRY")
	label_at(fly_rect.position+Vector2(22,41),verb,21,INK,true)
	draw_rect(Rect2(fly_rect.position+Vector2(128,17),Vector2(74,30)),INK,false,1.5)
	label_at(fly_rect.position+Vector2(165,38),"SPACE",14,INK,true,true)

	missions_rect = Rect2(fly_rect.position - Vector2(235,0),fly_rect.size)
	var hot := missions_rect.has_point(get_local_mouse_position())
	draw_rect(missions_rect, INK if hot else Color("101b26bf"))
	draw_rect(missions_rect, GOLD, false, 1.5)
	var shortcut := "Shift + M" if KEY_F3 in game.settings.keys else "F3"
	label_at(missions_rect.get_center()+Vector2(0,7),game.settings.hints(shortcut+"    Missions"),19,GOLD,true,true)

	controls_rect = Rect2(size.x-pad-222,y-65,222,44)
	var hover := controls_rect.has_point(get_local_mouse_position())
	draw_rect(controls_rect, INK if hover else Color(0.06,0.11,0.15,0.6))
	draw_rect(controls_rect, GOLD if hover else Color(1,1,1,0.35), false, 1)
	label_at(controls_rect.position+Vector2(111,29),"F1     Controls",18,GOLD if hover else CLOUD,true,true)

	settings_rect = Rect2(controls_rect.position-Vector2(235,0),controls_rect.size)
	hover = settings_rect.has_point(get_local_mouse_position())
	draw_rect(settings_rect, INK if hover else Color(0.06,0.11,0.15,0.6))
	draw_rect(settings_rect, GOLD if hover else Color(1,1,1,0.35), false, 1)
	label_at(settings_rect.position+Vector2(111,29),"F2     Settings",18,GOLD if hover else CLOUD,true,true)

	hangar_rect = Rect2(settings_rect.position-Vector2(235,0),controls_rect.size)
	hover = hangar_rect.has_point(get_local_mouse_position())
	draw_rect(hangar_rect, INK if hover else Color(0.06,0.11,0.15,0.6))
	draw_rect(hangar_rect, GOLD if hover else Color(1,1,1,0.35), false, 1)
	label_at(hangar_rect.position+Vector2(111,29),"Tab     Hangar",18,GOLD if hover else CLOUD,true,true)
