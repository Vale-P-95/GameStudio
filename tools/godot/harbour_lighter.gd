## The heaviest views of the harbour, headland and pinewood, drawn as a new game draws them (FSR 2
## at 67%): what each thing that was made lighter there saves, and what the rest still costs.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_lighter.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk] [insieme]
## Every voice of costi.md is taken away in turn. Without one of LIGHTER the picture is drawn as it
## was before: its saving comes with the sign turned. With `insieme` only the whole views.
extends "res://tools/misure/zona_costo.gd"

const Weigh := preload("res://tools/godot/harbour_weigh.gd")
## Each voice, and all of them together as it was before.
const BEFORE := "nessun alleggerimento (com'era prima)"
const GRASS := "ombre leggere dell'erba"
const ROOMS := "stanze lontane leggere"
const ROCKS := "rocce lontane leggere"
## The trees: how much they cost, pines and the others.
const PINES := "tutti i pini"
const TREES := "corbezzoli, lecci e Hawserwood"
const SHARP := "aghi a bordo netto"
const STILL := "vento spento sulle piante lontane"
const PINE_NODES: Array[NodePath] = [^"HarbourShore/Pines", ^"PinetaAlberi"]
const VIEWS: Array[String] = ["promontorio", "pineta"]
const LAPS := 3

## Views already drawn LAPS times: the second turn of harbour_cost has nothing to add.
var _done: Dictionary[String, bool] = {}


func _open_level() -> void:
	await super()
	_whole_scale = QUALITY_SCALE
	_rebuild(true)


func _find_voices() -> void:
	super()
	# Nothing to smooth here but by FSR 2, and no other size to try.
	for title in ["antialiasing", "pini", FEWER, MORE_PLACES, BED_OUT]:
		_voices.erase(title)
	var grass: Array = []
	var rooms: Array = []
	var rocks: Array = []
	var needles: Array = []
	var still: Array = []
	for one in _level.find_children("*", "", true, false):
		if one is ShorePlants:
			grass.append([one, &"middle_lightened", false])
			needles.append([one, &"sharp_needles", false])
		elif one is LitRoom:
			rooms.append([one, &"lightened", false])
	for rock in Weigh.rocks_of(_level):
		rocks.append([rock, &"lod_bias", Weigh.WHOLE_ROCK])
	for leaves in ShorePlants.still_leaves():
		still.append([leaves, &"shader", ShorePlants.LEAVES])
	_say(GRASS, grass)
	_say(SHARP, needles)
	_say(STILL, still)
	_say(ROOMS, rooms)
	_say(ROCKS, rocks)
	_say(BEFORE, grass + needles + still + rooms + rocks)
	_say("interni delle stanze", _rooms_hidden())
	var pines: Array = []
	for path in PINE_NODES:
		pines.append([_level.get_node(path), &"visible", false])
	_say(PINES, pines)
	_say(TREES, [[_level.get_node(^"HarbourShore/TrialTrees"), &"visible", false]])


func _rooms_hidden() -> Array:
	return (
		_level
		. find_children("*", "", true, false)
		. filter(func(one: Node) -> bool: return one is LitRoom)
		. map(func(room: Node) -> Array: return [room, &"visible", false])
	)


func _worst_spots() -> Array[Vector4]:
	var known: Array[Vector4] = []
	for view in VIEWS:
		known.append(Weigh.VIEWS[view])
	var spots := _standing(known)
	if spots.size() != known.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), known.size()])
	return spots


## Only the two views: harbour_cost would add the quay.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots.filter(func(at: Vector4) -> bool: return at.y > QUAY_SPOT.y + 5.0)


## There is no other picture to set beside this one.
func _compare(_light: String, _spot: Vector4) -> void:
	pass


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _done.has(view):
		return
	_done[view] = true
	for lap in LAPS:
		await super(light, spot)
