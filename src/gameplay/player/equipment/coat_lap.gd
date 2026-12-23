## Folds a coat over and around the thighs when Wren crouches.
##
## The folds are shapes of the outfit mesh, `drape_<left>_<right>`, each settled
## by a cloth simulation with the thighs raised by those degrees, see
## drape_coat.py. This modifier reads how far each thigh is raised and blends the
## four shapes around that pair. Below FOLD_FROM the coat moves as before.
class_name CoatLap
extends SkeletonModifier3D

const PREFIX := "drape_"
## Sleeve folds, one shape for each arm, made with the elbow bent by ELBOW_AT.
const ELBOW_PREFIX := "elbow_"
const ELBOW_AT := 90.0
const ELBOW_MOST := 1.15
## Knee folds, one shape for each leg, made with the knee bent by KNEE_AT.
const KNEE_PREFIX := "knee_"
const KNEE_AT := 110.0
const KNEE_MOST := 1.3
## Back of the coat over a leg left behind while the other one is raised (a
## run): one shape for each side, whole at TRAIL_FULL degrees of flexion with the
## other thigh at TRAIL_OTHER.y or more, gone at TRAIL_FROM or TRAIL_OTHER.x.
const TRAIL_PREFIX := "trail_"
const TRAIL_FROM := 32.0
const TRAIL_FULL := -12.0
const TRAIL_MOST := 1.15
const TRAIL_OTHER := Vector2(28.0, 73.0)
## Thigh flexion (degrees from straight down) under which a leg folds nothing.
const FOLD_FROM := 20.0
## Share of the springs' swing that is left when the coat is fully folded: the
## simulated folds already hang, the springs only keep them alive.
const SWING_LEFT := 0.3

## Wren's mesh with the shapes.
var mesh: MeshInstance3D
var _bones := PackedInt32Array()
## Degrees at which there are shapes, ascending, starting from FOLD_FROM.
var _levels := PackedFloat32Array([FOLD_FROM])
## Shape index for each pair of levels (left * count + right), -1 for none.
var _shapes := PackedInt32Array()
var _tails: Array[Dictionary] = []
## One entry for each sleeve shape: shape, upper arm and forearm indices.
var _elbows: Array[Vector3i] = []
## One entry for each knee shape: shape, thigh and shin indices.
var _knees: Array[Vector3i] = []
## Shapes of the left and right leg left behind, -1 for none.
var _trails := Vector2i(-1, -1)


## Adds the modifier to `skeleton` when `dressed` has the shapes, or returns null.
static func attach(skeleton: Skeleton3D, dressed: MeshInstance3D) -> CoatLap:
	var lap := CoatLap.new()
	lap.name = "CoatLap"
	lap.mesh = dressed
	if not lap._find(skeleton):
		lap.free()
		return null
	skeleton.add_child(lap)
	return lap


## How much of each level a thigh raised by `degrees` takes: the two levels
## around it share the weight, which always adds up to 1.
static func level_weights(degrees: float, levels: PackedFloat32Array) -> PackedFloat32Array:
	var weights := PackedFloat32Array()
	weights.resize(levels.size())
	if levels.is_empty():
		return weights
	var last := levels.size() - 1
	for i in last:
		if degrees < levels[i + 1]:
			var t := clampf(inverse_lerp(levels[i], levels[i + 1], degrees), 0.0, 1.0)
			weights[i] = 1.0 - t
			weights[i + 1] = t
			return weights
	weights[last] = 1.0
	return weights


## Flexion in degrees of a thigh, given the global poses of hips and thigh
## (both bones point along +Y; the hips face +Z).
static func flexion(hips: Transform3D, thigh: Transform3D) -> float:
	var along := hips.basis.orthonormalized().inverse() * thigh.basis.y.normalized()
	return rad_to_deg(atan2(along.z, -along.y))


## How much of the sleeve folds shows with these arm bones, 0 for a straight arm.
static func elbow_weight(upper_arm: Transform3D, forearm: Transform3D) -> float:
	var bend := rad_to_deg(upper_arm.basis.y.angle_to(forearm.basis.y))
	return clampf(bend / ELBOW_AT, 0.0, ELBOW_MOST)


## How much of the knee folds shows with these leg bones, 0 for a straight leg.
## It follows the square of the half angle, like the volume skinning loses.
static func knee_weight(thigh: Transform3D, shin: Transform3D) -> float:
	var bend := thigh.basis.y.angle_to(shin.basis.y)
	var full := sin(deg_to_rad(KNEE_AT) * 0.5)
	return clampf(pow(sin(bend * 0.5) / full, 2.0), 0.0, KNEE_MOST)


## How much the coat makes room for a leg left behind at `degrees` of flexion
## while the other thigh is raised by `other`.
static func trail_weight(degrees: float, other: float) -> float:
	var behind := clampf(inverse_lerp(TRAIL_FROM, TRAIL_FULL, degrees), 0.0, TRAIL_MOST)
	return behind * clampf(inverse_lerp(TRAIL_OTHER.x, TRAIL_OTHER.y, other), 0.0, 1.0)


## Shape and bone indices of a joint shape such as `elbow_L`.
static func joint_shape(
	skeleton: Skeleton3D, index: int, side: String, upper: String, lower: String
) -> Vector3i:
	return Vector3i(
		index, skeleton.find_bone(upper + "." + side), skeleton.find_bone(lower + "." + side)
	)


func _find(skeleton: Skeleton3D) -> bool:
	var shapes := mesh.mesh as ArrayMesh
	if shapes == null:
		return false
	var pairs := {}
	for i in shapes.get_blend_shape_count():
		var shape := String(shapes.get_blend_shape_name(i))
		if shape.begins_with(ELBOW_PREFIX):
			var side := shape.trim_prefix(ELBOW_PREFIX)
			_elbows.append(joint_shape(skeleton, i, side, "DEF-upper_arm", "DEF-forearm"))
		elif shape.begins_with(KNEE_PREFIX):
			var side := shape.trim_prefix(KNEE_PREFIX)
			_knees.append(joint_shape(skeleton, i, side, "DEF-thigh", "DEF-shin"))
		elif shape == TRAIL_PREFIX + "L":
			_trails.x = i
		elif shape == TRAIL_PREFIX + "R":
			_trails.y = i
		if not shape.begins_with(PREFIX):
			continue
		var pair := Vector2(float(shape.get_slice("_", 1)), float(shape.get_slice("_", 2)))
		pairs[pair] = i
		for degrees: float in [pair.x, pair.y]:
			if not _levels.has(degrees):
				_levels.append(degrees)
	for bone: String in ["DEF-hips", "DEF-thigh.L", "DEF-thigh.R"]:
		_bones.append(skeleton.find_bone(bone))
	if pairs.is_empty() or _bones.has(-1):
		return false
	_levels.sort()
	for left in _levels:
		for right in _levels:
			_shapes.append(pairs.get(Vector2(left, right), -1))
	for i in skeleton.get_bone_count():
		if skeleton.get_bone_name(i).begins_with("CLOTH-"):
			_tails.append({"bone": i, "rest": skeleton.get_bone_rest(i)})
	return true


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or not is_instance_valid(mesh):
		return
	var hips := skeleton.get_bone_global_pose(_bones[0])
	var raised := Vector2(
		flexion(hips, skeleton.get_bone_global_pose(_bones[1])),
		flexion(hips, skeleton.get_bone_global_pose(_bones[2]))
	)
	var left := level_weights(raised.x, _levels)
	var right := level_weights(raised.y, _levels)
	if _trails.x >= 0:
		mesh.set_blend_shape_value(_trails.x, trail_weight(raised.x, raised.y))
	if _trails.y >= 0:
		mesh.set_blend_shape_value(_trails.y, trail_weight(raised.y, raised.x))
	for i in _shapes.size():
		if _shapes[i] >= 0:
			var weight := left[i / _levels.size()] * right[i % _levels.size()]
			mesh.set_blend_shape_value(_shapes[i], weight)
	for arm in _elbows:
		mesh.set_blend_shape_value(
			arm.x,
			elbow_weight(
				skeleton.get_bone_global_pose(arm.y), skeleton.get_bone_global_pose(arm.z)
			)
		)
	for leg in _knees:
		mesh.set_blend_shape_value(
			leg.x,
			knee_weight(
				skeleton.get_bone_global_pose(leg.y), skeleton.get_bone_global_pose(leg.z)
			)
		)
	var folded := 1.0 - left[0] * right[0]
	var calm := folded * (1.0 - SWING_LEFT)
	for tail in _tails:
		var rest: Transform3D = tail.rest
		var turn := skeleton.get_bone_pose_rotation(tail.bone)
		skeleton.set_bone_pose_rotation(
			tail.bone, turn.slerp(rest.basis.get_rotation_quaternion(), calm)
		)
