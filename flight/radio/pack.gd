extends SceneTree
## Puts the clips of studio.py into one compressed bank per speaker:
## godot --headless --path . -s flight/radio/pack.gd -- FOLDER
const Bank := preload("res://flight/radio/bank.gd")
const QOA := 2 # As in the import settings of a sound.


func _initialize() -> void:
	var folder: String = OS.get_cmdline_user_args()[0]
	var banks: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("banks.json")))
	DirAccess.make_dir_recursive_absolute("res://flight/radio/banks")
	for who: String in banks:
		var bank := Bank.new()
		bank.title = banks[who].title
		for id: String in banks[who].lines:
			var versions: Array = banks[who].lines[id]
			bank.texts[id] = PackedStringArray(versions)
			bank.clips[id] = range(versions.size()).map(func(n: int) -> AudioStreamWAV:
				return AudioStreamWAV.load_from_file(folder.path_join("%s/%s.%d.wav" % [who, id, n]), {"compress/mode": QOA}))
		var path := "res://flight/radio/banks/%s.res" % who
		var trouble := ResourceSaver.save(bank, path, ResourceSaver.FLAG_COMPRESS)
		print("%-8s %4d lines %6d KB  %s" % [who, bank.clips.size(), FileAccess.get_file_as_bytes(path).size() / 1024, error_string(trouble)])
	quit()
