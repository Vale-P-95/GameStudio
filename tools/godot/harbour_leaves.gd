## What the lighter leaves of the harbour save, each way by itself: the wind worked out in the
## world, the pictures of the leaves read less finely under FSR 2, no relief from the second level.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_leaves.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk] [prova]
## Every voice takes one of them back to how it was: its saving comes with the sign turned.
## <folder>/foto holds each view with the world stopped: as it was (`prima`, twice: what changes
## between the two is noise), with one way alone and with all (`dopo`). <folder>/moto holds the same
## while the camera slides at a walk. tools/misure/foglie_confronto.py reads both.
extends "res://tools/godot/harbour_lighter.gd"

const Variants := preload("res://tools/godot/leaf_variants.gd")
const LEAF_VIEWS: Array[String] = ["promontorio", "rupe_a", "pineta"]
const WIND := "COM'ERA conto inutile nel vento"
const READING := "COM'ERA immagini lette più fini"
const RELIEF := "COM'ERA rilievo dal secondo livello"
const EVERYTHING := "COM'ERA tutto"
## The pictures, and what each of them still draws as it was.
const SHOTS: Dictionary[String, Array] = {
	"prima": [WIND, READING, RELIEF],
	"prima2": [WIND, READING, RELIEF],
	"vento": [READING, RELIEF],
	"lettura": [WIND, RELIEF],
	"rilievo": [WIND, READING],
	"dopo": [],
}
## One way alone changes the picture only by rounding: it is not filmed.
const FILMED: Array[String] = ["prima", "lettura", "rilievo", "dopo"]
## FSR 2 goes on sharpening a still picture for some hundred frames, and looks at it from PLACES in
## turn: taken sooner, or from another place, the same picture would not be the same.
const PLACES := 17
const SETTLED := 204
## Frames the camera is already on its way when the first is kept.
const AHEAD := 34
const FILM := 16
## How far the camera slides between two frames (m): a walk at 60 frames a second.
const WALK := 0.023
## The piece of the picture that is filmed, as shares of the whole.
const PIECE := Rect2(0.25, 0.35, 0.5, 0.5)


## How finely the leaves are read, as something a voice can change.
class Reading:
	var fine := 0.0:
		set(value):
			fine = value
			RenderingServer.global_shader_parameter_set(ShorePlants.SHARPNESS, value)


var _reading := Reading.new()
## The shader the game gives to each material of leaves.
var _given: Dictionary[ShaderMaterial, Shader] = {}
var _ready_made: Dictionary[String, bool] = {}


func _open_level() -> void:
	await super()
	# The plants look at how the picture is rebuilt once a frame, and change their needles by it.
	await _frames(SETTLE)


func _find_voices() -> void:
	for leaves in Variants.leaves_under(_level):
		_given[leaves] = leaves.shader
	_say(WIND, _as_before([WIND]))
	_say(READING, _as_before([READING]))
	_say(RELIEF, _as_before([RELIEF]))
	_say(EVERYTHING, _as_before([WIND, READING, RELIEF]))
	if not _absent.is_empty():
		_fail("niente da confrontare per %s" % ", ".join(_absent))


## The changes that take the ways in `back` to how they were, and leave the others.
func _as_before(back: Array) -> Array:
	var changes: Array = []
	if back.has(READING):
		changes.append([_reading, &"fine", 1.0])
	for leaves in _given:
		var worn := _given[leaves]
		if back.has(RELIEF):
			worn = Variants.WITH_RELIEF.get(worn, worn)
		if back.has(WIND):
			worn = Variants.with_old_wind(worn)
		if worn != _given[leaves]:
			changes.append([leaves, &"shader", worn])
	return changes


func _worst_spots() -> Array[Vector4]:
	var known: Array[Vector4] = []
	for view in LEAF_VIEWS:
		known.append(Weigh.VIEWS[view])
	var spots := _standing(known)
	if spots.size() != known.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), known.size()])
	return spots


## Every voice is drawn in a view before it is measured there: its shaders would be made ready in
## the meantime.
func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if not _ready_made.has(view):
		_ready_made[view] = true
		for title in _voices:
			var before := _change(_voices[title])
			await _frames(1 if _software else WARM_UP)
			_take_back(_voices[title], before)
	await super(light, spot)


func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	var there := _camera.global_transform
	for shot in SHOTS:
		var changes := _as_before(SHOTS[shot])
		var before := _change(changes)
		var title := "%s_%s" % [light, spot_name(spot)]
		await _photograph(title, shot)
		if shot in FILMED:
			await _film(title, shot, there)
		_camera.global_transform = there
		_take_back(changes, before)
	Engine.time_scale = pace
	get_tree().paused = false


func _photograph(title: String, shot: String) -> void:
	var folder := _folder.path_join("foto").path_join(title)
	DirAccess.make_dir_recursive_absolute(folder)
	await _frames(1 if _software else SETTLED)
	if _software:
		return
	while Engine.get_frames_drawn() % PLACES != 0:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(folder.path_join(shot + ".png"))


func _film(title: String, shot: String, there: Transform3D) -> void:
	var folder := _folder.path_join("moto").path_join(title).path_join(shot)
	DirAccess.make_dir_recursive_absolute(folder)
	for i in range(0 if _software else -AHEAD, 3 if _software else FILM):
		_camera.global_transform = there.translated(there.basis.x * WALK * i)
		await get_tree().process_frame
		if _software:
			continue
		await RenderingServer.frame_post_draw
		if i >= 0:
			var whole := get_viewport().get_texture().get_image()
			var size := Vector2(whole.get_size())
			var piece := Rect2i(Vector2i(PIECE.position * size), Vector2i(PIECE.size * size))
			whole.get_region(piece).save_png(folder.path_join("%02d.png" % i))


## Makes `changes`, and returns what was there.
static func _change(changes: Array) -> Array:
	var before: Array = []
	for change: Array in changes:
		before.append(change[0].get(change[1]))
		change[0].set(change[1], change[2])
	return before


static func _take_back(changes: Array, before: Array) -> void:
	for i in changes.size():
		changes[i][0].set(changes[i][1], before[i])
