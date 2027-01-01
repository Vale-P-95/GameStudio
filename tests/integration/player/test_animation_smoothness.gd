extends GdUnitTestSuite
## Guard against snapping animations: no bone of Wren may jump between two
## physics ticks more than it does today (design/art/guida-animazioni.md).

## Degrees per tick. A fast blade strike reaches about 75; a cut between two
## clips without crossfade reached 174.
const MAX_STEP := 100.0
const RANGE := "res://src/levels/test_range/blade_range.tscn"


## Keeps the pose as it goes to the screen: the last modifier of the skeleton.
## Read from outside, the skeleton gives the pose before its modifiers, which
## is not what is drawn (the inertial blend carries every change of clip).
class Probe:
	extends SkeletonModifier3D
	var shown: Array[Quaternion] = []
	var bones: Array[int] = []

	func _process_modification_with_delta(_delta: float) -> void:
		shown.clear()
		for bone in bones:
			var pose := get_skeleton().get_bone_global_pose(bone)
			shown.append(pose.basis.get_rotation_quaternion())


var _runner: GdUnitSceneRunner
var _probe: Probe
var _player: Player
var _rig: Skeleton3D
var _bones: Array[int] = []


func before_test() -> void:
	# PAUSED: these measure the skeleton of the body that still has guard and combos. The
	# realistic Wren has no smoothness guard yet: move them to her when her moves are back.
	OldWren.use()
	_runner = scene_runner(RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	_rig = _player.find_children("*", "Skeleton3D", true, false)[0]
	_bones.clear()
	for i in _rig.get_bone_count():
		var bone := _rig.get_bone_name(i)
		var finger := bone.contains("thumb") or bone.contains("f_")
		if bone.begins_with("DEF-") and not finger:
			_bones.append(i)
	_probe = auto_free(Probe.new())
	_probe.bones = _bones
	_rig.add_child(_probe)
	await PhysicsTicks.run(self, 30)


func after_test() -> void:
	OldWren.restore()


func _poses() -> Array[Quaternion]:
	return _probe.shown.duplicate()


## The largest turn of any bone between two ticks while `ticks` go by, with
## `events` (tick -> Callable) pressing the inputs, and where it happened.
func _worst_step(ticks: int, events: Dictionary) -> Array:
	var worst := [0.0, ""]
	var last := _poses()
	for tick in ticks:
		if events.has(tick):
			events[tick].call()
		await PhysicsTicks.run(self, 0)
		var now := _poses()
		for i in _bones.size():
			var angle := rad_to_deg(last[i].angle_to(now[i]))
			if angle > worst[0]:
				worst = [angle, "%s at tick %d" % [_rig.get_bone_name(_bones[i]), tick]]
		last = now
	return worst


func _assert_smooth(ticks: int, events: Dictionary) -> void:
	var worst: Array = await _worst_step(ticks, events)
	(
		assert_float(worst[0])
		. override_failure_message("%s turns %.0f degrees in one tick" % [worst[1], worst[0]])
		. is_less(MAX_STEP)
	)


func test_light_chain_does_not_snap() -> void:
	var hit := func() -> void: _player.input.attack_light_pressed = true
	await _assert_smooth(130, {0: hit, 14: hit, 36: hit, 58: hit})


func test_heavy_sweep_does_not_snap() -> void:
	await _assert_smooth(80, {0: func() -> void: _player.input.attack_heavy_pressed = true})


func test_guard_up_and_down_does_not_snap() -> void:
	await _assert_smooth(
		60,
		{
			0: func() -> void: _player.input.block_held = true,
			30: func() -> void: _player.input.block_held = false,
		}
	)


func test_dodge_does_not_snap() -> void:
	await _assert_smooth(80, {0: func() -> void: _player.input.dodge_pressed = true})


func test_run_sprint_and_stop_do_not_snap() -> void:
	await _assert_smooth(
		160,
		{
			0: func() -> void: _player.input.move = Vector2(0, -1),
			40: func() -> void: _player.input.sprint = true,
			90:
			func() -> void:
				_player.input.sprint = false
				_player.input.move = Vector2.ZERO,
		}
	)


func test_guard_raises_wren_out_of_the_idle_pose() -> void:
	var idle := _poses()
	_player.input.block_held = true
	await PhysicsTicks.run(self, 30)
	var guard := _poses()
	var most := 0.0
	for i in _bones.size():
		most = maxf(most, rad_to_deg(idle[i].angle_to(guard[i])))
	assert_float(most).is_greater(30.0)


func test_the_arm_with_the_pole_stays_by_the_side_on_the_move() -> void:
	var animator: PlayerAnimator = (
		_runner.find_child("Player").find_children("*", "PlayerAnimator", true, false)[0]
	)
	_player.stats = _player.stats.duplicate()
	var carried: Array[Weapon] = [load("res://src/resources/weapons/punt_pole.tres")]
	_player.stats.melee_weapons = carried
	_player.equip(0)
	# A stowed pole poses no arm: take it in hand.
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 10)
	assert_str(String(_player.current_weapon().family.id)).is_equal("pole")
	assert_bool(animator.has_road_run()).is_true()
	assert_float(animator.tree.get(&"parameters/move/carry/blend_amount")).is_greater(0.5)
