extends Control
## What the game says to the pilot while the HUD is away: in the cockpit everything, and
## without any instruments at least the question before a key throws the sortie away.
var campaign: Node
var text := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func _process(_dt: float) -> void:
	var game: Node = campaign.game
	var reel = game.cinema
	visible = campaign.flying and reel.hint_time > 0 and not game.hud.visible and not campaign.screen.visible \
		and not reel.photo and not reel.replay and (game.show_hud or campaign.asking())
	if visible:
		var now: String = game.settings.hints(reel.hint)
		if now != text:
			text = now
			queue_redraw()


func _draw() -> void:
	var hud: Control = campaign.game.hud
	var wide: float = hud.heavy.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
	var at := Vector2((size.x - wide) * .5, 108)
	draw_rect(Rect2(at + Vector2(-14, -23), Vector2(wide + 28, 34)), Color(0, 0, 0, .6)) # A cockpit may be bright.
	draw_string(hud.heavy, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, hud.GOLD)
