## A sound that lives at one place of a land: a loop (a fire) or a detail heard
## now and then (a far saw, a creaking cedar). Plays on the Ambience bus.
class_name LandSpot
extends AudioStreamPlayer3D

## Seconds of rest between two plays, picked at random in this range. Both at
## zero means the stream loops without rest.
@export var pause_min := 0.0
@export var pause_max := 0.0

var _wait := 0.0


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
		_wait = randf_range(pause_min, pause_max)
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
		_wait = randf_range(pause_min, pause_max)
		play()
