## The harbour as it is played today (narrows_zone.tscn) and what the smoke of the tower costs, at
## full size and rebuilt by FSR 2 at 67%, as a new game draws it.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_today.tscn
##   -- <folder> [WxH] [punti=costi.json]
## It stands in the four places of the earlier runs, to be set beside them, on the gallery of the
## tower before the fire, and in the three dearest places it finds. With `punti=` it stands where an
## earlier run stood. Every view is drawn three times over; costi.json also tells the video memory
## of the pictures of the smoke.
extends "res://tools/misure/zona_costo.gd"

const SMOKE := "fumo della torre"
const SMOKE_NODES: Array[NodePath] = [^"Torre/SmokeInside", ^"Torre/SmokeOutside"]
const LAPS := 3
## The places of docs/misure: bridge, lookout of the bridge, gate, quay. Then the gallery.
const KNOWN: Array[Vector4] = [
	Vector4(-12.0, 23.4, -52.0, PI / 2.0),
	Vector4(3.9, 23.4, -52.1, 1.623),
	Vector4(25.5, 5.4, -12.9, PI),
	QUAY_SPOT,
	Vector4(-2.7, 17.9, -4.0, PI / 2.0),
]

## Views already drawn LAPS times: the second turn of harbour_cost has nothing to add.
var _done: Dictionary[String, bool] = {}


func _find_voices() -> void:
	var changes: Array = []
	for path in SMOKE_NODES:
		var smoke := _level.get_node_or_null(path)
		if smoke == null:
			_fail("manca %s" % path)
		else:
			changes.append([smoke, &"visible", false])
	_say(SMOKE, changes)


func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	# They come from an earlier run with everything in them.
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("punti="):
			return spots
	var all := _standing(KNOWN)
	if all.size() != KNOWN.size():
		_fail("terra trovata in %d posti noti su %d" % [all.size(), KNOWN.size()])
	for spot in spots:
		if all.all(func(at: Vector4) -> bool: return _place(at).distance_to(_place(spot)) > 1.0):
			all.append(spot)
	return all


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _done.has(view):
		return
	_done[view] = true
	for lap in LAPS:
		await super(light, spot)


func _write() -> void:
	if not _found.has("memoria_fumo_mb"):
		_found["memoria_fumo_mb"] = snappedf(smoke_memory(), 0.1)
	super()


## The video memory of the pictures of the smoke (MB).
static func smoke_memory() -> float:
	var bytes := 0
	for pictures: TextureLayered in SmokeColumn.FIRE + SmokeColumn.VENT:
		bytes += pictures.get_layer_data(0).get_data().size() * pictures.get_layers()
	return bytes / MB
