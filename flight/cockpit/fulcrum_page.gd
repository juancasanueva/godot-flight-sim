extends "res://flight/cockpit/flanker_page.gd"
## A screen of the MiG-29. Neither has keys around it, so a click goes to its next page.
const Sight := preload("res://flight/cockpit/fulcrum_sight.gd")
const Systems := preload("res://flight/cockpit/fulcrum_systems.gd")
const NONE := -1 # Page of a layer that this screen does not have.


func _self_test(pen: Look.Stroke) -> void:
	if awake < .35:
		return
	if awake < .7:
		_ink.draw_rect(Rect2(Vector2.ZERO, area), Color(.35, .8, .55))
		return
	var lines := _equipment()
	var tall := area.y / (lines.size() + 1.4)
	for i in lines.size():
		var since := awake - .8 - i * .22
		if since < 0:
			break
		say(pen, Vector2(area.x * .08, tall * (i + 1.2)), lines[i], tall * .52, Look.GREEN)
		if since > .18 and i:
			say(pen, Vector2(area.x * .92, tall * (i + 1.2)), "ГОДЕН", tall * .52, Look.GREEN, 1)
