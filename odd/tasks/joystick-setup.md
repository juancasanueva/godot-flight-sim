# Joystick setup

Objective: the pilot's new stick works, and a page detects it, shows it and lets the pilot choose what each button does.
Branch: `feat/joystick-setup` from `main` (269971c). Delivery: ask-on-risk. Tests: `godot --headless -s tests/<name>.gd`, whole suite `python3 tests/run.py --memory 7`.

## Specs

- **S1** "I have changed my joystick and now some buttons do not work :(" The new stick is a CH Fighterstick USB (19 buttons, a POV hat, two stick axes and a throttle wheel). Every button does something useful without any setup: the trigger fires, the POV hat looks around, the wheel is the throttle.
- **S2** "I want a joystiock setup page that detects the joystick": a page in Settings names the connected stick or gamepad, follows plugging and unplugging, and shows which button is being pressed.
- **S3** "shows a nice joystick image": the page shows the stick as an original 3D model without brand names. Its parts light up and move with the real ones. Gamepads have their own picture.
- **S4** "lets you choose the key for each button": choose a button on the page or press it on the stick, then press a key or pick a function by name. Saved per device in the settings file; cancel restores, reset returns to the defaults.
- **S5** (assumption) Gamepads and the CH Combatstick keep their present layout until changed. Settings files from before stay valid.
- **S6** (assumption) The wheel's direction and the job of each axis can be changed on the page, since they differ between sticks.

## Tasks

- [x] T1 (S1, S5) Layouts for each device in the pad handler; the POV hat apart from buttons 12-15. Inline. (1e4b87d)
- [x] T2 (S4, S5, S6) Save, restore and choose functions. Inline. (1e4b87d, d9a594d)
- [x] T3 (S3) Models of the stick and the gamepad. Inline. (0a8cd8f)
- [x] T4 (S2, S3, S4, S6) The page. Inline. (d9a594d)
- [x] T5 Documents, F1 page, whole suite. Inline. (this commit)

## Log

- L1 (2026-12-25) "I have changed my joystick and now some buttons do not work :( I want a joystiock setup page that detects the joystick, shows a nice joystick image and lets you choose the key for each button"
- 2026-12-25 Cause: only names with "COMBATSTICK" got the stick layout; any other stick was a gamepad, so the trigger paused, the hat chose routes and the wheel was the rudder.
- 2026-12-25 Godot reports the POV hat of an unmapped stick as buttons 11-14, the same numbers as its real buttons 12-15. A mapping that keeps the buttons and sends the hat to outputs 21-24 separates them. Proved with a virtual copy of the stick (uinput).
- 2026-12-25 Button numbers from the maker's sheet for the 200-571: 1 trigger, 2 top red, 3 back side red, 4 pinky, 5-8 left hat, 9-12 right hat, 13-16 side hat (up, right, down, left), POV hat, Z wheel "typically used for Throttle".
- 2026-12-25 RED before the change: the trigger paused, button 2 restarted the route and the hat did nothing. GREEN after it (`tests/joystick.gd`, `tests/joystick_page.gd`).
- 2026-12-25 Differential check of the old and new pad handlers with 120,000 random events (gamepad, Combatstick, unnamed): same keys, stick, power, hat and ejection.
- 2026-12-25 A virtual kernel copy of the stick drove the real game: 16 buttons and the 4 directions of the POV hat apart and correctly named, the wheel moved the throttle from 0 to 1.
- 2026-12-25 Whole suite: 282 of 282 tests passed.
- 2026-12-25 An independent check of the specs found six defects, each now with a test that failed before its fix: slow turns of the wheel did nothing (steps of 1/128 against a threshold of 1/100 between events); a reversed wheel kept its old power until it moved; a wheel off idle left the arresting wire; the POV hat, apart from its usual numbers, no longer chose a city; the page reopened with old input; both stick clicks ejected although they had other functions. The wheel now moves the throttle itself and counts as a held key only against its stops.
- 2026-12-25 The recheck confirmed the six fixes and found one regression of theirs, fixed with a test: power added with the wheel no longer cancelled the landing assist.
- 2026-12-25 Whole suite on the corrected version: 282 of 282 tests passed. Native review of 1e4b87d (resilience, reliability): approved and acknowledged; its two suggestions became tests of the hat's mapping and of a button with Shift.
- 2026-12-25 Not confirmed on the real stick: which way the wheel runs (the page can reverse it), where button 3 sits on the grip, and what buttons 17-19 are (they start without a function).
