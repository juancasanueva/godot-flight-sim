extends SceneTree
## One title everywhere, and saved data stays in the folder of the first one.

var failed := false


func check(ok: bool, message: String, detail = "") -> void:
	if not ok:
		push_error(message + " " + str(detail))
		failed = true


func _initialize() -> void:
	check(ProjectSettings.get_setting("application/config/name") == "Skyline Flight", "Window title")
	# Settings, medals, logbook and photos were saved under the first title.
	check(OS.get_user_data_dir().to_lower().ends_with("godot/app_userdata/bay flight"), "Saved data moved",
			OS.get_user_data_dir())
	if ResourceLoader.exists("res://flight/title.gd"):
		check(load("res://flight/title.gd").TEXT == "SKYLINE  FLIGHT", "Title in the game")
	else:
		check(false, "No shared title")
	_scan("res://flight")
	print("Title: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _scan(folder: String) -> void:
	for path in DirAccess.get_directories_at(folder):
		_scan(folder.path_join(path))
	for path in DirAccess.get_files_at(folder):
		if path.get_extension() in ["gd", "tscn"]:
			var text := FileAccess.get_file_as_string(folder.path_join(path)).to_lower()
			check(not text.contains("bay flight") and not text.contains("bay  flight"), "Old title in", path)
