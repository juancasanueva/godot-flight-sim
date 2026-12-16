extends SceneTree
## Rasterize DataSF street centerlines in the same Mercator frame as buildings.
## One pixel = 4 m. The outer falloff stands in for bounced street lighting.

const PIXEL := 30.19036
const ORIGIN := Vector2(0.293824, 0.508361092) * 1280 * PIXEL
const CORNER := Vector2(-5000, -1800)
const SIZE := 4096
var atlas := Image.create_empty(SIZE, SIZE, false, Image.FORMAT_L8)

func project(coord: String) -> Vector2:
	var ll := coord.split(" ", false)
	var u := (ll[0].to_float() + 180.0) / 360.0
	var v := 0.5 - asinh(tan(deg_to_rad(ll[1].to_float()))) / TAU
	var p := Vector2(u * 4096 - 653, v * 4096 - 1580)
	return (p * 256 * PIXEL - ORIGIN - CORNER) / 4.0 - Vector2.ONE * 0.5

func paint(p: Vector2, gain: float) -> void:
	var pixel := Vector2i(p.round())
	if pixel.x < 4 or pixel.y < 4 or pixel.x >= SIZE-4 or pixel.y >= SIZE-4:
		return
	for y in range(pixel.y - 3, pixel.y + 4):
		for x in range(pixel.x - 3, pixel.x + 4):
			var r2 := p.distance_squared_to(Vector2(x,y))
			var amount := gain * (0.32 * exp(-0.31*r2) + 0.68 * exp(-1.9*r2))
			if amount > atlas.get_pixel(x,y).r:
				atlas.set_pixel(x,y,Color(amount,amount,amount))

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var source := FileAccess.open(args[0], FileAccess.READ)
	var header := source.get_csv_line()
	var count := 0
	var layers := {"STREETS":0.83, "FREEWAYS":1.0, "STREETS_TI":0.65,
		"STREETS_YBI":0.68, "PRIVATE":0.5, "PARKS_NPS_PRESIDIO":0.52}
	while not source.eof_reached():
		var row := source.get_csv_line()
		if row.size() != header.size() or row[header.find("active")] != "true":
			continue
		var layer := row[header.find("layer")]
		if not layers.has(layer):
			continue
		var line := row[header.find("line")].trim_prefix("LINESTRING (").trim_suffix(")").split(",")
		var a := project(line[0])
		var distance := 0.0
		for i in range(1, line.size()):
			var b := project(line[i])
			var steps := ceili(a.distance_to(b))
			for j in steps:
				var lamp := fmod(distance + j, 9.0) < 1.0
				paint(a.lerp(b, float(j)/steps), layers[layer] * (1.0 if lamp else 0.24))
			distance += steps
			a = b
		count += 1
	print("Illuminated line segments: ", count)
	quit(atlas.save_png(args[1]))
