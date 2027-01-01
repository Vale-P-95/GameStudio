## Gives bent joints the flesh that bones alone cannot: round elbows, full armpits,
## a biceps that swells.
##
## The new Wren body (tools/blender/wren/corpo-nuovo) carries corrective shapes named
## `cor_<zone>_<pose>_L/R`. This modifier reads how far each joint is bent and turns
## on the matching shapes. The rule is the one of `gioco.py` there, and its numbers
## come from the JSON that the same scripts write: change both together.
## It must run after every modifier that moves the limbs, LimbHelpers included.
class_name LimbCorrectives
extends SkeletonModifier3D

const SIDES := ["L", "R"]
## Mirrors a turn of the right side so that the left side rule reads it.
const MIRROR := Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1))
## The rule may ask for a little less than nothing or more than everything.
const LOWEST := -0.2
const HIGHEST := 1.15
## A change smaller than this is not worth a mesh update.
const STEP := 0.002

## Entries of zone, bone, parent, side, targets (one list per shape) and last weights.
var _joints: Array[Dictionary] = []


## Adds the modifier to `skeleton` for the meshes that hold corrective shapes,
## or returns null when there are none.
static func attach(skeleton: Skeleton3D, rule: Dictionary) -> LimbCorrectives:
	var correctives := LimbCorrectives.new()
	correctives.name = "LimbCorrectives"
	correctives._find_shapes(skeleton, rule)
	if correctives._joints.is_empty():
		correctives.free()
		return null
	skeleton.add_child(correctives)
	return correctives


## Weights of a hinge (elbow, knee) bent by `turn`, one for each of its angles.
static func hinge_weights(zone: Dictionary, turn: Basis) -> PackedFloat32Array:
	var along := _vector(zone.along)
	var bent := Quaternion(along, (turn * along).normalized())
	var degrees := rad_to_deg(bent.get_angle()) * bent.get_axis().dot(_vector(zone.axis))
	var weights := PackedFloat32Array()
	var angles: Array = zone.angles
	for i in angles.size():
		var before: float = angles[i - 1] if i > 0 else 0.0
		var weight := clampf((degrees - before) / (angles[i] - before), 0.0, 1.0)
		if i + 1 < angles.size() and degrees > angles[i]:
			weight = clampf(1.0 - (degrees - angles[i]) / (angles[i + 1] - angles[i]), 0.0, 1.0)
		weights.append(weight)
	return weights


## Weights of a ball joint whose limb points along `direction`, one for each pose.
static func ball_weights(zone: Dictionary, direction: Vector3) -> PackedFloat32Array:
	var distances := PackedFloat32Array()
	for centre: Array in zone.centres:
		distances.append(acos(clampf(direction.dot(_vector(centre)), -1.0, 1.0)))
	var weights := PackedFloat32Array()
	for row in range(1, distances.size()):
		var weight := 0.0
		for i in distances.size():
			weight += zone.inverse[row][i] * distances[i]
		weights.append(clampf(weight, LOWEST, HIGHEST))
	return weights


func _find_shapes(skeleton: Skeleton3D, rule: Dictionary) -> void:
	var meshes := skeleton.find_children("*", "MeshInstance3D", true, false)
	for zone: Dictionary in rule.zones:
		for side: String in SIDES:
			var bone := skeleton.find_bone("%s.%s" % [zone.bone, side])
			var targets: Array[Array] = []
			var found := false
			for shape: String in zone.shapes:
				var target: Array = []
				for mesh: MeshInstance3D in meshes:
					var index := mesh.find_blend_shape_by_name("%s_%s" % [shape, side])
					if index >= 0:
						target.append([mesh, index])
						found = true
				targets.append(target)
			if bone < 0 or not found:
				continue
			var parent := -1
			if zone.has("parent"):
				parent = skeleton.find_bone("%s.%s" % [zone.parent, side])
			var last := PackedFloat32Array()
			last.resize(targets.size())
			(
				_joints
				. append(
					{
						"zone": zone,
						"bone": bone,
						"parent": parent,
						"mirrored": side == "R",
						"targets": targets,
						"last": last,
					}
				)
			)


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	for joint in _joints:
		var turn := _turn(skeleton, joint.bone, joint.mirrored)
		var weights: PackedFloat32Array
		if joint.zone.has("angles"):
			weights = hinge_weights(joint.zone, turn)
		else:
			var direction := turn * _vector(joint.zone.along)
			if joint.parent >= 0:
				direction = _turn(skeleton, joint.parent, joint.mirrored) * direction
			weights = ball_weights(joint.zone, direction.normalized())
		_apply(joint, weights)


func _apply(joint: Dictionary, weights: PackedFloat32Array) -> void:
	var last: PackedFloat32Array = joint.last
	for i in weights.size():
		if absf(weights[i] - last[i]) < STEP:
			continue
		last[i] = weights[i]
		for target: Array in joint.targets[i]:
			(target[0] as MeshInstance3D).set_blend_shape_value(target[1], weights[i])
	joint.last = last


## Turn of a bone away from rest, in model axes, as if it were on the left side.
func _turn(skeleton: Skeleton3D, bone: int, mirrored: bool) -> Basis:
	var rest := skeleton.get_bone_rest(bone).basis
	var model := skeleton.get_bone_global_rest(bone).basis
	var turn := model * rest.inverse() * Basis(skeleton.get_bone_pose_rotation(bone))
	turn = turn * model.inverse()
	return MIRROR * turn * MIRROR if mirrored else turn


static func _vector(numbers: Array) -> Vector3:
	return Vector3(numbers[0], numbers[1], numbers[2])
