## Rings on the lake drawn by the water shader itself, so they bend the reflections too.
## Keeps the newest steps of Wren and of the wading creatures and hands them to the water
## material; each ring widens and is gone after [constant LIFE] seconds.
class_name WaterRippleField
extends Node

## A ring began, drawn here or not.
signal added(at: Vector3, strength: float)

const GROUP := &"water_ripple_field"
## Rings alive at once; the same number as the array in `storybook_water.gdshader`.
const MAX_RIPPLES := 12
## Seconds a ring lasts.
const LIFE := 2.0
## Shallower than this (metres) a creature leaves no ring, deeper than that it swims under.
const MIN_DEPTH := 0.05
const MAX_DEPTH := 2.5
## Metres a creature walks between two rings.
const CREATURE_STRIDE := 1.1
## Ring strength of a creature; Wren's steps are 1.
const CREATURE_STRENGTH := 1.4

## The water material of the level.
var material: ShaderMaterial
## `func(at: Vector3) -> float`: height of the water over that spot, NAN on dry ground.
var surface: Callable

var _rings: Array[Vector4] = []
var _walked: Dictionary[int, float] = {}
var _last: Dictionary[int, Vector3] = {}
var _sent := 0


## The field of the running level, or null where there is none.
static func find(tree: SceneTree) -> WaterRippleField:
	return tree.get_first_node_in_group(GROUP) as WaterRippleField


func _ready() -> void:
	add_to_group(GROUP)


func _process(delta: float) -> void:
	advance(delta)


func _physics_process(_delta: float) -> void:
	if not surface.is_valid():
		return
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature != null:
			track(creature.get_instance_id(), creature.global_position)


## Starts a ring at a world position; the oldest one gives way when all are in use.
func add(at: Vector3, strength: float = 1.0) -> void:
	if _rings.size() >= MAX_RIPPLES:
		_rings.pop_front()
	_rings.append(Vector4(at.x, at.z, 0.0, strength))
	added.emit(at, strength)


## Follows a wader by its feet and adds a ring every [constant CREATURE_STRIDE] metres.
func track(id: int, feet: Vector3) -> void:
	var before: Vector3 = _last.get(id, feet)
	_last[id] = feet
	var moved := Vector2(feet.x - before.x, feet.z - before.z).length()
	# Standing still costs nothing, and a teleport is not a walk.
	if moved <= 0.0 or moved > 2.0:
		return
	var walked: float = _walked.get(id, 0.0) + moved
	if walked >= CREATURE_STRIDE:
		walked = fmod(walked, CREATURE_STRIDE)
		var top: float = surface.call(feet)
		if WaterWake.in_water(top, feet.y, MIN_DEPTH, MAX_DEPTH):
			add(Vector3(feet.x, top, feet.z), CREATURE_STRENGTH)
	_walked[id] = walked


## Ages the rings by [param delta] seconds and tells the water about them.
func advance(delta: float) -> void:
	for i in range(_rings.size() - 1, -1, -1):
		_rings[i].z += delta
		if _rings[i].z >= LIFE:
			_rings.remove_at(i)
	if material == null or (_rings.is_empty() and _sent == 0):
		return
	_sent = _rings.size()
	var list := PackedVector4Array(_rings)
	list.resize(MAX_RIPPLES)
	material.set_shader_parameter("ripples", list)
	material.set_shader_parameter("ripple_count", _sent)


## Rings alive now, as (x, z, age, strength).
func rings() -> Array[Vector4]:
	return _rings.duplicate()
