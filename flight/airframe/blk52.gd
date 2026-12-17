extends RefCounted
## Mirrored wing stations followed by independent intake pods. Order defines save bits.
const Pack := preload("res://flight/airframe/us_pack.gd")
const POD_SCENE := "res://models/local/falcon_blk52_pods.glb"
const PODS := [["ASQ213", "ASQ-213", KEY_N], ["Sniper", "Sniper", KEY_M]]
const MIDDLE_FORWARD := .865
const INNER_FORWARD := .70
const ADAPTER_DROP := .272
const ADAPTER_SEATS := {"GBU24": .265, "AGM88": .130, "AGM65": .147}
const LABELS := {
	"AIM9X": "AIM-9X", "AIM120": "AIM-120", "AIM7": "AIM-7", "GBU24": "GBU-24",
	"AGM88": "AGM-88", "AGM65": "AGM-65", "Tank": "Tanks ×2",
}
# Choices: node name, model code, shortcut, distance below the rail in metres.
# Forward offsets follow the inclined rails. Tank meshes retain their donor pose.
const STATIONS := [
	{"rail": "Wingtips", "choices": [
		["OuterA", "AIM9X", KEY_Q, 0],
		["OuterB", "AIM120", KEY_A, 0]]},
	{"rail": "Outer", "forward": .781, "choices": [
		["OuterAim9", "AIM9X", KEY_W, .064],
		["OuterAim120", "AIM120", KEY_S, .111],
		["OuterAim7", "AIM7", KEY_X, .1215]]},
	{"rail": "Middle", "forward": MIDDLE_FORWARD, "choices": [
		["MiddleGbu24", "GBU24", KEY_E, ADAPTER_SEATS.GBU24],
		["MiddleAgm88", "AGM88", KEY_D, ADAPTER_SEATS.AGM88],
		["MiddleAgm65", "AGM65", KEY_C, ADAPTER_SEATS.AGM65]]},
	{"rail": "Inner", "forward": INNER_FORWARD, "choices": [
		["InnerTanks", "Tank", KEY_K, 0],
		["InnerGbu24", "GBU24", KEY_R, .273],
		["InnerAgm88", "AGM88", KEY_H, .1385],
		["InnerAgm65", "AGM65", KEY_B, .152]]},
]
# Validate the full saved mask even when this installation lacks the optional artwork.
static var kit := _make_kit(true)
static var wing_kit := _make_kit(false)


static func _make_kit(with_pods: bool) -> Dictionary:
	var result := {"name": "Falcon52", "parts": [], "shortcuts": [], "labels": [],
		"headings": {}, "cells": [], "groups": []}
	for column in STATIONS.size():
		var station: Dictionary = STATIONS[column]
		var first: int = result.parts.size()
		result.headings[first] = station.rail.to_upper()
		var mask: int = ((1 << station.choices.size()) - 1) << first
		for row in station.choices.size():
			var choice: Array = station.choices[row]
			result.parts.append(choice[0])
			result.labels.append(LABELS[choice[1]])
			result.shortcuts.append(choice[2])
			result.cells.append(Vector2(column, row))
			result.groups.append(mask)
	if with_pods:
		result.headings[result.parts.size()] = "PODS"
		for row in PODS.size():
			var pod: Array = PODS[row]
			result.groups.append(1 << result.parts.size())
			result.parts.append(pod[0])
			result.labels.append(pod[1])
			result.shortcuts.append(pod[2])
			result.cells.append(Vector2(STATIONS.size(), row))
	result.shortcuts.append(KEY_0)
	result.labels.append("Clean")
	result.cells.append(Vector2(0, 3))
	return result


static func from_legacy(mask: int) -> int:
	# Keep existing choices on their original rails. The retired outer AGM-88
	# moves to the first free compatible station, never displacing a tank.
	var result := mask & 3
	if mask & 4:
		result |= 1 << 4
	if mask & 16:
		result |= 1 << 7
	if mask & 32:
		result |= 1 << 5
	if mask & 64:
		result |= 1 << 8
	if mask & 8:
		if not (mask & 48):
			result |= 1 << 6
		elif not (mask & 64):
			result |= 1 << 10
	return result


static func _lower_adapter(source: Mesh) -> ArrayMesh:
	# The converter joins the 5,679-triangle launcher to the 4,558-triangle
	# saddle. Identify it by geometry rather than assuming material order.
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var indices = arrays[Mesh.ARRAY_INDEX]
		if indices != null and indices.size() == 5679 * 3:
			var adapter := ArrayMesh.new()
			adapter.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			adapter.surface_set_material(0, source.surface_get_material(surface))
			return adapter
	return null


static func _fit_pods(jet: Node3D) -> void:
	if not ResourceLoader.exists(POD_SCENE):
		return
	var scene := load(POD_SCENE) as PackedScene
	if not scene:
		return
	var source := scene.instantiate()
	for choice in PODS:
		var part := source.get_node_or_null(choice[0]) as MeshInstance3D
		if not part or not part.mesh:
			source.free()
			return
	for choice in PODS:
		var part := source.get_node(choice[0]) as MeshInstance3D
		part.hide()
		part.owner = null
		part.reparent(jet, false)
	source.free()


static func fit(jet: Node3D, rails: Node3D) -> void:
	_fit_pods(jet)
	var axis := Basis(Vector3.RIGHT, -deg_to_rad(2.5))
	var adapters := {}
	for side in ["Port", "Starboard"]:
		adapters[side] = _lower_adapter(rails.get_node("Middle" + side).mesh)
	for column in range(1, STATIONS.size()):
		var station: Dictionary = STATIONS[column]
		for choice in station.choices:
			var pair := Node3D.new()
			pair.name = choice[0]
			pair.hide()
			jet.add_child(pair)
			for side in ["Port", "Starboard"]:
				var source := rails.get_node(station.rail + side) as MeshInstance3D
				var mount := Node3D.new()
				mount.name = side
				mount.position = source.position
				pair.add_child(mount)
				var pylon := MeshInstance3D.new()
				pylon.name = "Pylon"
				pylon.mesh = source.mesh
				mount.add_child(pylon)
				if choice[1] == "Tank":
					var tank := MeshInstance3D.new()
					tank.name = "Tank"
					tank.mesh = rails.get_node("Tank" + side).mesh
					mount.add_child(tank)
				else:
					var item := Pack.item(choice[1])
					var drop: float = choice[3]
					if station.rail == "Inner" and adapters[side]:
						var adapter := MeshInstance3D.new()
						adapter.name = "Adapter"
						adapter.mesh = adapters[side]
						# Keep the middle rail's seating while preserving the inner fore/aft position.
						adapter.position = axis * Vector3(0, -ADAPTER_DROP, MIDDLE_FORWARD - INNER_FORWARD)
						mount.add_child(adapter)
						drop = ADAPTER_DROP + ADAPTER_SEATS[choice[1]]
					item.position = axis * Vector3(0, -drop, -station.forward)
					item.basis = axis * item.basis
					mount.add_child(item)
