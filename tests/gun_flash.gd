extends "res://tests/lighting.gd"

const Flash := preload("res://flight/gunnery/flash.gd")
const Rounds := preload("res://flight/gunnery/rounds.gd")

func test() -> void:
	root.add_child(screen)
	var fx := Flash.new()
	var camera := Camera3D.new()
	screen.add_child(fx)
	screen.add_child(camera)
	var gun := Rounds.new()
	gun.reset("Warthog")
	fx.fit(gun)
	var trace := func(_a, _b, _start, _end): return {}
	var pose := Transform3D.IDENTITY
	for i in 12:
		gun.step(1.0/60, pose, Vector3.ZERO, true, trace, Callable())
	fx.present(gun, gun.elapsed, pose, camera, false, 1, true)
	check(fx.tracers.mesh.get_surface_count()==1, "Single tracer batch")
	check(fx.lamp.light_energy > 0 and fx.rotor.visible, "Lit rotary cannon")
	var angle := fx.rotor.rotation.z
	var voice := fx.sound.stream
	fx.present(gun, .09, pose, camera, true, 0, true)
	check(fx.rotor.rotation.z != angle and fx.sound.stream != voice, "Animated barrels and cockpit mix")
	fx.present(gun, 0, pose, camera, false, 0, false)
	check(not fx.sound.playing, "Mute frozen footage")
	gun.reset("Falcon")
	fx.fit(gun)
	fx.present(gun, 0, pose, camera, false, 0, false)
	check(not fx.rotor.visible and not fx.lamp.light_energy and not fx.tracers.mesh.get_surface_count(),
		"Switch discards old tracers, barrel and illumination")
	await create_timer(.14).timeout
	print("Cannon flash: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
