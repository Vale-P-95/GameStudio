## The hands of the checks of usable things: stands Wren at a spot, presses keys, pushes the stick,
## and keeps the save and the clock of the land to put them back.
extends RefCounted

## Ticks that Terrain3D needs to build its collision around her, and that an area needs to see her.
const SETTLE := 10
const NOTICE := 5
## A step up or down that is still the same floor (m).
const SAME_FLOOR := 0.6
const SAME := 0.05

## Where she was put last, as she stood there.
var stood := Vector3.ZERO

var _world: StillmereWorld
var _hero: Player


func _init(world: StillmereWorld) -> void:
	_world = world
	_hero = world.player as Player


## Puts her feet at a spot, looking at something. False if she does not stay there.
func stand(feet: Vector3, look_at: Vector3) -> bool:
	var way := (look_at - feet) * Vector3(1.0, 0.0, 1.0)
	_hero.input.move = Vector2.ZERO
	_hero._set_state(Player.State.MOVE)
	# Terrain3D builds its collision around her a few ticks later.
	for i in SETTLE:
		_hero.velocity = Vector3.ZERO
		_hero.global_position = feet + Vector3.UP * SAME
		await frames(1)
	_hero.reset_physics_interpolation()
	_hero.traversal.forget_fall()
	_hero.health.reset()
	if way.length() > SAME:
		_hero.visual.rotation.y = MovementMath.yaw_of(way)
		if _hero.camera_rig != null:
			_hero.camera_rig.yaw = MovementMath.yaw_of(way)
			_hero.camera_rig.snap()
	await frames(NOTICE)
	stood = _hero.global_position
	return stood.distance_to(feet) < SAME_FLOOR


## Holds the stick one way until she has been on a ladder and is off it again.
func push_along(way: Vector3, ticks: int) -> bool:
	var held := false
	for i in ticks:
		var yaw := MovementMath.yaw_of(way)
		if _hero.camera_rig != null:
			_hero.camera_rig.yaw = yaw
		_hero.camera_yaw = yaw
		_hero.input.move = Vector2.UP
		await frames(1)
		held = held or _hero.traversal.on_ladder()
		if held and not _hero.traversal.on_ladder() and _hero.state == Player.State.MOVE:
			break
	_hero.input.move = Vector2.ZERO
	return held and not _hero.traversal.on_ladder()


func press(action: StringName) -> void:
	for down: bool in [true, false]:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = down
		_world.get_viewport().push_input(event)


func frames(count: int) -> void:
	for i in count:
		await tree().physics_frame


func tree() -> SceneTree:
	return _world.get_tree()


## Stops every clock at an hour. {clock: [hour, minutes of a day]} as they were.
func set_hour(hour: float) -> Dictionary:
	var out := {}
	for clock: DayNightCycle in _world.find_children("*", "DayNightCycle", true, false):
		out[clock] = [clock.time_of_day, clock.day_minutes]
		clock.day_minutes = 0.0
		clock.time_of_day = hour
	return out


func remember() -> Dictionary:
	return {"save": GameSession.collect_state(), "preset": _world.current_preset}


func restore(state: Dictionary) -> void:
	GameSession.apply_state(state["save"])
	if _world.current_preset != state["preset"]:
		_world.apply_preset(state["preset"])
	_hero.read_device_input = false
	_hero.health.reset()
