## Takes the real player up and down every ladder of a level and prints where she ends.
## Usage: godot --headless --path . res://tools/godot/ladder_walk.tscn -- stillmere|hollow_plains
## Exits with 1 when a ladder cannot be taken both ways.
extends Node

const WORLDS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"hollow_plains": "res://src/levels/hollow_plains/hollow_plains_world.tscn",
}
const CLIMB_FRAMES := 420

var _player: Player
var _world: Node
var _problems := 0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_world = load(WORLDS[args[0] if not args.is_empty() else "stillmere"]).instantiate()
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_player = _world.find_child("Player", true, false) as Player
	_player.read_device_input = false
	await _wait(60)
	var ladders := get_tree().get_nodes_in_group(KitLadder.GROUP)
	print("ladders: %d" % ladders.size())
	for node in ladders:
		await _check(node as KitLadder)
	print("ladder walk: %d problems" % _problems)
	get_tree().quit(mini(_problems, 1))


func _check(ladder: KitLadder) -> void:
	var ladder_name := String(ladder.get_parent().name)
	if ladder_name == "Body":
		ladder_name = String(ladder.get_parent().get_parent().name)
	# From below: on whatever is under the foot of the ladder, walking at it.
	var start := ladder.foot + ladder.normal * 0.7
	var space := _player.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(
		Vector3(start.x, ladder.top.y - 1.0, start.z),
		Vector3(start.x, start.y - 3.0, start.z),
		_player.collision_mask
	)
	var ground := space.intersect_ray(query)
	start.y = (ground["position"] as Vector3).y if not ground.is_empty() else ladder.foot.y
	# The ground of the terrain has no collider away from the camera.
	if _world.has_method(&"height_at"):
		start.y = maxf(start.y, float(_world.call(&"height_at", start.x, start.z)))
	await _put(start, -ladder.normal)
	var up := await _drive(-ladder.normal, ladder, true)
	var from_top := _player.global_position
	await _put(ladder.exit + Vector3.UP * 0.05, ladder.normal)
	var down := await _drive(ladder.normal, ladder, false)
	if not up or not down:
		_problems += 1
	print(
		(
			"%s at %s: from y %.2f up %s (ends %.2f, deck %.2f), down %s (ends %.2f)"
			% [
				ladder_name,
				ladder.top.snappedf(0.1),
				start.y,
				up,
				from_top.y,
				ladder.top.y,
				down,
				_player.global_position.y
			]
		)
	)


## Holds the stick along `way` until the ladder is done; true when Wren got where it leads.
func _drive(way: Vector3, ladder: KitLadder, upward: bool) -> bool:
	var climbed := false
	for i in CLIMB_FRAMES:
		_player.camera_rig.yaw = MovementMath.yaw_of(way)
		var climbing := _player.state == Player.State.CLIMB
		climbed = climbed or climbing
		if climbed and not climbing:
			break
		# Upwards is forward; on the ladder the way down is the stick pulled back.
		_player.input.move = Vector2(0, 1 if climbing and not upward else -1)
		if not upward and climbing:
			# Let go first: the push that walked her to the edge is ignored until then.
			_player.input.move = Vector2.ZERO if i < 40 else Vector2(0, 1)
		await _wait(1)
	_player.input.move = Vector2.ZERO
	await _wait(60)
	if not climbed:
		return false
	var height := _player.global_position.y
	return absf(height - ladder.top.y) < 0.25 if upward else height < ladder.top.y - 0.8


func _put(at: Vector3, look: Vector3) -> void:
	_player.input.move = Vector2.ZERO
	_player._set_state(Player.State.MOVE)
	_player.global_position = at
	_player.velocity = Vector3.ZERO
	_player.visual.rotation.y = MovementMath.yaw_of(look)
	_player.camera_rig.yaw = _player.visual.rotation.y
	_player.reset_physics_interpolation()
	_player.traversal.forget_fall()
	await _wait(10)


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().physics_frame
