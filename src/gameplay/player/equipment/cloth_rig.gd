## Swings a mantle that is skinned to CLOTH-* chains and keeps it off the arms.
##
## A cloth accessory (capelet, cape, shawl) carries its own small skeleton:
## CLOTH-root, then radial chains CLOTH-<k>.1 (shoulder to mid) and CLOTH-<k>.2
## (mid to hem), see build_outfit_v2.py. ClothRig adds one SpringBoneSimulator3D
## setting per chain to that skeleton and four capsule colliders that follow the
## body's upper arms and forearms each frame. Cost: 8 chains of 2 joints and 4
## capsules, a few hundred operations a frame.
class_name ClothRig
extends Node

const BONE_PREFIX := "CLOTH-"
## Body bones the colliders follow, with their length (m) and radius (m).
const ARMS := {
	&"DEF-upper_arm.L": Vector2(0.31, 0.065),
	&"DEF-upper_arm.R": Vector2(0.31, 0.065),
	&"DEF-forearm.L": Vector2(0.21, 0.05),
	&"DEF-forearm.R": Vector2(0.21, 0.05),
}

var cloth_skeleton: Skeleton3D
var body_skeleton: Skeleton3D
var simulator: SpringBoneSimulator3D
var _colliders: Dictionary = {}


## Adds a ClothRig under `model` when it holds a skeleton with cloth chains.
## Returns null otherwise (rigid accessories).
static func attach(model: Node, body: Skeleton3D, settings: Accessory) -> ClothRig:
	var cloth := find_cloth_skeleton(model)
	if cloth == null or body == null:
		return null
	var rig := ClothRig.new()
	rig.name = "ClothRig"
	model.add_child(rig)
	rig.setup(cloth, body, settings)
	return rig


## First Skeleton3D under `node` that has a CLOTH-*.1 bone, or null.
static func find_cloth_skeleton(node: Node) -> Skeleton3D:
	for skeleton in node.find_children("*", "Skeleton3D", true, false):
		if not chain_roots(skeleton as Skeleton3D).is_empty():
			return skeleton as Skeleton3D
	return null


## Names of the CLOTH-<k>.1 bones that have a CLOTH-<k>.2 child, sorted.
static func chain_roots(skeleton: Skeleton3D) -> PackedStringArray:
	var roots := PackedStringArray()
	for i in skeleton.get_bone_count():
		var bone_name := skeleton.get_bone_name(i)
		if bone_name.begins_with(BONE_PREFIX) and bone_name.ends_with(".1"):
			if skeleton.find_bone(bone_name.trim_suffix(".1") + ".2") >= 0:
				roots.append(bone_name)
	roots.sort()
	return roots


## Builds the simulator and the arm colliders.
func setup(cloth: Skeleton3D, body: Skeleton3D, settings: Accessory) -> void:
	cloth_skeleton = cloth
	body_skeleton = body
	simulator = SpringBoneSimulator3D.new()
	simulator.name = "ClothSprings"
	var roots := chain_roots(cloth)
	simulator.setting_count = roots.size()
	for i in roots.size():
		var end_name := roots[i].trim_suffix(".1") + ".2"
		simulator.set_root_bone_name(i, roots[i])
		simulator.set_end_bone_name(i, end_name)
		simulator.set_extend_end_bone(i, true)
		simulator.set_end_bone_length(i, _segment_length(cloth, roots[i], end_name))
		simulator.set_stiffness(i, settings.cloth_stiffness)
		simulator.set_drag(i, settings.cloth_drag)
		simulator.set_gravity(i, settings.cloth_gravity)
		simulator.set_radius(i, settings.cloth_radius)
		simulator.set_enable_all_child_collisions(i, true)
	for bone: StringName in ARMS:
		if body.find_bone(bone) < 0:
			continue
		var capsule := SpringBoneCollisionCapsule3D.new()
		capsule.name = "Collide_" + String(bone).validate_node_name()
		var size: Vector2 = ARMS[bone]
		capsule.radius = size.y
		capsule.height = size.x + 2.0 * size.y
		simulator.add_child(capsule)
		_colliders[bone] = capsule
	cloth.add_child(simulator)
	follow_arms()


## Moves each capsule onto its arm bone (centred along the bone's +Y).
func follow_arms() -> void:
	if body_skeleton == null or not body_skeleton.is_inside_tree():
		return
	for bone: StringName in _colliders:
		var capsule: SpringBoneCollisionCapsule3D = _colliders[bone]
		if not capsule.is_inside_tree():
			continue
		var pose := (
			body_skeleton.global_transform
			* body_skeleton.get_bone_global_pose(body_skeleton.find_bone(bone))
		)
		var length: float = (ARMS[bone] as Vector2).x
		capsule.global_transform = pose.translated_local(Vector3(0.0, length * 0.5, 0.0))


## The arm colliders, by body bone.
func colliders() -> Dictionary:
	return _colliders


func _process(_delta: float) -> void:
	follow_arms()


static func _segment_length(skeleton: Skeleton3D, from_bone: String, to_bone: String) -> float:
	var a := skeleton.get_bone_global_rest(skeleton.find_bone(from_bone)).origin
	var b := skeleton.get_bone_global_rest(skeleton.find_bone(to_bone)).origin
	return maxf(a.distance_to(b), 0.02)
