extends Control
## What the game says to the pilot while the HUD is away: always the question before a key throws
## the flight away, and in the cockpit of a campaign sortie everything.
var missions: Node
var text := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func _process(_dt: float) -> void:
	var game: Node = missions.game
	var reel = game.cinema
	var sortie: bool = missions.campaign != null and missions.campaign.flying
	visible = reel.hint_time > 0 and not game.hud.visible and not missions.modal and not reel.photo and not reel.replay \
		and (missions.question.open() or sortie and game.show_hud)
	if visible:
		var now: String = game.settings.hints(reel.hint)
		if now != text:
			text = now
			queue_redraw()


func _draw() -> void:
	var hud: Control = missions.game.hud
	var wide: float = hud.heavy.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
	var at := Vector2((size.x - wide) * .5, 108)
	draw_rect(Rect2(at + Vector2(-14, -23), Vector2(wide + 28, 34)), Color(0, 0, 0, .6)) # A cockpit may be bright.
	draw_string(hud.heavy, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, hud.GOLD)
