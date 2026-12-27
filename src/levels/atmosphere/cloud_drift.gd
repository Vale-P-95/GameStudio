## The clouds of a land, one by one: each is born, grows, crosses the sky with the wind and
## dissolves, then comes back elsewhere with another shape. They lie on a flat sheet over the
## land, at height 1: a cloud `r` away stands at atan(1 / r) over the horizon and looks as large
## as its size over `r`, so those that come near rise and swell, and those that leave shrink into
## the haze. The sky shader draws them; tools/art/sky/bake_clouds.py bakes the pictures.
class_name CloudDrift
extends RefCounted

## The length of the arrays in storybook_sky.gdshader.
const MOST := 32
const SHEET := "res://assets/art/sky/clouds_%s.png"
const LIST := "res://assets/art/sky/clouds_%s.json"
## Nearer than this (heights of the sheet) a cloud would be overhead and show it is flat.
const NEAREST := 2.0
const FARTHEST := 15.0
## Share of its life in which a cloud grows, and as much in which it dissolves.
const GROWTH := 0.28
## Places tried for a new cloud: the one farthest from the others wins.
const TRIES := 2


class Cloud:
	var at := Vector2.ZERO
	var size := 1.0
	var tall := 1.0
	var lift := 1.0
	var picture := 0
	var mirrored := false
	var age := 0.0
	var life := 300.0
	var seed_of := 0.0
	## How ready it is to be there: with few clouds in the sky those of a high rank wait.
	var rank := 0.0


var clouds: Array[Cloud] = []
## Share of the clouds there now, 0-1: it swells and falls by itself.
var amount := 1.0

var _pictures: Array = []
var _rng := RandomNumberGenerator.new()
var _speed := 0.014
var _life := Vector2(260.0, 520.0)
var _sizes := Vector2(0.8, 1.5)
var _swing := 0.3
var _time := 0.0
var _phase := 0.0
var _bag: Array[int] = []
var _way := PackedVector2Array()
var _at := PackedVector4Array()
var _look := PackedVector4Array()
var _state := PackedVector2Array()


## `spec`: the `clouds` block of a day cycle. `set` (name of the pictures), `count` (at most MOST),
## `speed` (heights of the sheet in a second), `life` [shortest, longest] in seconds, `size`
## [smallest, largest] width of a heap in heights of the sheet, `swing` (0-1, how much the sky
## fills and clears by itself). The same `seed_of` gives the same sky.
func _init(spec: Dictionary, pictures: Array, seed_of: int) -> void:
	_pictures = pictures
	_rng.seed = seed_of
	_speed = float(spec.get("speed", _speed))
	_swing = float(spec.get("swing", _swing))
	var life: Array = spec.get("life", [_life.x, _life.y])
	_life = Vector2(life[0], life[1])
	var sizes: Array = spec.get("size", [_sizes.x, _sizes.y])
	_sizes = Vector2(sizes[0], sizes[1])
	_phase = _rng.randf() * TAU
	_way.resize(MOST)
	_at.resize(MOST)
	_look.resize(MOST)
	_state.resize(MOST)
	if _pictures.is_empty():
		return
	var count := clampi(int(spec.get("count", 22)), 0, MOST)
	for i in count:
		var cloud := Cloud.new()
		cloud.rank = (i + 0.5) / count
		_be_born(cloud, true)
		clouds.append(cloud)
	advance(0.0, Vector2.RIGHT)


## The pictures of a set, or none when the list is missing.
static func pictures_of(set_name: String) -> Array:
	var path := LIST % set_name
	if not FileAccess.file_exists(path):
		return []
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return read["clouds"] if read is Dictionary else []


## Carries every cloud on by `delta` seconds; `wind` is the direction on the ground (x, z).
func advance(delta: float, wind: Vector2) -> void:
	_time += delta
	# Two swells out of step: the sky fills, clears and never goes round the same way.
	var swell := 0.6 * sin(_time * 0.0131 + _phase) + 0.4 * sin(_time * 0.0047 + _phase * 2.3)
	amount = clampf(1.0 - _swing * (0.5 - 0.5 * swell), 0.0, 1.0)
	for cloud in clouds:
		cloud.at += wind * _speed * delta
		cloud.age += delta
		var away := cloud.at.length()
		if away < NEAREST * 1.25 or away > FARTHEST:
			# Overhead or lost in the haze: it goes sooner.
			_go(cloud, delta)
		if cloud.age >= cloud.life or away < NEAREST * 0.8:
			_be_born(cloud, false)
	clouds.sort_custom(
		func(a: Cloud, b: Cloud) -> bool: return a.at.length_squared() < b.at.length_squared()
	)


## 0 when it is whole, 1 when nothing is left of it.
func wear(cloud: Cloud) -> float:
	var grown := cloud.age / (cloud.life * GROWTH)
	var left := (cloud.life - cloud.age) / (cloud.life * GROWTH)
	var there := clampf(minf(grown, left), 0.0, 1.0)
	there *= smoothstep(-0.08, 0.08, amount - cloud.rank)
	there *= smoothstep(NEAREST * 0.8, NEAREST * 1.3, cloud.at.length())
	return 1.0 - smoothstep(0.0, 1.0, there)


## Hands the clouds to the sky, the nearest first.
func show_on(sky: ShaderMaterial) -> void:
	var shown := 0
	for cloud in clouds:
		var worn := wear(cloud)
		if worn >= 0.995:
			continue
		var picture: Dictionary = _pictures[cloud.picture]
		var rect: Array = picture["rect"]
		var away := cloud.at.length()
		# A young cloud is lower than the grown one it becomes.
		var tall := cloud.tall * (1.0 - 0.3 * worn) / away
		var foot := cloud.lift / away - tall * float(picture["foot"])
		_way[shown] = cloud.at / away
		_at[shown] = Vector4(cloud.size * 0.5 / away, foot, cloud.seed_of, tall)
		_look[shown] = Vector4(rect[0], rect[1], rect[2], rect[3])
		if cloud.mirrored:
			_look[shown] = Vector4(rect[0] + rect[2], rect[1], -rect[2], rect[3])
		var haze := 1.0 - exp(-away * 0.045)
		_state[shown] = Vector2(worn, haze)
		shown += 1
	sky.set_shader_parameter("cloud_way", _way)
	sky.set_shader_parameter("cloud_at", _at)
	sky.set_shader_parameter("cloud_look", _look)
	sky.set_shader_parameter("cloud_state", _state)
	sky.set_shader_parameter("cloud_count", shown)


## Starts to dissolve a cloud before its time, from the size it has now: one that was still growing
## goes back the way it came. It goes twice as fast as the others.
func _go(cloud: Cloud, delta: float) -> void:
	var grown := cloud.life * GROWTH
	cloud.age = maxf(cloud.age, cloud.life - minf(cloud.age, grown)) + delta


## A new cloud, in the emptiest of a few places. `begun`: the first sky is not all newborn.
func _be_born(cloud: Cloud, begun: bool) -> void:
	if _bag.is_empty():
		for i in _pictures.size():
			_bag.append(i)
		for i in range(_bag.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var held := _bag[i]
			_bag[i] = _bag[j]
			_bag[j] = held
	cloud.picture = _bag.pop_back()
	cloud.mirrored = _rng.randf() < 0.5
	cloud.seed_of = _rng.randf()
	cloud.life = _rng.randf_range(_life.x, _life.y)
	cloud.age = cloud.life * _rng.randf_range(GROWTH, 1.0 - GROWTH) if begun else 0.0
	var picture: Dictionary = _pictures[cloud.picture]
	var kind: String = picture["kind"]
	# Towers stand far off, where their height shows; wisps hang nearer and higher.
	var from := 2.9
	var to := 9.0
	var share := 1.5
	cloud.lift = _rng.randf_range(0.85, 1.05)
	if kind == "tower":
		from = 4.0
		to = FARTHEST * 0.8
		share = 4.2
		cloud.lift = _rng.randf_range(0.6, 0.85)
	elif kind == "wisp":
		from = 2.6
		to = 7.5
		share = 1.1
		cloud.lift = _rng.randf_range(1.05, 1.4)
	cloud.size = _rng.randf_range(_sizes.x, _sizes.y) * share
	# A long one hangs far enough not to lean across the view.
	from = clampf(cloud.size * 1.35, from, to * 0.7)
	# Never the same proportions twice.
	cloud.tall = cloud.size / float(picture["aspect"]) * _rng.randf_range(0.8, 1.2)
	var best := -1.0
	for i in TRIES:
		var angle := _rng.randf() * TAU
		var away := from * pow(to / from, _rng.randf())
		var place := Vector2.from_angle(angle) * away
		var room := INF
		for other in clouds:
			if other != cloud:
				# Seen from the land: how far apart on the sky, as shares of their widths.
				var apart := absf(angle_difference(angle, other.at.angle()))
				var rise := absf(atan(1.0 / away) - atan(1.0 / maxf(other.at.length(), 0.1))) * 2.5
				room = minf(room, Vector2(apart, rise).length())
		if room > best:
			best = room
			cloud.at = place
