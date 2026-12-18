extends Control
## A world-projected reference, not a cursor. The camera can lag behind a turn.
var aim: Vector2
var ammo := 0
var available := true
var tally := ""
var hit := false
var color := Color("b0f6e1")
const SHADOW := Color(.018,.056,.075,.82)
const GOLD := Color("ffd188")

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func update_sight(game: Node, cannon: Node) -> void:
	var gun = cannon.rounds
	ammo = gun.ammo
	available = cannon.fitted()
	tally = ""
	if cannon.training.visible:
		tally = "RANGE   %02d / %02d" % [cannon.training.score(gun.elapsed), cannon.training.total()]
	hit = not gun.hits.is_empty() and gun.elapsed - gun.hits.back().time < .16
	var camera: Camera3D = game.camera
	var point: Vector3 = game.jet.transform * (gun.muzzle + Vector3(0,-4,-900))
	aim = Vector2(-100,-100) if camera.is_position_behind(point) else camera.unproject_position(point)
	queue_redraw()

func _draw() -> void:
	var scale_ui := clampf(size.y / 900, .85, 1.65)
	draw_set_transform(Vector2(32,32)*scale_ui, 0, Vector2.ONE*scale_ui)
	var label := "GUN    %04d" % ammo if available else "NO PODS"
	var ink := color if available and ammo else GOLD
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(0,0,131,34 if not tally else 62),SHADOW)
	draw_rect(Rect2(0,0,3,34 if not tally else 62),ink)
	draw_string(font, Vector2(15,23), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
	if tally:
		draw_string(font, Vector2(15,50), tally, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, GOLD)
	if not available or ammo == 0:
		return
	draw_set_transform(aim, 0, Vector2.ONE * scale_ui)
	for outline in [true,false]:
		var pen := SHADOW if outline else (GOLD if hit else color)
		var width := 3.5 if outline else 1.6
		draw_circle(Vector2.ZERO, width, pen)
		for i in 4:
			var a := PI*.5*i
			draw_arc(Vector2.ZERO, 15, a+.18, a+PI/2-.18, 12, pen, width, true)
			var radial := Vector2.from_angle(a)
			draw_line(radial*12,radial*21,pen,width,true)
			if hit:
				var diag := radial.rotated(PI/4)
				draw_line(diag*21,diag*28,pen,width,true)
