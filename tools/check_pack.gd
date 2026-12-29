extends SceneTree
## Loads everything in the game and prints what each city wants loaded. tools/release.sh runs it on
## the project and on the exported pack: both have to print the same.
const Manifest := preload("res://flight/destinations/manifest.gd")
const Picker := preload("res://flight/destinations/picker.gd")
const FOLDERS := ["flight", "models", "scenery", "sky"]
const THEATRES := "res://flight/campaign/theatres"

var _loaded := 0
var _broken := 0


func _initialize() -> void:
	for folder in FOLDERS:
		_walk("res://" + folder)
	# Read as they are, so an export only has them when its presets say so.
	for file in ["bay", "york", "cape"]:
		var path := THEATRES.path_join(file + ".dat")
		print("CHECK %s %s" % [path, FileAccess.get_sha256(path)])
	# These lists come from the text of the scripts, which an export can leave out.
	for city in Picker.CITIES:
		var list := Manifest.new(city.scene)
		print("CHECK %s needs %d files and %d scripts" % [city.scene, list.files.size(), list.scripts.size()])
	print("CHECK %d loaded, %d broken" % [_loaded, _broken])
	quit(1 if _broken else 0)


func _walk(folder: String) -> void:
	for entry in ResourceLoader.list_directory(folder):
		var path := folder.path_join(entry)
		if entry.ends_with("/"):
			_walk(path.trim_suffix("/"))
		elif ResourceLoader.exists(path):
			_loaded += 1
			if load(path) == null:
				_broken += 1
				print("CHECK broken: ", path)
