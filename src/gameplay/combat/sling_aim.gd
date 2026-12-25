## Where a sling shot goes: its start and speed, the point where it comes down
## and the light pull toward a target for the gamepad (I-156).
class_name SlingAim
extends RefCounted

## Things the pull may choose besides creatures (a bell, a lantern).
const TARGET_GROUP := &"sling_target"
## Widest angle of the pull, at full strength, in degrees.
const PULL_DEGREES := 5.0
## The stone's path is checked in straight steps this long, in seconds.
const STEP := 0.05
const HAND_HEIGHT := 1.4
const HAND_REACH := 0.5
## World and creature hurtboxes, as for the stone itself.
const MASK := 1 | 16


## Flat direction Wren aims at: the locked creature, else the view.
static func direction(player: Player) -> Vector3:
	var aim := player.camera_rig.forward() if player.camera_rig != null else player.facing()
	if player.lock_on.is_locked():
		aim = player.lock_on.target_point() - player.global_position
	aim.y = 0.0
	return aim.normalized() if aim.length_squared() > 0.0001 else player.facing()


## Start point and velocity of a shot thrown now at `charge` (0 to 1).
static func launch(player: Player, charge: float) -> PackedVector3Array:
	var origin := player.global_position + Vector3.UP * HAND_HEIGHT + player.facing() * HAND_REACH
	var aim := direction(player)
	var profile := player.shooter.profile
	var speed := profile.speed_at(charge)
	if player.lock_on.is_locked():
		# The view follows the foe by itself, so the crosshair cannot be put on it: the shot goes to
		# the foe, raised or not.
		var goal := player.lock_on.target_point()
		aim = SlingStone.lead_for_drop(origin, goal, speed, profile.gravity_scale) - origin
	elif player.is_aiming() and player.camera_rig != null:
		# Aimed shot: toward the crosshair, lifted for the stone's small drop.
		var hit := player.camera_rig.aim_hit()
		if hit.has("point"):
			aim = (
				SlingStone.lead_for_drop(origin, hit["point"], speed, profile.gravity_scale)
				- origin
			)
	return [origin, aim.normalized() * speed]


## Where a stone with this start and velocity first touches something:
## {position, normal, collider}, or empty if it flies out of its lifetime.
static func landing(
	space: PhysicsDirectSpaceState3D,
	origin: Vector3,
	velocity: Vector3,
	exclude: Array[RID],
	lifetime := 2.0,
	gravity_scale := SlingStone.DEFAULT_GRAVITY_SCALE
) -> Dictionary:
	var at := origin
	var speed := velocity
	var query := PhysicsRayQueryParameters3D.new()
	query.collision_mask = MASK
	query.collide_with_areas = true
	query.exclude = exclude
	for i in ceili(lifetime / STEP):
		speed.y -= 9.8 * gravity_scale * STEP
		query.from = at
		at += speed * STEP
		query.to = at
		var hit := space.intersect_ray(query)
		if not hit.is_empty():
			return hit
	return {}


## Index of the point nearest to the view's centre line and within `degrees`
## of it, or -1. Pure, for tests.
static func nearest_in_cone(
	from: Vector3, forward: Vector3, points: PackedVector3Array, degrees: float
) -> int:
	var best := -1
	var narrowest := deg_to_rad(degrees)
	for i in points.size():
		var angle := forward.angle_to(points[i] - from)
		if angle <= narrowest:
			narrowest = angle
			best = i
	return best


## The creature or target the pull chooses from the camera's view, or null.
## `strength` is the comfort setting, 0 to 1.
static func pull(camera: Camera3D, strength: float, reach: float, exclude: Array[RID]) -> Node3D:
	if strength <= 0.0:
		return null
	var from := camera.global_position
	var nodes: Array[Node3D] = []
	var points := PackedVector3Array()
	for group: StringName in [LockOn.GROUP, TARGET_GROUP]:
		for node: Node3D in camera.get_tree().get_nodes_in_group(group):
			var point := LockOn.point_of(node)
			if from.distance_to(point) <= reach:
				nodes.append(node)
				points.append(point)
	var best := nearest_in_cone(
		from, -camera.global_basis.z, points, PULL_DEGREES * minf(strength, 1.0)
	)
	if best < 0:
		return null
	# Never through a wall: only the world is asked, not the target itself.
	var sight := PhysicsRayQueryParameters3D.create(from, points[best], 1, exclude)
	var wall := camera.get_world_3d().direct_space_state.intersect_ray(sight)
	if not wall.is_empty() and not _is_part_of(wall["collider"], nodes[best]):
		return null
	return nodes[best]


static func _is_part_of(collider: Object, node: Node3D) -> bool:
	var found := collider as Node
	return found != null and (found == node or node.is_ancestor_of(found))
