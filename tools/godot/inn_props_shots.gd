## Evidence of D-057: Wren gathers a plant, makes a remedy at the bench, then in the
## common room of the inn takes, lifts, moves and puts down, through the same code
## a land uses.
##
## Usage: godot --path . --rendering-driver vulkan --resolution 1280x720 \
##   res://tools/godot/inn_props_shots.tscn -- <out_dir>
## With --write-movie the same run is the video; the stills are then skipped.
extends Node

const PLAYER := "res://src/gameplay/player/player.tscn"
const GATHER := "res://src/levels/stillmere/data/stillmere_gathering.json"

var _out := "user://shots"
var _movie := false
var _player: Player
var _field: FieldInteraction
var _camera: Camera3D


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_out = args[0]
	_movie = OS.get_cmdline_args().has("--write-movie")
	DirAccess.make_dir_recursive_absolute(_out)
	TranslationServer.set_locale("en")
	await _wait(3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.free()
	get_tree().paused = false
	var stage := _stage()
	var scene: PackedScene = load(PLAYER)
	_player = scene.instantiate()
	_player.position = Vector3(0.0, 0.05, 0.4)
	add_child(_player)
	_player.read_device_input = false
	var hud := Hud.new()
	add_child(hud)
	var world := StillmereWorld.new()
	var stores := Stores.new()
	_field = FieldInteraction.new()
	_field.setup(world, _player, stores)
	add_child(_field)
	var gathering := Gathering.new()
	stage.add_child(gathering)
	gathering.build(GATHER, func(_x: float, _z: float) -> float: return 0.0, -1.0, 2)
	for point in gathering.points:
		point.visible = String(point.name) == "herbs_landing"
		point.position = Vector3(0.0, 0.0, -0.5) if point.visible else Vector3(90.0, 0.0, 90.0)
	_field.gathering = gathering
	_camera = Camera3D.new()
	_camera.fov = 48.0
	_camera.near = 0.05
	add_child(_camera)
	_frame(Vector3(2.1, 1.3, -0.15), Vector3(0.0, 0.75, 0.0))
	_face(Vector3(0.0, 0.0, -0.5))
	await _wait(75)
	await _save("0_erbe_prima")
	_field._gather_with_gesture()
	await _wait(20)
	await _save("0_erbe_gesto")
	await _wait(70)
	for id: StringName in [&"clay", &"common_ink", &"herbs"]:
		stores.add_material(id, 4)
	var bench := _field.open_bench()
	bench.process_mode = Node.PROCESS_MODE_ALWAYS
	await _wait(50)
	await _save("0_banco")
	for id: StringName in bench._recipe_buttons:
		if bench.make(id):
			print("made ", id)
			break
	await _wait(60)
	await _save("0_banco_fatto")
	bench.close()
	gathering.points.clear()
	_field.gathering = null
	stage.free()

	var room := InteriorRoom.new()
	add_child(room)
	room.build(&"inn_common", InteriorRoom.load_data())
	_player.global_position = Vector3(-1.7, 0.05, 2.4)
	_player.velocity = Vector3.ZERO
	_player.reset_physics_interpolation()
	_face(Vector3(-1.7, 0.0, 1.4))
	_frame(Vector3(0.55, 1.7, 1.95), Vector3(-1.7, 0.85, 1.95))
	await _wait(60)
	await _save("1_davanti")
	await _act(Vector3(-1.77, 0.79, 1.67), "2_raccoglie")
	await _wait(30)
	await _act(Vector3(-1.834, 0.78, 1.19), "3_solleva")
	await _wait(20)
	await _walk(Vector3(-1.25, 0.0, 2.4))
	_face(Vector3(-1.45, 0.0, 1.4))
	await _wait(20)
	await _save("4_porta")
	_field.props.put_down()
	await _wait(100)
	await _save("5_posato")
	print("stores: coins %d taken %s" % [_field._stores.coins, GameSession.props.taken.keys()])
	world.free()
	get_tree().quit()


func _frame(from: Vector3, at: Vector3) -> void:
	_camera.position = from
	_camera.look_at(at)
	_camera.make_current()


## A patch of open ground with a low sun, for what happens outdoors.
func _stage() -> Node3D:
	var stage := Node3D.new()
	add_child(stage)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42.0, 35.0, 0.0)
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	stage.add_child(sun)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color("#A9BFC2")
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color("#8D93A0")
	sky.environment.ambient_light_energy = 0.7
	stage.add_child(sky)
	var ground := StaticBody3D.new()
	var collider := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(30.0, 0.2, 30.0)
	collider.shape = box
	collider.position.y = -0.1
	ground.add_child(collider)
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(30.0, 30.0)
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("#7E8F5A")
	plane.material = material
	mesh.mesh = plane
	ground.add_child(mesh)
	stage.add_child(ground)
	return stage


## Turns to the prop nearest `spot` and presses the interact key.
func _act(spot: Vector3, shot: String) -> void:
	_face(spot)
	await _wait(20)
	var body := _field.props.target
	print(shot, " ", _field.props.display_name(body) if body != null else "nothing")
	await _save(shot + "_prima")
	var animator := _field._animator
	print(
		"floor ", _player.is_on_floor(), " at ", _player.global_position, " clip ", animator.current
	)
	_field._use_prop()
	await _wait(30)
	await _save(shot)
	await _wait(45)
	print("after ", _field.props.mode, " ", _field.props.target)


func _face(spot: Vector3) -> void:
	var visual := _player.get("visual") as Node3D
	visual.rotation.y = MovementMath.yaw_of(spot - _player.global_position)


func _walk(to: Vector3) -> void:
	_player.read_device_input = false
	for i in 180:
		var way := to - _player.global_position
		way.y = 0.0
		if way.length() < 0.15:
			break
		_face(to)
		var local := way.normalized().rotated(Vector3.UP, -_player.camera_yaw)
		_player.input.move = Vector2(local.x, local.z) * 0.45
		await get_tree().physics_frame
	_player.input.move = Vector2.ZERO


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _save(label: String) -> void:
	if _movie:
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_out, label])
	print("saved ", label)
