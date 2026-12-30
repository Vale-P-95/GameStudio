## Wren picks something up, the same way for every thing in the world: she steps up to it, bends
## or reaches, and it is hers when the hand closes. Used by plants, keepsakes and weapons.
class_name PickUp
extends RefCounted

## Seconds of kneeling for something on the ground, and of reaching to a table (old body).
const KNEEL_TIME := 2.2
const REACH_TIME := 1.4
## A thing this far over her feet is taken standing (m).
const TABLE := 0.5
## Longest walk up to a thing, and how long she may be held up by something in the way (s).
const WALK_TIME := 1.8
const STUCK_TIME := 0.3


## Plays the whole gesture; `act` is called when the hand closes on the thing at `at`. `thing`, if
## given, is what she is seen holding until it is put away. False if a blow broke it off before.
static func play(player: Player, at: Vector3, act: Callable, thing: Node3D = null) -> bool:
	player.read_device_input = false
	player.input.move = Vector2.ZERO
	var done := false
	if player.real_wren != null:
		done = await _play_real(player, at, act, thing)
	else:
		await _play_old(player, at, act)
		done = true
	if is_instance_valid(player):
		player.input.move = Vector2.ZERO
		player.read_device_input = true
	return done


static func _play_old(player: Player, at: Vector3, act: Callable) -> void:
	var to := at - player.global_position
	if player.visual != null and Vector2(to.x, to.z).length() > 0.05:
		player.visual.rotation.y = MovementMath.yaw_of(to)
	player.velocity = Vector3.ZERO
	var high := to.y > TABLE
	var seconds := REACH_TIME if high else KNEEL_TIME
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	if animator != null:
		animator.gesture(&"reach" if high else &"pickup", seconds)
	await player.get_tree().create_timer(seconds * 0.55).timeout
	act.call()
	await player.get_tree().create_timer(seconds * 0.45).timeout


static func _play_real(player: Player, at: Vector3, act: Callable, thing: Node3D) -> bool:
	var wren := player.real_wren
	var tree := player.get_tree()
	await _walk_to(player, at, wren.pick_distance(at))
	while is_instance_valid(player) and wren.is_moving_sword() and _is_free(player):
		await tree.physics_frame
	if not is_instance_valid(player) or not _is_free(player):
		return false
	wren.start_pick(at)
	while is_instance_valid(player) and wren.is_picking() and not wren.has_closed():
		await tree.physics_frame
	if not is_instance_valid(player) or not wren.is_picking():
		return false
	if is_instance_valid(thing):
		wren.hold_picked(thing)
	act.call()
	while is_instance_valid(player) and wren.is_picking() and not wren.has_put_away():
		await tree.physics_frame
	return true


static func _is_free(player: Player) -> bool:
	return player.state == Player.State.MOVE


## Walks her until the thing is at arm's length, or something stops her.
static func _walk_to(player: Player, at: Vector3, distance: float) -> void:
	var was_walking := player.input.walking
	var left := WALK_TIME
	var held_up := 0.0
	var tree := player.get_tree()
	while left > 0.0 and held_up < STUCK_TIME and _is_free(player):
		var way := (at - player.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < distance + 0.06:
			break
		var local := way.normalized().rotated(Vector3.UP, -player.camera_yaw)
		player.input.walking = true
		player.input.move = Vector2(local.x, local.z)
		await tree.physics_frame
		if not is_instance_valid(player):
			return
		var delta := player.get_physics_process_delta_time()
		left -= delta
		held_up = 0.0 if player.velocity.length() > 0.2 else held_up + delta
	player.input.walking = was_walking
	player.input.move = Vector2.ZERO
