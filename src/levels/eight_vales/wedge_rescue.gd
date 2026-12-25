## Frees Wren from the crevices between the sculpted walls of the Eight Vales and the steep ground
## behind them, where she hangs without a floor and cannot jump. It remembers where she last stood
## and, when she has not moved for a moment with nothing under her feet, gives one of those places
## back. Design: eight-vales-level-design.md, the gorge is walked, never a trap.
extends RefCounted

var _settings: Dictionary
var _places: Array[Vector3] = []
var _anchor := Vector3.INF
var _still := 0.0
var _since_place := 0.0
var _on_floor_for := 0.0
var _since_rescue := INF
var _rescued_from := Vector3.INF


## `settings` as in eight_vales_rescue.json.
func _init(settings: Dictionary) -> void:
	_settings = settings


## One physics frame. `unaided` is false while a move holds her in the air by design (a ledge).
## Returns true when she is wedged and has to be moved to `refuge()`.
func is_wedged(delta: float, at: Vector3, on_floor: bool, unaided: bool) -> bool:
	_since_rescue += delta
	_since_place += delta
	if not unaided:
		_anchor = Vector3.INF
		return false
	# Only a floor held for a while is a place to come back to: a crevice makes it flicker.
	_on_floor_for = _on_floor_for + delta if on_floor else 0.0
	if _on_floor_for >= float(_settings["steady_floor_s"]):
		_remember(at)
	if not _anchor.is_finite() or at.distance_to(_anchor) > float(_settings["still_radius_m"]):
		_anchor = at
		_still = 0.0
	elif not on_floor:
		# Time on the floor does not count but forgets nothing: a wedged hero flickers on it.
		_still += delta
	return not on_floor and _still >= float(_settings["stuck_seconds"])


## The newest remembered place well away from `from`; `fallback` when there is none, or when the
## last rescue was from this same spot a moment ago.
func refuge(from: Vector3, fallback: Vector3) -> Vector3:
	var again := (
		_since_rescue < float(_settings["repeat_seconds"])
		and from.distance_to(_rescued_from) < float(_settings["away_m"])
	)
	_since_rescue = 0.0
	_rescued_from = from
	_anchor = Vector3.INF
	if again:
		_places.clear()
		return fallback
	for i in range(_places.size() - 1, -1, -1):
		if _places[i].distance_to(from) >= float(_settings["away_m"]):
			var place := _places[i]
			_places.resize(i + 1)
			return place
	return fallback


func _remember(at: Vector3) -> void:
	if _since_place < float(_settings["remember_every_s"]):
		return
	if not _places.is_empty() and _places[-1].distance_to(at) < 1.0:
		return
	_since_place = 0.0
	_places.append(at)
	if _places.size() > int(_settings["remembered"]):
		_places.pop_front()
