# PROTOTYPE - NOT FOR PRODUCTION
## Spray where the waves break on the rocks: LocalAir (`../vapore/`) with a source at every place
## written in the file of the land. Each one breathes with a wave of its own; those far from the
## eye are still, so the few puffs go where they are seen.
extends RefCounted

const KIND := "sea_spray"
const TYPES := "data/spray.json"

## The LocalAir: whoever draws calls its `update`.
var air: RefCounted
var _spec: Dictionary = {}
var _ids: Array[int] = []
var _places: Array[Vector3] = []
var _time := 0.0


## `spec` is the block "spray" of the file of the land, `level` the height of the sea.
func setup(script: GDScript, spec: Dictionary, level: float) -> bool:
	_spec = spec
	air = script.new()
	var folder := (get_script() as Script).resource_path.get_base_dir()
	if not air.call("load_types", folder.path_join(TYPES)):
		return false
	for spot: Array in spec["places"]:
		_places.append(Vector3(spot[0], level, spot[1]))
		_ids.append(air.call("add_source", KIND, _places[-1], 0.0))
	return true


## One frame of the game; `state` is the last reading of `AirSettings.read`.
func drive(delta: float, eye: Vector3, state: Dictionary) -> void:
	_time += delta
	air.set("gain", float(_spec["gain"]))
	var near := _nearest(eye)
	for i in _ids.size():
		var strength := 0.0
		if i in near:
			var turn := _time / float(_spec["wave_s"]) + i * 0.377
			strength = pow(0.5 + 0.5 * sin(TAU * turn), 3.0) * 2.0
		air.call("set_source", _ids[i], _places[i], strength)
	var wind: Vector2 = state["wind"]
	air.call("advance", delta, eye, Vector3(wind.x, 0.0, wind.y), state["to_sun"])


## Only the closest rocks: the puffs that can live at once are few.
func _nearest(eye: Vector3) -> Array[int]:
	var found: Array[int] = []
	for i in _places.size():
		if _places[i].distance_to(eye) < float(_spec["reach_m"]):
			found.append(i)
	found.sort_custom(
		func(a: int, b: int) -> bool:
			return _places[a].distance_squared_to(eye) < _places[b].distance_squared_to(eye)
	)
	return found.slice(0, int(_spec["most"]))
