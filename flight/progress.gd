extends RefCounted
## A ring that fills while the game is busy. Long work runs from top to bottom within one frame, so
## nothing would move on the screen: instead it says how far it has come, and a picture is drawn there
## and then. Files are read by other threads meanwhile, see fetch(). Everything goes straight to the
## rendering server, because the nodes are only drawn once the frame is over.

const GOLD := Color("ffbf56")
const INK := Color("081422")
const CLOUD := Color("eef4f7")
const MUTED := Color("a6bbce")
const PACE := 33 # Milliseconds between two pictures.
const PATIENCE := 100 # Work that is done sooner shows no ring at all.
const RADIUS := 58.0
const WIDTH := 9.0
const CARD := Rect2(-210, -100, 420, 250) # Around the middle of the ring.
const LINE := 24.0 # More of it for a note.
const LAYER := 1000 # Above every page.

static var share := 0.0 # How much is done, from 0 to 1.
static var busy := false
static var title := ""
static var note := "" # What goes on right now.
static var witness := Callable() # Hears every step: the tests look on from here.
static var _from := 0.0 # The part of the ring that the work under way fills.
static var _to := 1.0
static var _canvas: RID
static var _item: RID
static var _behind: ImageTexture # The last picture of the game: the next ones would be half built.
static var _others: Array[SubViewport] = [] # Theirs wait: nodes made meanwhile have not drawn anything yet.
static var _card := _box()
static var _begun := 0
static var _drawn := 0


## Does this work under a ring. Work within other work fills a part of its ring.
static func during(what: String, work: Callable) -> Variant:
	if busy:
		return part(lerpf(_step(), 1, .9), work)
	open(what)
	var result: Variant = work.call()
	close()
	return result


## Like mark() for work that has steps of its own, again from 0 to 1.
static func part(upto: float, work: Callable) -> Variant:
	var outer := [_from, _to]
	_to = maxf(share, lerpf(_from, _to, upto))
	_from = share
	var result: Variant = work.call()
	mark(1)
	_from = outer[0]
	_to = outer[1]
	return result


## For work that ends in another place, such as a new scene. Whoever is there last has to close().
static func open(what: String) -> void:
	close()
	busy = true
	title = what
	note = ""
	share = 0
	_from = 0
	_to = 1
	_begun = Time.get_ticks_msec()
	_drawn = 0
	mark(0)


## This much of the work is done. Costs nothing while no ring is shown.
static func mark(done: float, now := "") -> void:
	if not busy:
		return
	share = maxf(share, lerpf(_from, _to, clampf(done, 0, 1)))
	if now:
		note = now
	if witness.is_valid():
		witness.call(share, note)
	var time := Time.get_ticks_msec()
	if time - _begun >= PATIENCE and time - _drawn >= PACE and DisplayServer.window_can_draw():
		_paint(time)
		_drawn = Time.get_ticks_msec()


## One file, a third of the way that is left.
static func read(path: String) -> Resource:
	if not busy:
		return load(path)
	var found := fetch([path], lerpf(_step(), 1, .34))
	return found[0] if found else null


## Reads files on many threads at once, up to this step. Whoever wants them has to hold on to the answer.
static func fetch(paths: Array, upto := 1.0) -> Array[Resource]:
	var found: Array[Resource] = []
	var known := paths.filter(func(path: String) -> bool: return ResourceLoader.exists(path))
	var read := known.filter(func(path: String) -> bool:
		return not ResourceLoader.has_cached(path) and ResourceLoader.load_threaded_request(path, "", true) == OK)
	var from := _step()
	var left := read
	while left:
		var part_done := 0.0
		var still := []
		for path: String in left:
			var parts := []
			if ResourceLoader.load_threaded_get_status(path, parts) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				still.append(path)
				part_done += parts[0]
		left = still
		mark(lerpf(from, upto, (read.size() - left.size() + part_done) / read.size()))
		RenderingServer.force_sync() # The threads wait for the server, which only works when asked.
		OS.delay_usec(500)
	for path: String in known:
		found.append(ResourceLoader.load_threaded_get(path) if path in read else load(path))
	mark(upto)
	return found


# Where the work under way stands, from 0 to 1.
static func _step() -> float:
	return inverse_lerp(_from, _to, share) if _to > _from else 1.0


static func close() -> void:
	if not busy:
		return
	busy = false
	_behind = null
	if _canvas.is_valid():
		var root := _root()
		root.get_tree().node_added.disconnect(_meet)
		_others.clear()
		RenderingServer.viewport_remove_canvas(root.get_viewport_rid(), _canvas)
		RenderingServer.free_rid(_item)
		RenderingServer.free_rid(_canvas)
		_item = RID()
		_canvas = RID()
		RenderingServer.viewport_set_disable_3d(root.get_viewport_rid(), root.disable_3d)


static func _root() -> Window:
	return (Engine.get_main_loop() as SceneTree).root


static func _paint(time: int) -> void:
	var root := _root()
	if not _canvas.is_valid():
		var picture := root.get_texture().get_image() if DisplayServer.get_name() != "headless" else null
		if picture and not picture.is_empty():
			_behind = ImageTexture.create_from_image(picture)
		_canvas = RenderingServer.canvas_create()
		_item = RenderingServer.canvas_item_create()
		RenderingServer.canvas_item_set_parent(_item, _canvas)
		RenderingServer.viewport_attach_canvas(root.get_viewport_rid(), _canvas)
		RenderingServer.viewport_set_canvas_stacking(root.get_viewport_rid(), _canvas, LAYER, 0)
		RenderingServer.viewport_set_disable_3d(root.get_viewport_rid(), true)
		_others.assign(root.find_children("*", "SubViewport", true, false))
		root.get_tree().node_added.connect(_meet)
	var size := root.get_visible_rect().size
	var middle := size * .5
	RenderingServer.canvas_item_clear(_item)
	RenderingServer.canvas_item_add_rect(_item, Rect2(Vector2.ZERO, size), INK)
	if _behind:
		RenderingServer.canvas_item_add_texture_rect(_item, Rect2(Vector2.ZERO, size), _behind.get_rid(), false, Color(.5, .5, .5))
	_card.draw(_item, Rect2(middle + CARD.position, CARD.size + Vector2(0, LINE if note else 0.0)))
	_ring(middle, time)
	var font := ThemeDB.fallback_font
	var left := middle + Vector2(CARD.position.x, 0)
	font.draw_string(_item, left + Vector2(0, 10), "%d%%" % roundi(share * 100), HORIZONTAL_ALIGNMENT_CENTER, CARD.size.x, 27, CLOUD)
	font.draw_string(_item, left + Vector2(0, 122), title, HORIZONTAL_ALIGNMENT_CENTER, CARD.size.x, 24, CLOUD)
	font.draw_string(_item, left + Vector2(0, 148), note, HORIZONTAL_ALIGNMENT_CENTER, CARD.size.x, 16, MUTED)
	_others = _others.filter(func(other: Variant) -> bool: return is_instance_valid(other) and other.is_inside_tree())
	_rest(true)
	RenderingServer.force_draw(true, PACE / 1000.0)
	_rest(false)


static func _meet(node: Node) -> void:
	if node is SubViewport and node not in _others:
		_others.append(node)


# A picture that is taken only once would be taken now, and stay empty.
static func _rest(yes: bool) -> void:
	for other in _others:
		RenderingServer.viewport_set_active(other.get_viewport_rid(), not yes)


static func _ring(at: Vector2, time: int) -> void:
	_arc(at, RADIUS, 0, TAU, Color(CLOUD, .16), WIDTH)
	if share > 0:
		_arc(at, RADIUS, -PI * .5, share * TAU, GOLD, WIDTH)
		for end in [-PI * .5, share * TAU - PI * .5]:
			RenderingServer.canvas_item_add_circle(_item, at + Vector2.from_angle(end) * RADIUS, WIDTH * .5, GOLD)
	# This one turns all the time: the game is alive even where the ring stands.
	var turn := fposmod(time / 1100.0, 1) * TAU
	for i in 12:
		_arc(at, RADIUS + 14, turn - i * .09, -.09, Color(GOLD, .8 * (1 - i / 12.0)), 2.5)


static func _arc(at: Vector2, radius: float, from: float, sweep: float, color: Color, width: float) -> void:
	var count := maxi(2, ceili(absf(sweep) * 16))
	var points := PackedVector2Array()
	for i in count + 1:
		points.append(at + Vector2.from_angle(from + sweep * i / count) * radius)
	RenderingServer.canvas_item_add_polyline(_item, points, PackedColorArray([color]), width, true)


static func _box() -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = INK
	box.set_corner_radius_all(16)
	return box
