extends SceneTree
## Every line of the F1 guide ends before the next column begins, 334 pixels further on.
const Guide := preload("res://flight/controls.gd")


func _initialize() -> void:
	var failed := false
	for rows in [Guide.FLIGHT, Guide.VIEWS, Guide.CINEMA, Guide.REPLAY, Guide.WORLD, Guide.DISPLAY, Guide.MAP, Guide.PAD]:
		for row in rows:
			var width := ThemeDB.fallback_font.get_string_size(row[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			if width > 326:
				failed = true
				push_error("Too wide, %.0f px: %s" % [width, row[1]])
	print("GUIDE WIDTH: ", "FAILED" if failed else "OK")
	quit(int(failed))
