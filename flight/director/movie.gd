extends RefCounted
## Single-stream Motion JPEG AVI. Only the seek index and one frame live
## in memory. Publish the clip once its header and index are both complete.
const FPS := 30
const LIMIT := 2_000_000_000
var path: String
var file: FileAccess
var source: Vector2i
var size: Vector2i
var frames: int
var index := PackedInt32Array()
var movi: int

func _tag(text: String) -> void:
	file.store_buffer(text.to_ascii_buffer())

func _words(values: Array) -> void:
	for value in values:
		file.store_32(value)

func _patch(at: int, value: int) -> void:
	var end := file.get_position()
	file.seek(at)
	file.store_32(value)
	file.seek(end)

func begin(pixels: Vector2, count: int) -> bool:
	source = Vector2i(pixels)
	if source.x < 2 or source.y < 2:
		return false
	var factor := minf(1.0,minf(1920/pixels.x,1080/pixels.y))
	size = Vector2i(pixels*factor*0.5)*2
	if size.x < 2 or size.y < 2 or count < 1:
		return false
	frames = count
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var base := "user://Skyline-" + stamp
	path = base + ".avi"
	var i := 1
	while FileAccess.file_exists(path) or FileAccess.file_exists(path+".part"):
		path = "%s-%d.avi" % [base,i]
		i += 1
	file = FileAccess.open(path+".part",FileAccess.WRITE)
	if not file:
		return false
	var stride := size.x*size.y*3
	_tag("RIFF")
	file.store_32(0)
	_tag("AVI LIST")
	file.store_32(192)
	_tag("hdrlavih")
	_words([56,roundi(1000000.0/FPS),stride*FPS,0,0x10,frames,0,1,stride,size.x,size.y,0,0,0,0])
	_tag("LIST")
	file.store_32(116)
	_tag("strlstrh")
	file.store_32(56)
	_tag("vidsMJPG")
	_words([0,0,0,1,FPS,0,frames,stride,0xffffffff,0,0])
	file.store_16(size.x)
	file.store_16(size.y)
	_tag("strf")
	_words([40,40,size.x,size.y])
	file.store_16(1)
	file.store_16(24)
	_tag("MJPG")
	_words([stride,0,0,0,0])
	_tag("LIST")
	file.store_32(0)
	movi = file.get_position()
	_tag("movi")
	return file.get_error() == OK

func append(image: Image) -> bool:
	if not image or image.get_size() != source or index.size() >= frames:
		return false
	if image.get_size() != size:
		image.resize(size.x,size.y,Image.INTERPOLATE_BILINEAR)
	var jpeg := image.save_jpg_to_buffer(0.9)
	if jpeg.is_empty() or file.get_position()+jpeg.size()+frames*16+16 > LIMIT:
		return false
	_tag("00dc")
	file.store_32(jpeg.size())
	if not file.store_buffer(jpeg):
		return false
	if jpeg.size()%2:
		file.store_8(0)
	index.append(jpeg.size())
	return file.get_error() == OK

func finish() -> bool:
	if index.size() != frames:
		return false
	_patch(movi-4,file.get_position()-movi)
	_tag("idx1")
	file.store_32(frames*16)
	var offset := 4 # Relative to the movi tag, including chunk padding.
	for length in index:
		_tag("00dc")
		_words([0x10,offset,length])
		offset += 8 + length + length%2
	if file.get_error() != OK:
		return false
	_patch(4,file.get_position()-8)
	file.flush()
	if file.get_error() != OK:
		return false
	file.close()
	return not FileAccess.file_exists(path) and DirAccess.rename_absolute(path+".part",path) == OK

func discard() -> void:
	if file:
		file.close()
		if FileAccess.file_exists(path+".part"):
			DirAccess.remove_absolute(path+".part")
