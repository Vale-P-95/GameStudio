## Wren goes round the little town of the Levante by herself: the tour of zone_tour.gd, with its
## options, in the scene of the town.
##
##   godot --path . res://src/levels/narrows_porto/zone/town_tour.tscn -- [film=DIR] part=bridge
##     [tide=oggi] [light=narrows_noon] [views=FILE] [bench=FILE] [grey=1] [folk=1]
## part, one or more with a comma between: bridge (salt pans, bridge, quay, square), market (under
## the ribs), ford, ford_low and ford_high (the same with the low and the high water), climb (market
## to the high gate), ridge (high gate to the mill), cart (the way of a cart into the square),
## crafts (forge, smokehouse, coopers), smoke (the alley behind the smokehouse), herbs (from the
## ribs up to the herbalist and the wash house), customs (customs house and its yard), sewer (along
## the foot of the quay, in from the sea and up into the yard), cave (from the yard down and round),
## tide (the cave from a still camera, while the sea rises from the low water to the high), yard
## (the guards' yard), keeper (through the house of the tide, past its pipes), terrace (round the
## high houses), court (behind the high gate, to its lookout), gate (out to the heath), basket (the
## signal of the tide from the ford, while the sea rises), blows (her sword on a post of straw).
## tide: one of HarbourTide.levels. folk: grey figures and a cart, to see the size of things, or a
## file of them.
extends "res://src/levels/narrows_porto/zone/zone_tour.gd"

const TOWN_LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_town.tscn")
const ScaleFolk := preload("res://src/levels/narrows_porto/zone/scale_folk.gd")
const FOLK := "res://src/levels/narrows_porto/data/cittadina_sagome.json"
const TOWN_PARTS: Dictionary[String, String] = {
	"bridge": "Arrivo dal ponte: saline, molo, piazza",
	"market": "Mercato: sotto le costole",
	"ford": "Guado e scala del torrente",
	"ford_low": "Guado e scala del torrente",
	"ford_high": "Guado e scala del torrente",
	"climb": "Salita: piazza, scala lunga, scala alta, porta",
	"ridge": "Cresta: porta alta, brughiera, mulino",
	"crafts": "Giro delle botteghe",
	"smoke": "Vicolo del fumo",
	"herbs": "Erborista e lavatoio",
	"cart": "Giro del carretto",
	"customs": "Dogana: casa, cortile, cancello",
	"sewer": "Fogna dei contrabbandieri",
	"cave": "Grotta sotto il mercato",
	"yard": "Cortile d'armi",
	"keeper": "Casa della marea",
	"terrace": "Giro della terrazza alta",
	"court": "Corte della porta e belvedere",
	"gate": "Porta alta: dalla rampa alla brughiera",
}
const TIDE := "tide"
const BASKET := "basket"
const BLOWS := "blows"
## Where the still camera stands in the cave, what it looks at, and for how long the sea rises (s).
const TIDE_EYE := Vector3(196.9, 3.0, -8.4)
const TIDE_AT := Vector3(188.5, 0.4, -16.0)
const TIDE_TIME := 9.0
## The same for the basket of the house of the tide, from the bank where the ford begins.
const BASKET_EYE := Vector3(114.0, 3.4, -41.5)
const BASKET_AT := Vector3(131.0, 20.0, -66.0)

## Where she stands to strike, how many blows, and how long she waits after each (s).
const BLOW_FROM := Vector3(-1.5, 0.05, 0.0)
## How far the camera stands to one side, to see the post bend (rad).
const BLOW_SIDE := 0.7
const BLOW_COUNT := 3
const BLOW_EVERY := 1.4

const TIDES: Dictionary[String, String] = {
	"ford_low": "bassa media",
	"ford_high": "alta media",
	"sewer": "bassa media",
	"cave": "bassa media"
}


func _make_level() -> NarrowsZone:
	var level: NarrowsTown = TOWN_LEVEL.instantiate()
	level.water = _options.get("tide", level.water)
	if _options.has("folk"):
		var folk := ScaleFolk.new()
		folk.plan = FOLK if _options["folk"] == "1" else _options["folk"]
		level.add_child(folk)
	return level


## The ground is under her before she is put down.
func _go_round(title: String) -> bool:
	if title in [TIDE, BASKET]:
		await _watch_the_tide(title == BASKET)
		return true
	if title == BLOWS:
		await _strike_the_straw()
		return true
	var first: Array = _level.data["percorsi"][TOWN_PARTS[title]]["punti"][0]
	var level: NarrowsTown = _level
	level.set_tide(TIDES.get(title, level.water))
	level.town.bring(level.town.wanted_at(NarrowsPorto.point_of(first)))
	for i in 2:
		await get_tree().physics_frame
	return await super(title)


func _strike_the_straw() -> void:
	var level: NarrowsTown = _level
	level.town.bring(LevanteTown.State.WHOLE)
	var post := level.posts[0].global_position
	_goal = Vector2.INF
	_wren.input.move = Vector2.ZERO
	_wren.global_position = post + BLOW_FROM
	_wren.camera_rig.yaw = _yaw_to(Vector2(post.x, post.z))
	_wren.visual.rotation.y = _wren.camera_rig.yaw
	_wren.camera_rig.yaw += BLOW_SIDE
	_wren.camera_rig.pitch = PITCH
	_wren.camera_rig.snap()
	await _wait(SETTLE, false)
	for i in BLOW_COUNT:
		# The button goes down between two steps, or it is up again before she reads it.
		await get_tree().physics_frame
		_wren.input.attack_light_pressed = true
		await get_tree().physics_frame
		_wren.input.attack_light_pressed = false
		await _wait(BLOW_EVERY, true)


func _watch_the_tide(from_the_ford: bool) -> void:
	var level: NarrowsTown = _level
	level.town.bring(LevanteTown.State.WHOLE)
	_wren.global_position = NarrowsPorto.point_of(_level.data["luoghi"]["Grotta"]["punto"])
	_wren.visible = false
	var eye := Camera3D.new()
	eye.fov = 68.0
	add_child(eye)
	if from_the_ford:
		eye.look_at_from_position(BASKET_EYE, BASKET_AT)
	else:
		eye.look_at_from_position(TIDE_EYE, TIDE_AT)
	eye.make_current()
	var low := HarbourTide.levels["bassa media"]
	var high := HarbourTide.levels["alta viva"]
	level.set_tide("bassa media")
	await _wait(SETTLE, false)
	var from := _clock
	while _clock - from < TIDE_TIME:
		var gone := clampf((_clock - from) / (TIDE_TIME - 2.0), 0.0, 1.0)
		level._sea.level = lerpf(low, high, smoothstep(0.0, 1.0, gone))
		await get_tree().process_frame
		_clock += get_process_delta_time()
		_keep_frame()
	eye.queue_free()
	_wren.visible = true


func _way_of(title: String) -> Array:
	var way: Array = []
	for corner: Array in _level.data["percorsi"][TOWN_PARTS[title]]["punti"]:
		way.append(Vector2(corner[0], corner[2]))
	return way
