extends GdUnitTestSuite
## The kelpie never appears or vanishes before Wren's eyes (docs/tech/pop-in.md): seen, it comes
## up out of the pool; unseen, it is already at its grass.

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"

var _world: StillmereWorld
var _scenes: KelpieScenes
var _camera: Camera3D


func before_test() -> void:
	GameSession.bestiary.load_state({})
	_world = scene_runner(WORLD).scene() as StillmereWorld
	await PhysicsTicks.run(self, 3)
	_scenes = _world.find_children("*", "KelpieScenes", true, false)[0]
	_scenes.set_physics_process(false)
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_world.add_child(_camera)
	_camera.make_current()


## Puts the eye 60 m from the grazing lawn, looking at it or away from it.
func _look(at_home: bool) -> void:
	var home := Vector3(KelpieScenes.HOME.x, 1.0, KelpieScenes.HOME.y)
	_camera.global_position = home + Vector3(40.0, 8.0, -45.0)
	_camera.look_at(home)
	if not at_home:
		_camera.rotate_y(PI)


func test_seen_it_comes_up_out_of_the_pool() -> void:
	_look(true)
	_scenes._wake()
	assert_float(_scenes.kelpie.depth()).is_greater(KelpieScenes.SUNK_DEPTH)
	assert_int(_scenes.mind.state).is_equal(KelpieMind.State.RETURNING)
	_scenes._act()
	assert_bool(_scenes.kelpie.is_moving()).is_true()


func test_unseen_it_is_already_at_its_grass() -> void:
	_look(false)
	_scenes._wake()
	var at := Vector2(_scenes.kelpie.position.x, _scenes.kelpie.position.z)
	assert_float(at.distance_to(KelpieScenes.HOME)).is_less(0.1)
	assert_int(_scenes.mind.state).is_equal(KelpieMind.State.GRAZING)
