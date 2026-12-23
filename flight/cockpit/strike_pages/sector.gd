extends RefCounted
## What the ground radar has painted so far: brightness by bearing and range. The antenna
## refreshes a few beams at a time, so the picture always trails the jet a little.
const BEAMS := 96
const CELLS := 64
const SCAN := PI / 3 # Half the width of the scan.
const WATER := .5 # Metres; anything lower returns nothing.

var texture: ImageTexture
var _image := Image.create_empty(BEAMS, CELLS, false, Image.FORMAT_L8)
var _next := 0
var _way := 1
var _reach := 0.0


func _init() -> void:
	texture = ImageTexture.create_from_image(_image)


func echo(beam_: int, cell: int) -> float:
	return _image.get_pixel(beam_, cell).r


## Where the antenna points, from 0 at the left to 1 at the right.
func beam() -> float:
	return (_next + .5) / BEAMS


## Paint `count` beams. `ground` gives the height of the terrain at x and z.
func sweep(count: int, place: Vector3, heading: float, reach: float, ground: Callable) -> void:
	if reach != _reach:
		_reach = reach
		_image.fill(Color.BLACK)
	for i in count:
		_paint(place, heading + lerpf(-SCAN, SCAN, beam()), ground)
		if _next + _way < 0 or _next + _way >= BEAMS:
			_way = -_way
		else:
			_next += _way
	texture.update(_image)


func _paint(place: Vector3, bearing: float, ground: Callable) -> void:
	var way := Vector2(sin(bearing), -cos(bearing))
	var step := _reach / CELLS
	var before: float = ground.call(place.x, place.z)
	var skyline := -INF # Steepest line of sight so far; what lies under it is in shadow.
	for cell in CELLS:
		var away := (cell + .5) * step
		var x := place.x + way.x * away
		var z := place.z + way.y * away
		var height: float = ground.call(x, z)
		var sight := (height - place.y) / away
		var light := 0.0
		if sight >= skyline:
			skyline = sight
			if height > WATER:
				var grain := fposmod(sin(floorf(x / 90) * 12.9898 + floorf(z / 90) * 78.233) * 43758.5453, 1)
				light = clampf(.24 + 2.4 * (height - before) / step + .22 * (grain - .5), .06, 1)
		before = height
		_image.set_pixel(_next, cell, Color(light, light, light))
