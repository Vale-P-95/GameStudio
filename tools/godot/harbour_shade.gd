## What the ambient occlusion of the harbour costs and where: with the shade of the game
## (NearShade), with the one of the engine as it was before, without any, and without any but with
## the normals the engine writes for its own. Headland and pinewood, as a new game draws them (FSR
## 2 at 67%). It also saves the pictures of the two shades, the same instant, to set side by side.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_shade.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk]
## In costi.md the saving of "com'era prima" comes with the sign turned.
extends "res://tools/misure/zona_costo.gd"

const ENGINE := "occlusione leggera, al suo posto quella del motore (com'era prima)"
const NONE := "occlusione ambientale"
const NORMALS := "occlusione ambientale, ma con le normali"
## The same places as harbour_lighter: headland and pinewood.
const PLACES: Array[Vector4] = [
	Vector4(-24.0, 23.1, -49.7, 4.939),
	Vector4(79.8, 24.0, -60.0, PI / 2.0),
]
const LAPS := 5
## Frames FSR 2 takes to build a still picture.
const STILL := 30

var _done: Dictionary[String, bool] = {}
var _shade: NearShade
var _normals := CompositorEffect.new()


func _open_level() -> void:
	await super()
	_whole_scale = QUALITY_SCALE
	_rebuild(true)


func _find_voices() -> void:
	var node := _level.get_node(^"WorldEnvironment") as WorldEnvironment
	_shade = NearShade.of(node)
	if _shade == null:
		_fail("il gioco non usa NearShade: niente da confrontare")
		return
	# It does nothing: it only asks the engine for the normals.
	_normals.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
	_normals.needs_normal_roughness = true
	_normals.enabled = false
	node.compositor.compositor_effects += [_normals]
	_say(ENGINE, [[_shade, &"enabled", false], [_level.environment, &"ssao_enabled", true]])
	_say(NONE, [[_shade, &"enabled", false]])
	_say(NORMALS, [[_shade, &"enabled", false], [_normals, &"enabled", true]])


func _worst_spots() -> Array[Vector4]:
	var spots := _standing(PLACES)
	if spots.size() != PLACES.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), PLACES.size()])
	return spots


## harbour_cost would add the quay.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots.filter(func(at: Vector4) -> bool: return at.y > QUAY_SPOT.y + 5.0)


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _done.has(view):
		return
	_done[view] = true
	for lap in 1 if _software else LAPS:
		await super(light, spot)


## The two shades and none, with FSR 2 and at full size with smoothed edges.
func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	Engine.time_scale = 0.0
	for rebuilt: bool in [true, false]:
		_rebuild(rebuilt)
		var title := "%s_%s_%s" % [light, spot_name(spot), "fsr2" if rebuilt else "nativa"]
		await _keep(title + "_nuova")
		await _keep(title + "_nuova_di_nuovo")
		_shade.enabled = false
		await _keep(title + "_senza")
		_level.environment.ssao_enabled = true
		await _keep(title + "_motore")
		_level.environment.ssao_enabled = false
		_shade.enabled = true
	_rebuild(true)
	Engine.time_scale = 1.0
	get_tree().paused = false


func _keep(title: String) -> void:
	await _frames(4 if _software else STILL)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_folder.path_join(title + ".png"))
