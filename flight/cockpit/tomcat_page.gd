extends "res://flight/cockpit/viper_page.gd"
## One of the F-14A's two tubes, which only glow green. The vertical display shows the world
## ahead or the television camera; the taller one below it navigation, the radar or threats.
const Vertical := preload("res://flight/cockpit/tomcat_pages/vertical.gd")
const Horizontal := preload("res://flight/cockpit/tomcat_pages/horizontal.gd")
const Tactical := preload("res://flight/cockpit/tomcat_pages/tactical.gd")
enum { VDI, TV, NAV, TID, ECM }
const NAMES := ["VDI", "TV", "NAV", "TID", "ECM"]
const RINGS := [[VDI, TV], [NAV, TID, ECM]] # What a click leads through on each.
const TALL := Horizontal.HIGH / Look.SIZE

var low := false # The horizontal one.


func _init() -> void:
	titles = NAMES
	map_page = -1 # Neither tube has a moving map.
	pod_page = TV
	engine_page = NAV # The engines have their own tapes.


func _ready() -> void:
	super()
	alarm_frame = Rect2(5, 5, 502, Horizontal.HIGH - 10 if low else 502)
	alarm_tab = Vector2(256, 74 if low else 440)
	_video.modulate = Color(.55, .55, .55) # Symbols have to stand out from one colour.
	if low:
		# Pages are drawn at their true shape and squeezed into a square picture.
		_ink.scale.y = 1 / TALL
		_video.scale.y = 1 / TALL
		_video.position.y = Look.SIZE * (1 - 1 / TALL) * .5


func turn(steps: int) -> void:
	var ring: Array = RINGS[int(low)]
	page = ring[posmod(maxi(ring.find(page), 0) + steps, ring.size())]


func _body(pen: Look.Stroke) -> void:
	match page:
		VDI: Vertical.show(_ink, pen, see)
		TV:
			if low:
				_ink.draw_set_transform(Vector2(0, Look.SIZE * (TALL - 1) * .5))
			Camera.draw(_ink, pen, see, pod)
			_ink.draw_set_transform(Vector2.ZERO)
		NAV: Horizontal.navigation(_ink, pen, see)
		TID: Tactical.show(_ink, pen, see)
		ECM: Horizontal.threats(_ink, pen, see)


func _tabs(_pen: Look.Stroke) -> void:
	pass # The panel DISPLAYS has the buttons.


func _equipment() -> Array:
	return ["F-14A  TOMCAT", "CSDC", "AN/AWG-9", "INS", "DATA LINK", "ECM", "HSD"] if low \
		else ["VDIG", "CADC", "HUD", "VDI", "TCS", "ACLS", "APPROACH PWR"]
