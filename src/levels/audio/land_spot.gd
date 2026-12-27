## A sound that lives at one place of a land: a loop (a fire) or a detail heard
## now and then (a far saw, a creaking cedar). Plays on the Ambience bus.
class_name LandSpot
extends AudioStreamPlayer3D

## Places of the marsh with their own sound [x, z]: the peat bog, the lock house
## and the bell tower that stands in the lake.
const PEAT_BOG := Vector2(-30.0, 268.0)
const LOCK_HOUSE := Vector2(116.0, 223.0)
const BELL_TOWER := Vector2(-112.0, -84.0)

## Loudest a place of the land gets, even from right beside it (dB): without it a
## sound grows as Wren walks up to it and covers steps, music and voices.
const CEILING_DB := -6.0
## A sound heard now and then rests this many times its listed pause.
const REST := 2.0
## And it sits this much behind the rest (dB).
const BEHIND_DB := -4.0

## Seconds of rest between two plays, picked at random in this range. Both at
## zero means the stream loops without rest.
@export var pause_min := 0.0
@export var pause_max := 0.0

var _wait := 0.0


func _init() -> void:
	max_db = CEILING_DB


## The crackle of one fire (a hearth, the forge), heard from a few steps away.
static func add_fire(parent: Node, at: Vector3, index: int) -> LandSpot:
	var spot := LandSpot.new()
	spot.name = "Crackle%d" % index
	# Two of the seven fires and a house hearth, in turn.
	var beds: Array[String] = ["seven_fires_01", "seven_fires_02", "hearth_01"]
	spot.stream = load("res://audio/ambience/amb_%s.ogg" % beds[index % beds.size()])
	spot.unit_size = 3.0
	spot.max_distance = 18.0
	spot.volume_db = -10.0
	spot.position = at
	parent.add_child(spot)
	return spot


## Ropes, planks and poles of the stilt village, between its three houses.
static func add_stilt_village(parent: Node, at: Vector3) -> void:
	var spot := LandSpot.new()
	spot.name = "BoatmenVillage"
	spot.stream = load("res://audio/ambience/amb_boatmen_village_01.ogg")
	spot.unit_size = 8.0
	spot.max_distance = 55.0
	spot.position = at
	parent.add_child(spot)


## The hush of the bone shrine: a low breeze and a drop now and then.
static func add_shrine(parent: Node, at: Vector3) -> void:
	var spot := LandSpot.new()
	spot.name = "Shrine"
	spot.stream = load("res://audio/ambience/amb_shrine_01.ogg")
	spot.unit_size = 4.0
	spot.max_distance = 30.0
	spot.position = at
	parent.add_child(spot)


## The peat bog, the lock house and the drowned bell of Stillmere.
static func add_marsh(parent: Node, height_at: Callable, water_level: float) -> void:
	var places := {
		"PeatBog": [PEAT_BOG, 30.0, load("res://audio/ambience/amb_peat_bog_01.ogg")],
		"LockHouse": [LOCK_HOUSE, 28.0, load("res://audio/ambience/amb_lock_house_01.ogg")],
		"DrownedBell":
		[BELL_TOWER, 110.0, Sfx.takes("res://audio/sfx/sfx_drowned_bell_%02d.wav", 1.02)],
	}
	for key: String in places:
		var at: Vector2 = places[key][0]
		var reach: float = places[key][1]
		var spot := LandSpot.new()
		spot.name = key
		spot.stream = places[key][2]
		spot.unit_size = reach / 6.0
		spot.max_distance = reach
		var ground: float = height_at.call(at.x, at.y)
		spot.position = Vector3(at.x, maxf(ground, water_level) + 2.0, at.y)
		if key == "DrownedBell":
			# It strikes now and then, and carries over the water.
			spot.pause_min = 25.0
			spot.pause_max = 60.0
		parent.add_child(spot)


## Water lapping at four points of the edge of a lake ellipse (`c`, `a`, `b`).
static func add_lake_shore(parent: Node, lake: Dictionary, level: float) -> void:
	if lake.is_empty():
		return
	var centre: Array = lake["c"]
	for i in 4:
		var angle := TAU * i / 4.0
		var spot := LandSpot.new()
		spot.name = "LakeShore%d" % i
		spot.stream = load("res://audio/ambience/amb_lake_shore_%02d.ogg" % (i % 2 + 1))
		spot.unit_size = 8.0
		spot.max_distance = 60.0
		spot.position = Vector3(
			float(centre[0]) + float(lake["a"]) * cos(angle),
			level,
			float(centre[1]) + float(lake["b"]) * sin(angle)
		)
		parent.add_child(spot)


func _ready() -> void:
	bus = &"Ambience"
	if pause_max > 0.0:
		volume_db += BEHIND_DB
		_wait = randf_range(pause_min, pause_max) * REST
		return
	set_process(false)
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	if stream != null:
		# A random start keeps twin loops from sounding as one.
		play(randf() * stream.get_length())


func _process(delta: float) -> void:
	if playing:
		return
	_wait -= delta
	if _wait <= 0.0:
		_wait = randf_range(pause_min, pause_max) * REST
		play()
