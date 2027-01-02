## Leaves out of the shadow of the sun what already stands in the shade of the cliff and of the
## walls. At dusk the sun is two degrees over the sea, behind the cliff: nearly all it drew in its
## shadow was in the dark already, and every shadow was there without it. What throws the shade
## (SunShadeMap.walls) is drawn, but for the walls that stand in the shade of other walls, so the
## picture is the same, point by point.
##
## Nothing is switched off: a mesh in the shade moves to a layer that only the sun leaves out, and
## lanterns, fires and open sky still draw it.
class_name SunShade
extends Node

## In place of the layer 1, and of ShorePlants.LOW_LAYER, for who is in the shade.
const SHADED_LAYER := 1 << 18
const SHADED_LOW_LAYER := 1 << 16
const PLAIN_LAYER := 1
## How many meshes are looked at in a frame: all of them well within a stretch of the map.
const EACH_FRAME := 100
## Frames in which the land finishes placing its things.
const SETTLING := 10
## Room taken by who walks (m): half her width with the sword out, under her feet, over her head.
const WALKER := Vector3(1.6, 0.4, 2.6)
## She counts as in the shade only this much inside it (m), and out of it as soon as she leaves.
const WELL_INSIDE := 0.8

@export var map: SunShadeMap
@export var sun: DirectionalLight3D

## Without it the sun draws everything, as before: to compare.
var active := true:
	set(value):
		active = value
		_stretch = -1
		turns += 1
		_look_at_all()

## Grows each time what is in the shade may have changed: who asks is_shaded() asks again then.
var turns := 0

var _land: Node3D
var _still: Array[GeometryInstance3D] = []
var _boxes: Array[AABB] = []
## The place of each in SunShadeMap.things, or -1.
var _places: PackedInt32Array = []
## The walls of the map come last in _still: only as things known one by one they can be left out.
var _first_wall := 0
var _stretch := -1
## Past the middle of a stretch, what the next one lights comes back into the shadow in good time.
var _ahead := false
## The next of _still to look at; past the last one there is nothing to do.
var _next := 0
var _walker: Node3D
var _walker_shaded := false


func _ready() -> void:
	_land = get_parent() as Node3D
	# Who is near a fire has the plain layer too: by GUEST_LAYER alone the sun would draw her again.
	sun.shadow_caster_mask &= ~(
		SHADED_LAYER | SHADED_LOW_LAYER | LitRoom.GUEST_LAYER | LitRoom.NEAR_IN_SHADE_LAYER
	)
	set_process(false)
	for i in SETTLING:
		await get_tree().process_frame
	# The harbour by itself has not all the walls of the map: there the sun draws everything.
	if not _walls_stand():
		return
	_gather()
	_look_at_all()
	set_process(true)


func _process(_delta: float) -> void:
	if not active:
		return
	var way := sun.global_basis.z
	var now := map.stretch_at(way, _stretch)
	var ahead := now >= 0 and map.is_past_middle(way, now)
	if now != _stretch or ahead != _ahead:
		# The hours that run go on step by step, each already looked at; any other is a jump.
		var in_step := now >= 0 and (now == _stretch or (now == _stretch + 1 and _ahead))
		in_step = in_step and _next >= _still.size()
		_stretch = now
		_ahead = ahead
		turns += 1
		_next = 0
		if not in_step:
			_look_at_all()
	for i in EACH_FRAME:
		if _next >= _still.size():
			break
		_look_at(_next)
		_next += 1
	_follow_walker()


## Whether `box` (of the land) is in the shade now and until the sun is looked at again.
func is_shaded(box: AABB) -> bool:
	return (
		active
		and _stretch >= 0
		and map.covers(box, _stretch)
		and (not _ahead or _stretch + 1 >= map.stretches() or map.covers(box, _stretch + 1))
	)


## The same for one of the things of the map: see place_of().
func is_hidden(place: int) -> bool:
	return (
		active
		and map.hides(place, _stretch)
		and (not _ahead or _stretch + 1 >= map.stretches() or map.hides(place, _stretch + 1))
	)


## The place of `drawn`, whose box (of the land) is `box`, among the things of the map, or -1.
func place_of(drawn: GeometryInstance3D, box: AABB) -> int:
	return map.place_of(SunShadeMap.thing_key(box, SunShadeMap.triangles_of(drawn)))


## The layers of `drawn` once it is in the shade, or out of it.
static func layers_in(layers: int, shaded: bool) -> int:
	for pair: Vector2i in [
		Vector2i(PLAIN_LAYER, SHADED_LAYER), Vector2i(ShorePlants.LOW_LAYER, SHADED_LOW_LAYER)
	]:
		if layers & (pair.x | pair.y):
			layers = layers & ~(pair.x | pair.y) | (pair.y if shaded else pair.x)
	return layers


func _look_at_all() -> void:
	for i in _still.size():
		_look_at(i)
	_next = _still.size()
	_walker_shaded = false
	_dress_walker()


func _look_at(which: int) -> void:
	var drawn := _still[which]
	if is_instance_valid(drawn):
		var shaded := is_hidden(_places[which])
		shaded = shaded or (which < _first_wall and is_shaded(_boxes[which]))
		var wanted := layers_in(drawn.layers, shaded)
		if wanted != drawn.layers:
			drawn.layers = wanted


func _walls_stand() -> bool:
	if map == null:
		return false
	for wall in map.walls:
		var drawn := _land.get_node_or_null(NodePath(wall)) as GeometryInstance3D
		if drawn == null or not drawn.is_visible_in_tree() or drawn.visibility_range_end > 0.0:
			return false
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			return false
	return true


func _gather() -> void:
	var walls: Dictionary[GeometryInstance3D, bool] = {}
	for wall in map.walls:
		walls[_land.get_node(NodePath(wall)) as GeometryInstance3D] = true
	for drawn in still_things(_land, sun.shadow_caster_mask):
		if not walls.has(drawn):
			_still.append(drawn)
	_first_wall = _still.size()
	_still.append_array(walls.keys())
	var into := _land.global_transform.affine_inverse()
	for drawn in _still:
		_boxes.append(into * drawn.global_transform * drawn.get_aabb())
		_places.append(place_of(drawn, _boxes[-1]))


## What throws a shadow in a light with the caster mask `seen` and never moves.
static func still_things(land: Node, seen: int) -> Array[GeometryInstance3D]:
	var still: Array[GeometryInstance3D] = []
	var open: Array[Node] = [land]
	while not open.is_empty():
		var node: Node = open.pop_back()
		if _may_move(node):
			continue
		open.append_array(node.get_children())
		var drawn := node as GeometryInstance3D
		if drawn == null or drawn.layers & seen == 0:
			continue
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			continue
		if drawn.layers == PLAIN_LAYER or drawn.layers == ShorePlants.LOW_LAYER:
			still.append(drawn)
	return still


## Whether what hangs from `node` may change place: bodies that move, works of the harbour, birds.
static func _may_move(node: Node) -> bool:
	return (
		node is CharacterBody3D
		or node is RigidBody3D
		or node is AnimatableBody3D
		or node is Skeleton3D
		or node is AnimationPlayer
		or node is GPUParticles3D
		or node is HarbourCrane
		or node is HoistWorks
		or node is HangingSack
		or node is RaftWorks
		or node is TideWorks
		or node is ZoneCarrier
	)


func _follow_walker() -> void:
	if not is_instance_valid(_walker):
		_walker = get_tree().get_first_node_in_group(&"player") as Node3D
		if _walker == null:
			return
	var at := _land.to_local(_walker.global_position)
	var box := AABB(
		at - Vector3(WALKER.x, WALKER.y, WALKER.x),
		Vector3(WALKER.x * 2.0, WALKER.y + WALKER.z, WALKER.x * 2.0)
	)
	var shaded := is_shaded(box if _walker_shaded else box.grow(WELL_INSIDE))
	if shaded != _walker_shaded:
		_walker_shaded = shaded
		_dress_walker()


func _dress_walker() -> void:
	if not is_instance_valid(_walker):
		return
	for part: GeometryInstance3D in _walker.find_children("*", "GeometryInstance3D", true, false):
		var wanted := layers_in(part.layers, _walker_shaded)
		if wanted != part.layers:
			part.layers = wanted
