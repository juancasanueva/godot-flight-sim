extends "res://tests/lighting.gd"
## The ring over long waits: what it shows, when, and that it goes away again.
const Progress := preload("res://flight/progress.gd")
const Manifest := preload("res://flight/destinations/manifest.gd")
const LIGHT := "res://models/interior/light/"
var heard: Array[float] = []
var titles := []
var notes := []


func listen(share: float, note: String) -> void:
	heard.append(share)
	if titles.is_empty() or titles[-1] != Progress.title:
		titles.append(Progress.title)
	if note and note not in notes:
		notes.append(note)


# What the ring showed during this.
func during(work: Callable) -> Array:
	heard = []
	titles = []
	notes = []
	work.call()
	return titles


func rising() -> bool:
	for i in range(1, heard.size()):
		if heard[i] < heard[i - 1]:
			return false
	return heard.size() > 1 and heard[0] == 0 and heard[-1] <= 1


func ring() -> void:
	Progress.mark(.5, "Nobody works")
	check(heard.is_empty() and not Progress.busy, "No ring without work")
	check(during(func(): check(Progress.during("Sum", func() -> int: return 7) == 7, "Hands on the answer")) == ["Sum"], "Its title")
	check(not Progress.busy, "Gone with the work")
	during(func() -> void:
		Progress.during("Outer", func() -> void:
			Progress.mark(.2, "First")
			Progress.part(.6, func() -> void:
				Progress.mark(.5)
				check(is_equal_approx(Progress.share, .4), "Half of a part: %s" % Progress.share))
			check(is_equal_approx(Progress.share, .6), "The whole part: %s" % Progress.share)
			Progress.mark(.3)
			check(is_equal_approx(Progress.share, .6), "Never backwards")
			Progress.during("Inner", func() -> void: # From .6 to .96.
				Progress.mark(.5)
				Progress.part(.75, func(): Progress.mark(1))
				check(is_equal_approx(Progress.share, .87), "A part of a part: %s" % Progress.share))
			check(Progress.title == "Outer" and Progress.busy and Progress.share < 1, "Work within work keeps the ring")
			Progress.mark(1)))
	check(titles == ["Outer"] and rising() and heard[-1] == 1.0, "One ring: %s %s" % [titles, heard])


# Pictures that are taken only once must not be taken before their nodes have drawn anything.
func others() -> void:
	var before := SubViewport.new()
	root.add_child(before)
	Progress.open("Others")
	Progress._paint(0)
	var made := []
	for i in 3:
		made.append(SubViewport.new())
		root.add_child(made[i])
	made[1].free()
	root.remove_child(made[2])
	Progress._paint(0)
	check(Progress._others.has(before) and Progress._others.has(made[0]), "Whatever else draws has to wait")
	check(Progress._others.filter(func(other): return other.get_parent() == root).size() == 2, "Without those that are gone: %s" % [Progress._others])
	root.add_child(made[2])
	root.remove_child(made[2])
	root.add_child(made[2])
	Progress._paint(0)
	check(Progress._others.count(made[2]) == 1, "Each once")
	Progress.close()
	check(Progress._others.is_empty() and not node_added.is_connected(Progress._meet), "Nobody waits any longer")
	for other in [before, made[0], made[2]]:
		other.free()


func files() -> void:
	var names := ["hornet_front_sky.webp", "missing.webp", "relief.webp"].map(func(file): return LIGHT + file)
	var found := Progress.fetch(names)
	check(found.size() == 2 and found.map(func(f): return f.resource_path) == [names[0], names[2]], "What is there, in order: %s" % [found])
	found = Progress.fetch(names)
	check(found.size() == 2, "Once more, from memory")
	check(Progress.fetch([]).is_empty(), "Nothing wanted")
	check(Progress.read(names[2]).resource_path == names[2], "One file without a ring")
	during(func() -> void:
		Progress.during("One", func() -> void:
			check(Progress.read(names[0]).resource_path == names[0], "And with one")
			check(Progress.share > .3 and Progress.share < .5, "Which leaves room: %s" % Progress.share)))
	check(rising(), "Reading fills the ring")


func manifests() -> void:
	var cities: Array = load("res://flight/destinations/picker.gd").CITIES
	for city in cities:
		var list := Manifest.new(city.scene)
		check(list.files.size() > 100 and list.files.all(func(f): return f.get_extension() not in ["gd", "tscn"]), "%s: %d files" % [city.name, list.files.size()])
		check(Manifest.Aircraft.LOCAL in list.files or not ResourceLoader.exists(Manifest.Aircraft.LOCAL), "%s: with the first jet" % city.name)
		check(list.files.filter(func(f): return "/local/" in f).size() <= 1, "%s: and no other" % city.name)
		check("res://flight/main.gd" in list.scripts and "res://flight/cockpit/interior.gd" in list.scripts, "%s: the scripts of the flight" % city.name)
		check(list.scripts.find("res://flight/cockpit/interior.gd") < list.scripts.find("res://flight/main.gd"), "%s: main.gd builds on the others" % city.name)
		var all: Array = list.files + list.scripts
		check(all.all(func(f): return all.count(f) == 1 and ResourceLoader.exists(f)), "%s: each once" % city.name)
	check(Manifest.fetch("res://flight/destinations/atlantis.tscn") == null, "No such city")


func test() -> void:
	screen.free() # The whole window is needed here.
	Progress.witness = listen
	ring()
	others()
	files()
	manifests()
	# A city, all the way from the list to the first flight.
	change_scene_to_file("res://flight/destinations/picker.tscn")
	await scene_changed
	await process_frame
	current_scene._select(4)
	during(current_scene._depart)
	await scene_changed
	game = current_scene
	check(game.cape and titles == ["Cape Town"] and rising(), "The way to Cape Town: %s" % [titles])
	check(heard.size() > 200 and heard[-1] > .97, "In small steps: %d up to %.2f" % [heard.size(), heard[-1]])
	check(notes.size() > 8 and notes[0] == "Reading the scenery" and notes[-1] == "Ready for departure", "It says what goes on: %s" % [notes])
	check(not Progress.busy and not root.disable_3d, "And makes room for the flight")
	game.set_physics_process(false)

	key(KEY_SPACE)
	check(during(game.change_aircraft.bind("Hornet")) == ["F/A-18F"] and rising(), "Another aircraft: %s" % [titles])
	check(during(key.bind(KEY_I)) == ["Cockpit"] and rising() and game.panel.dashboard.name == "Hornet", "The first look into its cockpit: %s" % [titles])
	check(game.panel.dashboard.craft._held.is_empty(), "Only what is in use stays in memory")
	key(KEY_I)
	check(during(key.bind(KEY_I)).is_empty(), "The second one needs no time")
	key(KEY_I)
	check(during(key.bind(KEY_TAB)) == ["Hangar"] and rising(), "The hangar: %s" % [titles])
	var hall = game.hangar
	check(root.disable_3d and hall.screen.render_target_update_mode == SubViewport.UPDATE_ALWAYS, "Its own picture alone")
	during(key.bind(KEY_RIGHT))
	check(titles == [hall._aircraft_label(hall.effects.trim.airframe)] and rising(), "The next aircraft there: %s" % [titles])
	check(root.disable_3d and hall.screen.render_target_update_mode == SubViewport.UPDATE_ALWAYS, "Seen again")
	check(during(hall._display.bind(hall.effects.trim.airframe)).is_empty(), "The same one is there already")
	key(KEY_TAB)
	check(not root.disable_3d, "Back outside")
	during(game.missions.launch.bind(game.missions.Board.DUEL))
	check(titles == ["Dogfight"] and rising() and game.missions.id == game.missions.Board.DUEL, "A mission: %s" % [titles])
	check(not Progress.busy, "No ring is left")
	Progress.witness = Callable()
	print("Progress: ", "FAILED" if failed else "OK")
	quit(int(failed))
