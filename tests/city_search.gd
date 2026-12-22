extends "res://tests/destinations.gd"
## The city picker shows three cards, scrolls to the rest and filters by text.

const PICKER := "res://flight/destinations/picker.tscn"

var picker


func type(text: String) -> void:
	for letter in text:
		for down in [true, false]:
			var event := InputEventKey.new()
			event.keycode = OS.find_keycode_from_string(letter.to_upper()) if letter != " " else KEY_SPACE
			event.unicode = letter.unicode_at(0)
			event.pressed = down
			root.push_input(event, true)


func settle() -> void:
	for i in 4:
		await process_frame


# Cards which can be seen whole, by city.
func seen() -> Array:
	var view: Rect2 = picker.cities.get_global_rect()
	return picker.list.get_children().filter(func(card):
		return card.visible and view.encloses(card.get_global_rect())).map(func(card): return card.text)


func listed() -> Array:
	return picker.list.get_children().filter(func(card): return card.visible).map(func(card): return card.text)


func search(text: String) -> void:
	picker.search.clear()
	picker.search.text_changed.emit("")
	click(picker.search.get_global_rect().get_center())
	type(text)
	await settle()


func test() -> void:
	change_scene_to_file(PICKER)
	await scene_changed
	picker = current_scene
	await settle()
	if not picker.get("search"):
		check(false, "No search bar")
		quit(1)
		return
	check(picker.search.get_global_rect().end.y <= picker.cities.global_position.y, "The search bar is above the cards")
	check(seen() == ["San Francisco", "New York", "Paris"], "Three cards at first")
	for i in 20:
		var wheel := InputEventMouseButton.new()
		wheel.position = picker.cities.get_global_rect().get_center()
		wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
		wheel.pressed = true
		root.push_input(wheel, true)
		wheel.pressed = false
		root.push_input(wheel, true)
	await settle()
	check(seen() == ["Paris", "Rio de Janeiro", "Cape Town"], "The wheel reaches the last card")
	check(picker.selected == 0, "Scrolling keeps the selection")
	key(KEY_DOWN)
	await settle()
	check(picker.selected == 1 and "New York" in seen(), "The keyboard brings its card into view")
	key(KEY_UP)
	key(KEY_UP)
	await settle()
	check(picker.selected == 4 and "Cape Town" in seen(), "The keyboard wraps to the last card")

	await search("new york")
	check(current_scene == picker and not picker.loading, "A space is part of the search")
	check(picker.search.text == "new york" and listed() == ["New York"], "Filter by name")
	check(picker.selected == 1 and picker.globe.selected == 1, "The first match is selected")
	await search("united states")
	check(listed() == ["San Francisco", "New York"], "Filter by region")
	check(picker.selected == 1, "A selected match stays selected")
	key(KEY_DOWN)
	check(picker.selected == 0, "The keyboard stays among the matches")
	await search("ILE")
	check(listed() == ["Paris"], "Ignore case and accents")
	await search("janeiro rio")
	check(listed() == ["Rio de Janeiro"], "Words in any order")

	await search("atlantis")
	check(listed().is_empty() and picker.empty.visible, "Say that nothing matches")
	check(picker.launch.disabled, "Nothing to continue to")
	key(KEY_DOWN)
	key(KEY_ENTER)
	await settle()
	check(current_scene == picker and not picker.loading, "Enter waits for a match")
	picker.globe.picked.emit(4)
	await settle()
	check(picker.search.text == "" and listed().size() == 5, "A globe marker clears the search")
	check(picker.selected == 4 and "Cape Town" in seen(), "and shows its card")
	check(not picker.launch.disabled and not picker.empty.visible, "Ready again")

	await search("cape")
	key(KEY_ENTER)
	check(await wait_for_scene("res://flight/destinations/cape.tscn"), "Enter opens the match")
	print("City search: ", "FAILED" if failed else "OK")
	quit(int(failed))
