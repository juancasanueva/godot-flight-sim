extends RefCounted
## What a city needs, found by reading its scripts: left alone, the engine loads all of it one after
## the other while it compiles them. Models and pictures come first, on many threads at once, then the
## scripts, those that others build on before the others.
const Progress := preload("res://flight/progress.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const FILES := .2 # Of the way; the scripts take the rest.
const DEPTH := 2 # Scripts further down come with those that need them: one by one takes longer.

var files := [] # Models, pictures, shaders and sounds.
var scripts := []
var _seen := {}
var _quoted := RegEx.create_from_string("(?m)(^extends |preload\\()\"(res://[^\"]+)\"")


func _init(scene: String) -> void:
	var found := [scene]
	var depth := 0
	while found:
		var next := []
		while found:
			var path: String = found.pop_front()
			if _seen.has(path) or not ResourceLoader.exists(path):
				continue
			_seen[path] = true
			match path.get_extension():
				"tscn":
					for part in ResourceLoader.get_dependencies(path):
						found.append(part.get_slice("::", part.get_slice_count("::") - 1))
				"gd":
					if depth <= DEPTH:
						scripts.push_front(path)
					for hit in _quoted.search_all(FileAccess.get_file_as_string(path)):
						(found if hit.get_string(1) == "extends " else next).append(hit.get_string(2))
				_:
					files.append(path)
		found = next
		depth += 1
	if ResourceLoader.exists(Aircraft.LOCAL) and Aircraft.LOCAL not in files:
		files.append(Aircraft.LOCAL) # The first jet, in every city.


## The scene with everything it needs in memory. Null when there is none.
static func fetch(scene: String) -> PackedScene:
	if not ResourceLoader.exists(scene):
		return null
	var list := new(scene)
	Progress.mark(0, "Reading the scenery")
	var held := Progress.fetch(list.files, FILES)
	for i in list.scripts.size():
		Progress.mark(lerpf(FILES, 1, float(i) / list.scripts.size()), "Preparing the flight")
		held.append(load(list.scripts[i]))
	return load(scene)
