## The lightening trials of the harbour, one change at a time: what each saves and what it changes
## in the picture. It is harbour_cost (same lights, Wren with her weapons, 2560x1440) with other
## voices, and it also stands inside every lit room.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_trials.tscn -- <folder> [WxH]
##   [punti=costi.json]
## In costi.md the row "tutto acceso" is the game as it is, but with occlusion culling on. In the
## other rows "Risparmio ms" is what the change saves; in "senza occlusion culling" read its sign
## turned (a negative number is what culling saves). The voices of harbour_cost (shadows of the sun,
## of the open sky and of the lamps, the sea...) are measured by harbour_cost itself.
## For each view it writes the picture of each change beside the one without it, of the very same
## instant, and counts the points that differ. Look at them before believing a saving. The fire that
## stands still does not show in a still picture: it has to be judged moving.
extends "res://tools/godot/harbour_cost.gd"

const Occluders := preload("res://tools/godot/harbour_occluders.gd")
const CULLING := "occlusion culling"
const FAR_SHADOWS := "ombre del sole oltre 90 m"
const MOVING_FIRE := "ombra del focolare in movimento"
const FULL_FILTER := "filtro delle ombre pieno"
const NEAR_REACH := 90.0

var _seen: Array[Dictionary] = []


## The filter of the shadows is not a property of anything: this makes it one.
class Filter:
	var level: Node
	var lower := false:
		set(value):
			lower = value
			if not value:
				level.call(&"_filter_shadows")
				return
			var dusk: bool = level.get_node("OpenSky").visible
			RenderingServer.directional_soft_shadow_filter_set_quality(
				(
					RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
					if dusk
					else RenderingServer.SHADOW_QUALITY_SOFT_HIGH
				)
			)


func _open_level() -> void:
	await super()
	var holder := Node3D.new()
	holder.name = "TrialOccluders"
	_level.add_child(holder)
	var made := Occluders.add(holder, _solid_meshes())
	_found["occlusori"] = made
	print("HARBOUR|OCCLUDERS|%s" % JSON.stringify(made))
	if made["occlusori"] == 0:
		_fail("nessun occlusore: la prova dell'occlusion culling non dice niente")
	get_viewport().use_occlusion_culling = true


## The opaque shapes that hide: the grey pieces, the shadow shapes of the finished corners and of
## the rooms (walls and roofs made simple) and the far rocks of the cliff. Plants stay out: their
## shadow shapes are fuller than what is seen.
func _solid_meshes() -> Array:
	var meshes: Array = _level.find_children("Drawn_*", "MeshInstance3D", false, false)
	var makers: Array = _level.find_children("*", "FinishedCorner", false, false)
	makers.append_array(_level.find_children("*", "LitRoom", false, false))
	for maker: Node in makers:
		for drawn: MeshInstance3D in maker.find_children("*", "MeshInstance3D", true, false):
			if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
				meshes.append(drawn)
	var rocks := _level.get_node_or_null("HarbourShore/Rocks")
	if rocks != null:
		for drawn: MeshInstance3D in rocks.find_children("*", "MeshInstance3D", true, false):
			if drawn.visibility_range_begin > 0.0:
				meshes.append(drawn)
	return meshes


func _find_voices() -> void:
	_say(CULLING, [[get_viewport(), &"use_occlusion_culling", false]])
	_say(FAR_SHADOWS, [[_level.sun, &"directional_shadow_max_distance", NEAR_REACH]])
	var fires: Array = []
	for fire in _level.find_children("*", "RoomFire", true, false):
		fires.append([fire, &"sway", 0.0])
	_say(MOVING_FIRE, fires)
	var filter := Filter.new()
	filter.level = _level
	_say(FULL_FILTER, [[filter, &"lower", true]])


## The dearest points of the routes, and the middle of every lit room.
func _worst_spots() -> Array[Vector4]:
	var spots := await super()
	var rooms: Array[Vector4] = []
	for room: LitRoom in _level.find_children("*", "LitRoom", false, false):
		var middle := room.transform * room.inside.get_center()
		var low := (room.transform * room.inside.position).y
		rooms.append(Vector4(middle.x, low, middle.z, 0.0))
	spots.append_array(_standing(rooms))
	return spots


## Instead of the FSR 2 pair: each change and the game as it is, at the very same instant.
func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	var name_of := "%s_%s" % [light, spot_name(spot)]
	var as_it_is := await _picture()
	_pictures[name_of + "_com_e"] = as_it_is
	for title: String in _voices:
		var changes := _voices[title]
		var before: Array = []
		for change: Array in changes:
			before.append(change[0].get(change[1]))
			change[0].set(change[1], change[2])
		var picture := await _picture()
		for i in changes.size():
			changes[i][0].set(changes[i][1], before[i])
		_pictures["%s_senza %s" % [name_of, title]] = picture
		var points := Occluders.different(as_it_is, picture)
		_seen.append({"vista": name_of, "voce": title, "punti_diversi": points})
		print("HARBOUR|IMAGE|%s|%s|%d punti diversi" % [name_of, title, points])
	_found["immagini"] = _seen
	get_tree().paused = false


## The picture now, after the shadows of the sun have been fitted to what they reach.
func _picture() -> Image:
	_level.get_node("DayNightCycle").call(&"_fit_shadows", _level.sun, _camera)
	await _frames(3 if _software else WARM_UP)
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()
