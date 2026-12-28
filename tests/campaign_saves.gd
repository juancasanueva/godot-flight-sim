extends SceneTree
## The saves of the two wars: a file that is not a whole war of this city is refused and left
## as it is, one city never touches the file of the other, and going from one city to the other
## and back leaves nothing behind.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Front := preload("res://flight/campaign/front.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
var failed := false
var stamp := Time.get_ticks_usec()


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	damaged()
	there_and_back()
	for city: String in Theatre.CITIES:
		go(city)
		Archive.discard()
	Theatre.use("bay")
	print("CAMPAIGN SAVES: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


## Never the file of a real war.
func go(city: String) -> void:
	Theatre.use(city)
	Theatre.plan.archive = "user://test-saves-%s-%d.war" % [city, stamp]


func write(bytes: PackedByteArray) -> void:
	var file := FileAccess.open(Archive.file_path(), FileAccess.WRITE)
	file.store_buffer(bytes)
	file.close()


func packed(data: Variant) -> PackedByteArray:
	var bytes := var_to_bytes(data)
	var size := PackedByteArray([0, 0, 0, 0])
	size.encode_u32(0, bytes.size())
	return size + bytes


func damaged() -> void:
	var good := {}
	for city: String in Theatre.CITIES:
		go(city)
		check(not Archive.exists() and Archive.fetch() == null, city + ": no war yet")
		var war := War.new()
		war.begin(1, "Falcon", 5)
		war.advance(3600)
		check(Archive.store(war) and Archive.fetch().save() == war.save(), city + ": to disk and back")
		good[city] = FileAccess.get_file_as_bytes(Archive.file_path())
	for city: String in good:
		go(city)
		var whole: PackedByteArray = good[city]
		var bad := {
			"half": whole.slice(0, whole.size() / 2), "one byte short": whole.slice(0, -1), "empty": PackedByteArray(),
			"zeros": PackedByteArray([0, 0, 0, 0]), "words": "no war at all, only words".to_utf8_buffer(),
			"null": packed(null), "a list": packed([1, 2]), "nothing in it": packed({}),
		}
		for change in [["city", "atlantis"], ["city", ""], ["city", 7], ["version", 99]]:
			var data: Dictionary = bytes_to_var(whole.slice(4))
			data[change[0]] = change[1]
			bad["%s %s" % change] = packed(data)
		var short: Dictionary = bytes_to_var(whole.slice(4))
		short.places.pop_back()
		bad["a place less"] = packed(short)
		for other: String in good:
			if other != city:
				bad["the war of " + other] = good[other]
		for what: String in bad:
			write(bad[what])
			check(Archive.fetch() == null, "%s: %s is no war" % [city, what])
			check(FileAccess.get_file_as_bytes(Archive.file_path()) == bad[what], "%s: %s stays as it was" % [city, what])
		# From before there was a second city.
		var old: Dictionary = bytes_to_var(whole.slice(4))
		old.erase("city")
		write(packed(old))
		check((Archive.fetch() != null) == (city == "bay"), city + ": a war without a city is one of the Bay")
		write(whole)
	for city: String in good:
		go(city)
		Archive.discard()
		check(not Archive.exists(), city + ": thrown away")
		for other: String in good:
			if other != city:
				go(other)
				check(FileAccess.get_file_as_bytes(Archive.file_path()) == good[other], other + ": still there")
		go(city)
		write(good[city])


# All that a city leaves in the war, on the map and in the texts.
func seen(war: War) -> Array:
	var front := Front.new()
	front.trace(war)
	return [war.save(), front.lines, front.size, Facts._titles(0), Facts._titles(1), Facts.news(war), Grounds.roof(Vector2(-470, 440), Vector2(1770, -4680))]


func there_and_back() -> void:
	var first := {}
	for city: String in Theatre.CITIES:
		go(city)
		var war := War.new()
		war.begin(2, "Eagle", 77)
		war.advance(3600 * 3)
		first[city] = seen(war)
	check(first.bay[2] != first.york[2] and first.bay[3] != first.york[3] and first.bay[6] == 0 and first.york[6] > 300, "Two different wars")
	var cities := Theatre.CITIES.keys()
	for city: String in cities + ["bay"]:
		go(city)
		var war := War.new()
		war.begin(2, "Eagle", 77)
		war.advance(3600)
		var data := war.save()
		go(cities[(cities.find(city) + 1) % cities.size()])
		var guest := War.new()
		guest.begin(0, "Falcon", 3)
		guest.advance(900)
		seen(guest)
		go(city)
		war = War.new()
		check(war.restore(data), city + ": goes on")
		war.advance(3600 * 2)
		check(seen(war) == first[city], city + ": as if nobody had been away")
