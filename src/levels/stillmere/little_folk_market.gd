## The Little Folk Market under the Plank Bridge (S02, concept 210): seven stalls of reed,
## leaf and snail shell on the south bank, between the bridge pier and the retaining wall,
## with seed-pod lanterns. The stalls are there by day; from dusk to dawn (the hours of the
## fairies' dance) the lanterns light the ground and the reed fairies mind three of them.
## Wren can look and crouch by it; the arch is theirs, she does not fit among the stalls.
class_name LittleFolkMarket
extends Node3D

## Middle of the market [x, z], for the dressing and for the distances.
const SPOT := Vector2(-144.2, 453.0)
const FLOOR := "marsh_market_stones"
## [piece, x, z, turn in degrees, size]. A turn of 180 faces the water, to the north.
const STALLS: Array[Array] = [
	["marsh_stall_shell", -144.2, 454.7, 180.0, 1.15],
	["marsh_stall_leaf", -145.3, 454.3, 196.0, 1.05],
	["marsh_stall_thatch", -143.1, 454.3, 164.0, 1.0],
	["marsh_stall_thatch", -146.1, 453.3, 222.0, 0.95],
	["marsh_stall_leaf", -142.3, 453.3, 138.0, 0.95],
	["marsh_stall_shell", -146.3, 452.1, 256.0, 0.85],
	["marsh_stall_leaf", -142.1, 452.1, 106.0, 0.88],
]
## [x, z, turn]
const LANTERNS: Array[Vector3] = [
	Vector3(-146.6, 452.8, 30.0),
	Vector3(-145.8, 454.0, 200.0),
	Vector3(-143.6, 454.9, 90.0),
	Vector3(-142.5, 454.0, 300.0),
	Vector3(-141.8, 452.8, 160.0),
	Vector3(-145.4, 451.6, 250.0),
]
## [x, z] of the warm lamps lit at dusk.
const LAMPS: Array[Vector2] = [Vector2(-145.3, 453.2), Vector2(-143.0, 453.2)]
## The stalls the fairies stand behind, by their place in STALLS.
const KEPT: Array[int] = [1, 3, 5]
const KEEPER_HEIGHT := 0.34
const LAMP_COLOUR := Color(1.0, 0.72, 0.38)
const SOUND := "res://audio/ambience/amb_little_market_%02d.ogg"
const AWAKE_WITHIN := 40.0
const SHOWN_WITHIN := 70.0
const LAMP_ENERGY := 0.9
## Seconds the lamps take to light or go out, and the fairies to come or leave.
const LIGHTING := 1.5

var fairies: Array[Fairy] = []

var _lamps: Array[OmniLight3D] = []
var _clock: DayNightCycle
## 1 while the market is open, 0 by day, in between while it opens or closes; below 0 before the
## first look at the clock.
var _lit := -1.0


## Discs [x, z, radius] that the dressing keeps free, so the stalls are seen.
static func footprints() -> Array:
	return [[SPOT.x, SPOT.y, 3.5]]


## Builds the market on the ground given by `ground` (Callable(x, z) -> height).
static func create(ground: Callable) -> LittleFolkMarket:
	var market := LittleFolkMarket.new()
	market.name = "LittleFolkMarket"
	market.position = Vector3(SPOT.x, ground.call(SPOT.x, SPOT.y), SPOT.y)
	var here := func(x: float, z: float) -> Vector3:
		return Vector3(x, ground.call(x, z), z) - market.position
	market._stand(FLOOR, Vector3.ZERO, 0.0, 1.0)
	for stall: Array in STALLS:
		market._stand(stall[0], here.call(stall[1], stall[2]), stall[3], stall[4])
	for lantern in LANTERNS:
		market._stand("marsh_pod_post", here.call(lantern.x, lantern.y), lantern.z, 1.0)
	for at in LAMPS:
		var lamp := OmniLight3D.new()
		lamp.light_color = LAMP_COLOUR
		lamp.light_energy = 0.0
		lamp.omni_range = 3.5
		lamp.position = here.call(at.x, at.y) + Vector3.UP * 0.9
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 45.0
		lamp.visible = false
		market.add_child(lamp)
		market._lamps.append(lamp)
	for i in KEPT.size():
		market._add_keeper(i, here)
	market._sound()
	return market


## Tiny coins and bowls over the water at the posts, heard from a few steps.
func _sound() -> void:
	var spot := LandSpot.new()
	spot.name = "MarketSound"
	spot.stream = load(SOUND % randi_range(1, 2))
	spot.position = Vector3.UP * 0.4
	spot.unit_size = 2.0
	spot.max_distance = 16.0
	add_child(spot)


func _stand(piece: String, at: Vector3, turn: float, size: float) -> void:
	var model := MeshInstance3D.new()
	model.name = "%s_%d" % [piece, get_child_count()]
	model.mesh = KitLibrary.mesh(piece, 0)
	model.position = at
	model.rotation.y = deg_to_rad(turn)
	model.scale = Vector3.ONE * size
	model.visibility_range_end = SHOWN_WITHIN
	add_child(model)


## A fairy behind her stall, facing whoever comes to the counter.
func _add_keeper(i: int, here: Callable) -> void:
	var model := CreatureModel.instance(FairyRing.MODELS[i % FairyRing.MODELS.size()])
	if model == null:
		return
	var stall: Array = STALLS[KEPT[i]]
	var ahead := Vector3.BACK.rotated(Vector3.UP, deg_to_rad(stall[3]))
	var fairy := Fairy.new()
	fairy.name = "Keeper%d" % (i + 1)
	add_child(fairy)
	fairy.setup(model, i / float(KEPT.size()))
	fairy.position = here.call(stall[1], stall[2]) - ahead * 0.22 + Vector3.UP * KEEPER_HEIGHT
	fairy.goal = fairy.position
	fairy.watched = fairy.position + ahead
	fairy.shown = 0.0
	fairies.append(fairy)


func _process(delta: float) -> void:
	var eye := get_viewport().get_camera_3d()
	var far := eye.global_position.distance_to(global_position) if eye != null else 0.0
	advance(delta, far, _hour())


## One step of the market, seen from `far` metres at `hour` on the clock.
func advance(delta: float, far: float, hour: float) -> void:
	var open := FairyRing.is_dance_hour(hour)
	var wanted := 1.0 if open else 0.0
	_lit = move_toward(_lit, wanted, delta / LIGHTING) if _lit >= 0.0 else wanted
	for lamp in _lamps:
		lamp.visible = _lit > 0.0
		lamp.light_energy = LAMP_ENERGY * _lit
	var shown := smoothstep(0.0, 1.0, _lit) * FairyRing.shown_from(far, AWAKE_WITHIN, SHOWN_WITHIN)
	for fairy in fairies:
		fairy.shown = shown
		var asleep := _lit <= 0.0 or far > AWAKE_WITHIN
		fairy.rest(asleep)
		if not asleep:
			fairy.fly(delta)


func _hour() -> float:
	if _clock == null:
		_clock = get_tree().root.find_children("*", "DayNightCycle", true, false).pop_front()
	return _clock.time_of_day if _clock != null else 12.0
