extends RefCounted
## The one campaign of a city on disk. Written beside the old file first, so that a crash
## in the middle never costs the war.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")

static var path := "" ## In place of the file of the city, for tests.


static func file_path() -> String:
	return path if path else Theatre.plan.archive


static func exists() -> bool:
	return FileAccess.file_exists(file_path())


static func store(war: War) -> bool:
	var file := FileAccess.open(file_path() + ".new", FileAccess.WRITE)
	if file == null:
		return false
	file.store_var(war.save())
	var good := file.get_error() == OK
	file.close()
	if not good:
		return false
	return DirAccess.rename_absolute(file_path() + ".new", file_path()) == OK


## The saved war, or null when there is none that can be read.
static func fetch() -> War:
	if not exists():
		return null
	var file := FileAccess.open(file_path(), FileAccess.READ)
	if file == null or file.get_length() < 8 or file.get_32() + 4 != file.get_length():
		return null
	var war := War.new()
	return war if war.restore(bytes_to_var(file.get_buffer(file.get_length() - 4))) else null


static func discard() -> void:
	if exists():
		DirAccess.remove_absolute(file_path())
