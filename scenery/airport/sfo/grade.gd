extends SceneTree
## Offline, idempotent extension of the existing four-metre SFO platform.
## Only raise low dry pixels under pavement; preserve the shoreline and blue mask.

const Ground := preload("res://scenery/airport/airfield_ground.gd")
const SOUTH := "res://scenery/airport/south.png"


func _initialize() -> void:
	var dem := Image.load_from_file(ProjectSettings.globalize_path(SOUTH))
	var chart := Image.load_from_file(ProjectSettings.globalize_path("res://scenery/airport/sfo/airside.png"))
	var first := Ground.FIRST + Vector2.DOWN * 1280 * Ground.PIXEL
	var origin := Vector2(6400, 19968)
	var extent := Vector2(chart.get_size())
	# Average coverage in small blocks, then protect all four corners of
	# each touched DEM quad, including the adjoining sliver of taxiway.
	chart.resize(chart.get_width() / 8, chart.get_height() / 8, Image.INTERPOLATE_LANCZOS)
	# The chart does not paint the interiors of the eight hangars.
	# Include the slab and its corners from the 800-unit tracing.
	for uv in [Vector2(158,202), Vector2(208,183), Vector2(265,166), Vector2(143,256),
			Vector2(177,403), Vector2(396,344), Vector2(164,368), Vector2(170,229)]:
		var center: Vector2 = Vector2(6035.21, 18998.73) + uv * 7.2457
		var cell := Vector2i((center - origin) / 8.0)
		chart.fill_rect(Rect2i(cell - Vector2i(12, 12), Vector2i(25, 25)), Color.WHITE)
	var count := 0
	for y in chart.get_height():
		for x in chart.get_width():
			if chart.get_pixel(x, y).a < .05:
				continue
			var p := origin + (Vector2(x, y) + Vector2.ONE * .5) * extent / Vector2(chart.get_size())
			var grid := (p - first) / Ground.PIXEL
			for j in range(floori(grid.y - .2), ceili(grid.y + .2) + 1):
				for i in range(floori(grid.x - .2), ceili(grid.x + .2) + 1):
					var c := dem.get_pixel(i, j)
					if c.r8 == 1 and c.g8 > 0 and c.g8 < 64:
						dem.set_pixel(i, j, Color8(1, 64, c.b8))
						count += 1
	print("SFO platform: ", count, " dry samples raised")
	quit(dem.save_png(SOUTH) if count else OK)
