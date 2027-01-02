## Two ways to make the shadows of sun and open sky lighter, each by itself, as a new game draws the
## harbour (FSR 2 at 67%): at dusk from the cliff, the gate, the quay and the headland, at noon from
## the headland alone.
##   - half the readings of the map in an edge just as wide (NarrowsPorto.half_readings);
##   - what a shadow of the open sky that stood still could save. It is not in the game: here its
##     price is taken apart, to know whether it is worth making.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_soft.tscn -- <folder> [WxH]
##   [solo_foto]
## In costi.md the saving of BEFORE comes with the sign turned: -1 means that the game saves 1 ms.
## REDRAW is the most that a still shadow could save: the light reads its map as always, but nothing
## is drawn in it. Each view also leaves pictures of the same instant in <folder>/foto and, for
## tools/misure/tremolio.py, a piece of it frame by frame in <folder>/moto.
## With `solo_foto` nothing is measured.
extends "res://tools/godot/harbour_shadows.gd"

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const Weigh := preload("res://tools/godot/harbour_weigh.gd")
const BEFORE := "ombre con metà letture (com'era prima, 16 letture)"
const REDRAW := "ridisegno dell'ombra del cielo"
const SKY_SHADOW := "ombra del cielo"
const SKY := "luce del cielo e sua ombra"
## Only in the pictures: what was tried on 29/12, with the edge a third narrower.
const NARROW := "metà letture e bordo più stretto"
const ONLY_DUSK: Array[String] = [REDRAW, SKY_SHADOW, SKY]
const VIEWS: Array[String] = ["rupe_a", "porta", "banchina", "promontorio"]
const NOON_VIEW := "promontorio"
const LAPS := 3
## Frames FSR 2 takes to build a still picture.
const STILL := 40

var _only_pictures := false
var _done: Dictionary[String, bool] = {}


## The edge with half the readings and no more blur than before.
class Narrow:
	var level: NarrowsPorto
	var on := false:
		set(value):
			on = value
			level.call(&"_filter_shadows")
			if value:
				level.sun.shadow_blur /= NarrowsPorto.SAME_EDGE
				(level.get_node(^"OpenSky") as OpenSky).shadow_blur /= NarrowsPorto.SAME_EDGE


func _ready() -> void:
	_scene = ZONE
	_only_pictures = OS.get_cmdline_user_args().has("solo_foto")
	super()


func _open_level() -> void:
	await super()
	# The harbour asks the options, not the screen, whether FSR 2 is there.
	GameSession.graphics.upscaler = GraphicsSettings.Upscaler.TEMPORAL
	# Without the open sky it would take the evening for the night, and read 32 times.
	var sky := _level.get_node(^"OpenSky") as OpenSky
	sky.visibility_changed.disconnect(Callable(_level, &"_filter_shadows"))


func _find_voices() -> void:
	var sky := _level.get_node(^"OpenSky") as OpenSky
	_say(BEFORE, [[_level, &"half_readings", false]])
	_say(REDRAW, [[sky, &"shadow_caster_mask", 0]])
	_say(SKY_SHADOW, [[sky, &"shadow_enabled", false]])
	_say(SKY, [[sky, &"visible", false]], [sky])


func _worst_spots() -> Array[Vector4]:
	var known: Array[Vector4] = []
	for view in VIEWS:
		known.append(Weigh.VIEWS[view])
	var spots := _standing(known)
	if spots.size() != known.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), known.size()])
	return spots


## harbour_cost adds the quay, which is already here.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots.slice(0, VIEWS.size())


func _is_asked(light: String, spot: Vector4) -> bool:
	var noon: Vector4 = Weigh.VIEWS[NOON_VIEW]
	return light == "narrows_dusk" or Vector2(spot.x - noon.x, spot.z - noon.z).length() < 1.0


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _only_pictures or _done.has(view) or not _is_asked(light, spot):
		return
	_done[view] = true
	# The clock has moved since the last view: the filter is chosen again for this hour.
	_level.call(&"_filter_shadows")
	for lap in 1 if _software else LAPS:
		for title in _voices:
			if light == "narrows_dusk" or not title in ONLY_DUSK:
				await _measure(light, spot, WHOLE)
				await _without(light, spot, title)
		await _measure(light, spot, WHOLE)


func _compare(light: String, spot: Vector4) -> void:
	if not _is_asked(light, spot):
		return
	_level.call(&"_filter_shadows")
	get_tree().paused = true
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	var place := "%s_%s" % [light, spot_name(spot)]
	var narrow := Narrow.new()
	narrow.level = _level
	var ways: Dictionary[String, Array] = {
		"8 letture, bordo largo": [],
		"16 letture (prima)": [_level, &"half_readings", false],
		"16 letture di nuovo": [_level, &"half_readings", false],
		"8 letture, bordo stretto": [narrow, &"on", true],
		NONE: [_level.sun, &"shadow_enabled", false],
	}
	if light == "narrows_dusk":
		ways["senza ombra del cielo"] = [_level.get_node(^"OpenSky"), &"shadow_enabled", false]
	for title in ways:
		var change := ways[title]
		var before: Variant = null
		if not change.is_empty():
			before = change[0].get(change[1])
			change[0].set(change[1], change[2])
		await _photograph(place, title)
		await _film(place, title, false)
		if not change.is_empty():
			change[0].set(change[1], before)
	Engine.time_scale = pace
	get_tree().paused = false


func _photograph(place: String, title: String) -> void:
	_level.get_node(^"DayNightCycle").call(&"_fit_shadows", _level.sun, _camera)
	await _frames(4 if _software else STILL)
	await RenderingServer.frame_post_draw
	var folder := _folder.path_join("foto").path_join(place)
	DirAccess.make_dir_recursive_absolute(folder)
	get_viewport().get_texture().get_image().save_png(
		folder.path_join(title.validate_filename() + ".png")
	)
