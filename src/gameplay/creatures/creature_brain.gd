## Builds LimboAI behaviour trees for creatures in code.
##
## Code keeps the tree reviewable in diffs and testable headless. To edit a
## tree visually, run the build once and save it with ResourceSaver to a
## .tres, then assign that to the creature's BTPlayer instead.
class_name CreatureBrain
extends RefCounted

const TASKS := "res://src/gameplay/creatures/tasks/"


## The "Hunt" way (design section 4): hostile creatures that fight.
## Priority: yielded > stunned > fight (leash, roar, choose, approach,
## attack, pause) > detect > patrol.
static func build_hunter() -> BehaviorTree:
	var root := BTDynamicSelector.new()

	root.add_child(_seq([_task("bt_is_yielded"), _task("bt_hold")]))
	root.add_child(_seq([_task("bt_is_stunned"), _task("bt_hold")]))

	var fight := _seq(
		[
			_task("bt_detect_target"),
			_task("bt_check_leash"),
			_task("bt_roar"),
			_task("bt_choose_attack"),
			_task("bt_approach"),
			_task("bt_attack"),
			_wait(0.6, 1.2),
		]
	)
	root.add_child(fight)

	var patrol := _seq([_task("bt_patrol"), _wait(1.0, 2.5)])
	root.add_child(patrol)

	var tree := BehaviorTree.new()
	tree.description = "Hunter: patrol, detect, roar, approach, attack."
	tree.set_root_task(root)
	return tree


static func _task(script_name: String) -> BTTask:
	var script: GDScript = load(TASKS + script_name + ".gd")
	return script.new()


static func _seq(children: Array) -> BTSequence:
	var seq := BTSequence.new()
	for child: BTTask in children:
		seq.add_child(child)
	return seq


static func _wait(min_time: float, max_time: float) -> BTRandomWait:
	var wait := BTRandomWait.new()
	wait.min_duration = min_time
	wait.max_duration = max_time
	return wait
