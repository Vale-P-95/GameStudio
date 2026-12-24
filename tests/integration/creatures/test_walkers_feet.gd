extends GdUnitTestSuite
## Leshy and Wild Man walk, stop and are cut short: their feet stay where they land and the body
## never stops in one frame (docs/tools/creature-pipeline.md, "Il corpo nel gioco").

const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
const SECONDS := 9.0
## A foot is down below this height over its lowest (m), and slides above this speed (m/s).
const LOW := 0.03
const SLIDES := 0.25

var _body: Node3D
var _skeleton: Skeleton3D
var _soles: Array[int] = []
var _last: Array[Vector3] = []
var _downs := 0
var _slides := 0
var _floor_y := INF


func before_test() -> void:
	var land := StaticBody3D.new()
	land.collision_layer = 1
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	land.add_child(shape)
	add_child(auto_free(land))


func _bring(id: String) -> void:
	_body = auto_free((load(SCENE % [id, id]) as PackedScene).instantiate())
	_body.set(&"ground", func(_x: float, _z: float) -> float: return 0.0)
	add_child(_body)
	_skeleton = _body.get_node("Model").find_children("*", "Skeleton3D", true, false)[0]
	_soles.assign([_skeleton.find_bone("toe.L"), _skeleton.find_bone("toe.R")])
	_last.clear()
	_downs = 0
	_slides = 0
	_floor_y = INF


func _look() -> void:
	var delta := _body.get_process_delta_time()
	for i in _soles.size():
		var at := _skeleton.get_global_transform_interpolated()
		var sole := at * _skeleton.get_bone_global_pose(_soles[i]).origin
		if _last.size() == _soles.size():
			var step := sole - _last[i]
			step.y = 0.0
			if maxf(sole.y, _last[i].y) < _floor_y + LOW:
				_downs += 1
				_slides += int(step.length() / delta > SLIDES)
			_last[i] = sole
		else:
			_last.append(sole)
		_floor_y = minf(_floor_y, sole.y)


## Walks a bent way and watches the feet until well after he has stopped.
func _watch_the_walk() -> float:
	_skeleton.skeleton_updated.connect(_look)
	_body.call(&"walk", [Vector2(1.0, 2.5), Vector2(-1.0, 4.0)] as Array[Vector2])
	var before := _body.position
	var speed := 0.0
	var hardest := 0.0
	for i in roundi(SECONDS * Engine.physics_ticks_per_second):
		await get_tree().physics_frame
		var now := _body.position.distance_to(before) * Engine.physics_ticks_per_second
		hardest = maxf(hardest, speed - now)
		speed = now
		before = _body.position
	assert_bool(_body.call(&"is_walking")).is_false()
	print("%s: scivola %.0f%%, frenata %.2f" % [_body.name, 100.0 * _slides / _downs, hardest])
	return hardest


func test_the_wild_man_stands_on_his_feet() -> void:
	_bring("wild_man")
	(_body as WildMan).stand_at(Vector2.ZERO, Vector2(0.0, 5.0))
	var hardest := await _watch_the_walk()
	assert_int(_downs).is_greater(200)
	assert_float(float(_slides) / _downs).is_less(0.12)
	assert_float(hardest).is_less(0.15)


func test_the_leshy_stands_on_his_feet() -> void:
	_bring("leshy")
	(_body as Leshy).appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await PhysicsTicks.run(self, roundi((Leshy.WAKE_TIME + 0.4) * Engine.physics_ticks_per_second))
	var hardest := await _watch_the_walk()
	assert_int(_downs).is_greater(200)
	assert_float(float(_slides) / _downs).is_less(0.12)
	assert_float(hardest).is_less(0.15)
