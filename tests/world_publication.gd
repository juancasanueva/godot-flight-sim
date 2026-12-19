extends SceneTree

const Stream := preload("res://scenery/world/stream.gd")
const DETAIL := Vector3i(2632, 6335, 14)
const GROUND := Vector3i(658, 1583, 12)
const REMOTE := Vector3i(2722, 6499, 14)

func _initialize() -> void:
	var s := Stream.new(Vector2.ZERO, 1000.0, func(_x, _z): return 3.0, false)
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	s._plan(DETAIL, DETAIL, 1)
	s._job = Stream.Build.new()
	s._job.key = GROUND
	image.fill(Color8(128, 83, 0))
	s._job.elevation(image.save_png_to_buffer(), 1000.0, {})
	s._publish()
	var loaded := s.resident.has(GROUND)
	# Delay collection of completed workers until the focus has left and returned.
	s._job = Stream.Build.new()
	s._job.key = GROUND + Stream.Source.PHOTO
	s._job.photo(image.save_jpg_to_buffer())
	s._plan(REMOTE, REMOTE, 1)
	s._plan(DETAIL, DETAIL, 1)
	var late := s._job.valid and s._requests.has(s._job.key) and not s._pages.has(GROUND)
	s._publish()
	s._job = Stream.Build.new()
	s._job.key = DETAIL
	s._job.valid = true
	s._publish()
	var ok := loaded and late and s.resident.is_empty() and s._pages.is_empty()
	s.free()
	print("Do not publish without a resident parent: ", ok)
	quit(int(not ok))
