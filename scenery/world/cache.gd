extends RefCounted
## Rebuild the oldest-first index once per session, not on each tile write.

const MAX_BYTES := 8 * 1024 * 1024
const MAX_FILES := 4096

var _directory: String
var _capacity: int
var _indexed := false
var _sizes := {}
var _used := 0


func _init(directory := "user://world-v1", capacity := 256 * 1024 * 1024) -> void:
	_directory = directory
	_capacity = capacity


func _path(key: Vector3i) -> String:
	return _directory.path_join("%d_%d_%d.tile" % [key.z, key.x, key.y])


func _index() -> void:
	if _indexed:
		return
	_indexed = true
	var dir := DirAccess.open(_directory)
	if not dir:
		return
	var entries := []
	for filename in dir.get_files():
		if filename.ends_with(".tile") and not dir.is_link(filename):
			var path := _directory.path_join(filename)
			entries.append([FileAccess.get_modified_time(path), path])
	entries.sort_custom(func(a, b): return a[0] < b[0])
	for entry in entries:
		var size := FileAccess.get_size(entry[1])
		if size >= 0:
			_sizes[entry[1]] = size
			_used += size
	_make_space(0)


func _remove(path: String) -> bool:
	if not _sizes.has(path):
		return true
	if FileAccess.file_exists(path) and DirAccess.remove_absolute(path) != OK:
		return false
	_used -= _sizes[path]
	_sizes.erase(path)
	return true


func _make_space(incoming: int) -> bool:
	var count := MAX_FILES - 1 if incoming > 0 else MAX_FILES
	while _used + incoming > _capacity or _sizes.size() > count:
		var oldest := ""
		for path in _sizes:
			oldest = path
			break
		if oldest.is_empty() or not _remove(oldest):
			return false
	return true


func invalidate(key: Vector3i) -> void:
	_index()
	_remove(_path(key))


func read(key: Vector3i) -> PackedByteArray:
	_index()
	var path := _path(key)
	if not _sizes.has(path):
		return PackedByteArray()
	var file := FileAccess.open(path, FileAccess.READ)
	if file:
		var size := file.get_length()
		if size > 0 and size <= MAX_BYTES and size == _sizes[path]:
			var data := file.get_buffer(size)
			if data.size() == size:
				return data
		file.close()
	_remove(path)
	return PackedByteArray()


func store(key: Vector3i, data: PackedByteArray) -> void:
	if data.is_empty() or data.size() > mini(MAX_BYTES, _capacity):
		return
	_index()
	var path := _path(key)
	if not _remove(path) or not _make_space(data.size()):
		return
	if DirAccess.make_dir_recursive_absolute(_directory) != OK:
		return
	# Publish only complete files. A failed disk write must not block live flight.
	var temp := _directory.path_join("incoming.tmp")
	var file := FileAccess.open(temp, FileAccess.WRITE)
	if not file:
		return
	var written := file.store_buffer(data)
	file.close()
	if not written or FileAccess.get_size(temp) != data.size() or DirAccess.rename_absolute(temp, path) != OK:
		DirAccess.remove_absolute(temp)
		return
	_sizes[path] = data.size()
	_used += data.size()
