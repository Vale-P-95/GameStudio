## Headless checks: godot --headless --path prototypes/anim_viva -s tests/run_tests.gd
extends SceneTree

const CHECKS := 14

var _failed := 0
var _done := 0


func _check(ok: bool, what: String) -> void:
	_done += 1
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _initialize() -> void:
	# Nodes get their skeleton only once the tree is running.
	_run.call_deferred()


func _run() -> void:
	await process_frame
	_spring()
	_memory()
	_map()
	# A script error stops a test half way: the missing checks must count.
	print("checks: %d/%d, failed: %d" % [_done, CHECKS, _failed])
	quit(1 if _failed > 0 or _done < CHECKS else 0)


func _spring() -> void:
	var a := PoseSpring.new()
	var b := PoseSpring.new()
	a.kick(Vector3(2, 0, 0))
	b.kick(Vector3(2, 0, 0))
	a.step(0.5, 2.5, 0.3)
	for i in 30:
		b.step(0.5 / 30.0, 2.5, 0.3)
	_check(a.offset.is_equal_approx(b.offset), "spring gives the same result at any frame rate")
	var overshoot := false
	var c := PoseSpring.new()
	c.kick(Vector3(2, 0, 0))
	for i in 240:
		c.step(1.0 / 60.0, 2.5, 0.3)
		overshoot = overshoot or c.offset.x > 0.01
	_check(overshoot and c.offset.length() < 0.001, "spring overshoots and settles")


func _rig() -> Skeleton3D:
	var skeleton := Skeleton3D.new()
	for name_ in ["root", "upper.L", "lower.L", "tail_01"]:
		skeleton.add_bone(name_)
	var parents := [-1, 0, 1, 0]
	var at := [Vector3.ZERO, Vector3(0, 1, 0), Vector3(0, -0.5, 0), Vector3(0, 0, -0.5)]
	for i in 4:
		skeleton.set_bone_parent(i, parents[i])
		skeleton.set_bone_rest(i, Transform3D(Basis(), at[i]))
		skeleton.set_bone_pose_position(i, at[i])
	skeleton.add_bone("end.L")
	skeleton.set_bone_parent(4, 2)
	skeleton.set_bone_rest(4, Transform3D(Basis(), Vector3(0, -0.5, 0)))
	skeleton.set_bone_pose_position(4, Vector3(0, -0.5, 0))
	root.add_child(skeleton)
	return skeleton


func _memory() -> void:
	var skeleton := _rig()
	var memory := PoseMemory.new()
	skeleton.add_child(memory)
	memory.active = false
	var run := func(speed: float, frames: int) -> void:
		for i in frames:
			skeleton.position.x += speed / 60.0
			memory.advance(1.0 / 60.0)
	run.call(0.0, 10)
	_check(memory.lagged[3].origin.distance_to(skeleton.transform * skeleton.get_bone_global_pose(3).origin) < 0.001, "still body: no offset")
	run.call(5.0, 6)
	_check(memory.lagged[3].origin.x < skeleton.position.x - 0.02, "start: the flesh stays behind")
	run.call(5.0, 240)
	_check(absf(memory.lagged[3].origin.x - skeleton.position.x) < 0.005, "constant speed: no drag")
	run.call(0.0, 6)
	_check(memory.lagged[3].origin.x > skeleton.position.x + 0.02, "stop: the flesh goes on")
	run.call(5.0, 30)
	_check(memory.past[3].origin.distance_to(skeleton.transform * skeleton.get_bone_global_pose(3).origin) < 0.001, "running without moving a limb: nothing to smear")
	skeleton.position.x += 500.0
	memory.advance(1.0 / 60.0)
	_check(absf(memory.lagged[3].origin.x - skeleton.position.x) < 0.001, "teleport: nothing swings")
	_check(memory.flex[2] < 0.001, "straight joint: no bend")
	skeleton.set_bone_pose_rotation(2, Quaternion(Vector3.RIGHT, 1.2))
	memory.advance(1.0 / 60.0)
	_check(absf(memory.flex[2] - 1.2) < 0.01, "bent joint: bend in radians")
	skeleton.queue_free()


func _map() -> void:
	_check(VertexMap.softness_of("foot.L", 0, 0.5, 0.3) == 0.0, "feet never give way")
	_check(VertexMap.softness_of("tail_04", 3, 0.1, 0.3) > VertexMap.softness_of("tail_01", 0, 0.1, 0.3), "tail tip softer than its root")
	_check(VertexMap.softness_of("chest", 0, 0.3, 0.3, 1.0) > VertexMap.softness_of("chest", 0, 0.3, 0.3, -1.0), "belly softer than back")
	_check(VertexMap.softness_of("chest", 0, 0.3, 0.3) > VertexMap.softness_of("chest", 0, 0.05, 0.3), "flesh far from the bone is softer")
