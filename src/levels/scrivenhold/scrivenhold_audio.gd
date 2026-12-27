## The voices of Scrivenhold: the two fountains, the two floors of the market and
## the bell of the clock tower, which counts the hours of the day.
class_name ScrivenholdAudio
extends Node3D

const BED := "res://audio/ambience/amb_%s_%02d.ogg"
const TOLL := "res://audio/sfx/sfx_bell_tower_%02d.wav"
const PEAL := "res://audio/sfx/sfx_bell_tower_peal_%02d.wav"
## Hours of three slow strokes; the other waking hours have one.
const PEAL_HOURS: Array[int] = [6, 12, 18]
## The bell and the market rest at night: first and last waking hour.
const BELL_HOURS := Vector2i(6, 21)
const MARKET_HOURS := Vector2i(7, 20)
## A stall above this height belongs to the upper floor of the market.
const UPPER_FLOOR := 1.0
## Takes recorded much hotter than the other beds, brought level with them (dB).
const HOT_DB: Dictionary[String, float] = {"market_busy": -8.0, "fountain_square": -8.0}

var _markets: Array[LandSpot] = []
var _bell := AudioStreamPlayer3D.new()
var _peal: AudioStreamRandomizer
var _toll: AudioStreamRandomizer
var _clock: DayNightCycle


## Places every voice where `objects` (the layout of the city) has its piece.
func setup(objects: Array) -> void:
	var lower: Array[Vector3] = []
	var upper: Array[Vector3] = []
	var barges: Array[Vector3] = []
	for piece: Dictionary in objects:
		var kind := String(piece["k"])
		var at := Vector3(float(piece["x"]), float(piece.get("y", 0.0)), float(piece["z"]))
		if kind == "hold_fountain":
			# The square of the market has the big one, the clock garden the small one.
			var square := at.y < UPPER_FLOOR
			_add_loop("fountain_square" if square else "fountain_small", at, 4.0, 30.0)
		elif kind == "hold_clock_tower":
			_bell.position = at + Vector3.UP * 14.0
		elif kind == "hold_barge":
			barges.append(at)
		elif kind.begins_with("hold_stall_"):
			(upper if at.y >= UPPER_FLOOR else lower).append(at)
	if not lower.is_empty():
		_markets.append(_add_loop("market_busy", _centre(lower), 7.0, 45.0))
	if not upper.is_empty():
		_markets.append(_add_loop("market_calm", _centre(upper), 6.0, 35.0))
	# Water and hulls at both ends of the line of barges.
	if not barges.is_empty():
		barges.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.z < b.z)
		for i in 2:
			var at: Vector3 = barges[0] if i == 0 else barges[-1]
			var canal := _add_loop("city_canal", at, 5.0, 32.0, i + 1)
			canal.name = "CityCanal%d" % i
	_toll = Sfx.takes(TOLL, 1.0)
	_peal = Sfx.takes(PEAL, 1.0)
	_bell.name = "TowerBell"
	_bell.bus = &"Ambience"
	_bell.unit_size = 40.0
	_bell.max_distance = 400.0
	add_child(_bell)


func _process(_delta: float) -> void:
	if _clock != null:
		set_process(false)
		return
	for child in get_parent().get_children():
		if child is DayNightCycle:
			_clock = child
			_clock.hour_changed.connect(_on_hour)
			_rest_market(int(_clock.time_of_day))


## What the tower plays at `hour`: "peal", "toll" or "" at night.
static func stroke_of(hour: int) -> String:
	if hour < BELL_HOURS.x or hour > BELL_HOURS.y:
		return ""
	return "peal" if PEAL_HOURS.has(hour) else "toll"


func _on_hour(hour: int) -> void:
	_rest_market(hour)
	var stroke := stroke_of(hour)
	if stroke != "":
		_bell.stream = _peal if stroke == "peal" else _toll
		_bell.play()


func _rest_market(hour: int) -> void:
	var open := hour >= MARKET_HOURS.x and hour < MARKET_HOURS.y
	for spot in _markets:
		if spot.playing != open:
			spot.playing = open


func _add_loop(bed: String, at: Vector3, unit_size: float, reach: float, take := 1) -> LandSpot:
	var spot := LandSpot.new()
	spot.name = bed.to_pascal_case()
	spot.stream = load(BED % [bed, take])
	spot.unit_size = unit_size
	spot.max_distance = reach
	spot.volume_db = HOT_DB.get(bed, 0.0)
	spot.position = at + Vector3.UP * 1.0
	add_child(spot)
	return spot


static func _centre(points: Array[Vector3]) -> Vector3:
	var sum := Vector3.ZERO
	for point in points:
		sum += point
	return sum / points.size()
