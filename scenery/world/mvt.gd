extends RefCounted
## OpenMapTiles subset. All nested protobuf readers share the uncompressed
## tile and are confined to the declared byte range of their message.

const MAX_BYTES := 4 * 1024 * 1024
const MAX_FEATURES := 24000
const MAX_POINTS := 120000
const LINE := 2
const POLYGON := 3
const WIDTH := {
	"motorway": 13, "trunk": 12, "primary": 10, "secondary": 9, "tertiary": 8,
	"minor": 6, "residential": 6, "living_street": 5, "service": 4, "track": 3,
}
const COVER := ["landcover", "landuse", "water", "aeroway", "park"]
const TAGS := ["render_height", "render_min_height", "height", "class", "brunnel"]
## Further attributes to pass on, and whether mapped areas such as piers
## arrive along with the transport lines. Streamed tiles need neither.
var extra_tags := PackedStringArray()
var areas := false
var cover_valid := true
var _features := 0
var _points := 0


class Reader:
	var data: PackedByteArray
	var pos: int
	var end: int
	var valid := true
	var start: int
	var number: int

	func _init(bytes: PackedByteArray, first: int, limit: int) -> void:
		data = bytes
		pos = first
		end = limit

	func varint() -> int:
		var result := 0
		for shift in range(0, 64, 7):
			if pos >= end or (shift == 63 and data[pos] > 1):
				valid = false
				return 0
			var byte := data[pos]
			pos += 1
			result |= (byte & 127) << shift
			if byte < 128:
				return result
		valid = false
		return 0

	func uint() -> int:
		var n := varint()
		if n < 0 or n > 0xffffffff:
			valid = false
			return 0
		return n

	func delta() -> int:
		var n := uint()
		return (n >> 1) ^ -(n & 1)

	# Return the combined field number and wire type. Advance past the payload.
	func next() -> int:
		if not valid or pos == end:
			return 0
		var code := uint()
		start = pos
		match code & 7:
			0: number = varint()
			1: pos += 8
			2:
				var length := uint()
				start = pos
				pos += length
			5: pos += 4
			_: valid = false
		if not valid or code < 8 or pos > end:
			valid = false
			return 0
		return code

	func child() -> Reader:
		return Reader.new(data, start, pos)

	func text() -> String:
		# Only short ASCII identifiers and numeric labels are used.
		return data.slice(start, pos).get_string_from_ascii() if pos - start <= 64 else ""

	func value() -> String:
		match next():
			10: return text()
			21: return str(data.decode_float(start))
			25: return str(data.decode_double(start))
			32, 40, 56: return str(number)
			48: return str((number >> 1) ^ -(number & 1))
		return ""


func decode(data: PackedByteArray, size: float, emit: Callable, include_cover := false) -> bool:
	_features = 0
	_points = 0
	cover_valid = true
	if data.size() > MAX_BYTES:
		return false
	var tile := Reader.new(data, 0, data.size())
	var layers := 0
	var cover: Array[Reader] = []
	while true:
		match tile.next():
			0: break
			26:
				layers += 1
				if layers > 128:
					return false
				if include_cover and _is_cover(tile.child()):
					cover.append(tile.child())
				elif not _layer(tile.child(), size, emit, include_cover):
					return false
	if not tile.valid or (layers == 0 and not data.is_empty()):
		return false
	# Roads and buildings get first use of the shared decoding budgets.
	# Discard incomplete canopy masks, not the underlying streets.
	for layer in cover:
		if not _layer(layer, size, emit, true):
			cover_valid = false
			break
	return true


func _is_cover(layer: Reader) -> bool:
	while true:
		match layer.next():
			0: return false
			10: return layer.text() in COVER
	return false


func _layer(layer: Reader, size: float, emit: Callable, include_cover: bool) -> bool:
	var name := ""
	var extent := 4096
	var keys := PackedStringArray()
	var values := PackedStringArray()
	var features: Array[Reader] = []
	while true:
		match layer.next():
			0: break
			10:
				if include_cover and not name.is_empty():
					return false
				name = layer.text()
				if name != "" and name not in ["building", "transportation"]:
					if not include_cover or name not in COVER:
						return true
			18:
				_features += 1
				if _features > MAX_FEATURES:
					return false
				features.append(layer.child())
			26:
				if keys.size() >= 4096:
					return false
				keys.append(layer.text())
			34:
				if values.size() >= 65536:
					return false
				var entry := layer.child()
				values.append(entry.value())
				if not entry.valid:
					return false
			40: extent = layer.number
	if not layer.valid or name.is_empty() or extent < 1 or extent > 65536:
		return false
	for feature in features:
		if not _feature(feature, keys, values, name, size / extent, emit, include_cover):
			return false
	return true


func _feature(feature: Reader, keys: PackedStringArray, values: PackedStringArray,
		name: String, scale: float, emit: Callable, include_cover: bool) -> bool:
	var props := {"layer": name} if include_cover else {}
	var geometry: Reader
	var type := 0
	while true:
		match feature.next():
			0: break
			18:
				var tags := feature.child()
				if tags.end - tags.pos > 4096:
					return false
				while tags.pos < tags.end:
					var k := tags.uint()
					var v := tags.uint()
					if not tags.valid or k >= keys.size() or v >= values.size():
						return false
					if keys[k] in TAGS or keys[k] in extra_tags:
						props[keys[k]] = values[v]
			24: type = feature.number
			34: geometry = feature.child()
	if not feature.valid:
		return false
	var kind := LINE if name == "transportation" else POLYGON
	if type != kind and not (name == "aeroway" and type == LINE) and not (areas and type == POLYGON):
		return true
	if not geometry or geometry.pos == geometry.end:
		return false
	return _paths(geometry, type, scale, props, emit)


func _paths(geometry: Reader, kind: int, scale: float, props: Dictionary, emit: Callable) -> bool:
	# MoveTo and LineTo deltas share a cursor across parts, even after ClosePath.
	var cursor := Vector2.ZERO
	while geometry.pos < geometry.end:
		if geometry.uint() != 9:
			return false
		cursor += Vector2(geometry.delta(), geometry.delta())
		var code := geometry.uint()
		var count := code >> 3
		_points += 1 + count
		if (code & 7) != 2 or count == 0 or _points > MAX_POINTS:
			return false
		var path := PackedVector2Array()
		for i in count + 1:
			if i > 0:
				cursor += Vector2(geometry.delta(), geometry.delta())
			if not geometry.valid or absf(cursor.x) > 262144 or absf(cursor.y) > 262144:
				return false
			path.append(cursor * scale)
		if kind == POLYGON and (path.size() < 3 or geometry.uint() != 15):
			return false
		emit.call(kind, path, props)
	return geometry.valid
