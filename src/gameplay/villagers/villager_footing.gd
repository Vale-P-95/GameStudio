## The feet of a villager: they stand still while the body above them turns, bends or stops, and
## take a short step when it has gone too far. CreatureFooting on the skeleton of the villagers,
## who stand on two legs almost straight: there the knee of a leg pulled a little farther would
## snap, so the hips sink instead and the leg is never quite straight.
class_name VillagerFooting
extends CreatureFooting

## Longest a leg is pulled, in legs, and from where it begins to resist.
const STRAIGHT := 0.985
const RESISTS := 0.955
const SINK_EASE := 12.0
## People step on what is lower than this over their own ground (m): a doorstep and not a bench.
const HIGHEST_STEP := 0.26
## People who shift a foot hardly lift it (legs).
const STEP_RISE := 0.095

## How far the body is over the floor its feet are on, for who sits (m): their legs are lowered
## by SeatedLegs, and not here.
var drop := 0.0

var _sink := 0.0
var _delta := 0.0


func configure(body: Node3D, skeleton: Skeleton3D) -> bool:
	_body = body
	_hips = skeleton.find_bone("DEF-hips")
	for side: String in [".L", ".R"]:
		_add(skeleton, "DEF-thigh", "DEF-shin", "DEF-foot", "DEF-toe", side)
	# Farther than this nobody can tell, and each foot costs a ray.
	reach_of_view = 22.0
	step_time = 0.34
	return not legs.is_empty()


func _process_modification_with_delta(delta: float) -> void:
	_delta = delta
	super(delta)


## The hips sink with the lowest foot, and as much as the most stretched leg asks for.
func _tilt_trunk(skeleton: Skeleton3D, frame: Transform3D) -> void:
	super(skeleton, frame)
	var lowest := INF
	for leg in legs:
		lowest = minf(lowest, leg.land)
	lowest += _trunk_relief
	var most := 0.0
	for leg in legs:
		var hip := frame * skeleton.get_bone_global_pose(leg.upper).origin
		var foot := frame * skeleton.get_bone_global_pose(leg.foot).origin
		var goal := foot + leg.offset + Vector3.UP * (leg.lift + leg.land + leg.relief - lowest)
		var flat := Vector2(goal.x - hip.x, goal.z - hip.z).length()
		var longest := leg.length * maxf(STRAIGHT, minf(hip.distance_to(foot) / leg.length, 0.999))
		var room := sqrt(maxf(longest * longest - flat * flat, 0.0))
		most = maxf(most, hip.y - goal.y - room)
	_sink = lerpf(_sink, clampf(most, 0.0, 0.12), 1.0 - exp(-SINK_EASE * _delta))
	if _sink < 0.0005:
		return
	var pose := skeleton.get_bone_global_pose(_hips)
	pose.origin -= frame.basis.inverse() * Vector3.UP * _sink
	skeleton.set_bone_global_pose(_hips, pose)


## Near its full length the leg gives way little by little, or the knee would jump forward the
## moment the foot comes closer.
func _reach(skeleton: Skeleton3D, leg: Leg, goal: Vector3) -> void:
	var hip := skeleton.get_bone_global_pose(leg.upper).origin
	var knee := skeleton.get_bone_global_pose(leg.lower).origin
	var foot := skeleton.get_bone_global_pose(leg.foot).origin
	var length := hip.distance_to(knee) + knee.distance_to(foot)
	# A clip that has the leg straighter than this keeps it so.
	var from := maxf(RESISTS, hip.distance_to(foot) / length) * length
	var rest := length * 0.9995 - from
	var far := hip.distance_to(goal)
	if far > from and rest > 0.0:
		goal = hip + (goal - hip) / far * (from + rest * (1.0 - exp((from - far) / rest)))
	super(skeleton, leg, goal)


## Off the ground and down again without a jerk.
func _rise(progress: float) -> float:
	return pow(sin(progress * PI), 1.5) * STEP_RISE


## The floor under the foot: stairs and uneven ground, but no furniture the foot passes over.
func _feel_land(leg: Leg, at: Vector3, ground: Vector3, front: Vector3, delta: float) -> void:
	ground.y -= drop
	var top := Vector3(at.x, ground.y + HIGHEST_STEP, at.z)
	var query := PhysicsRayQueryParameters3D.create(
		top, top + Vector3.DOWN * (HIGHEST_STEP + leg.length * LAND_REACH), LAYER_WORLD
	)
	var hit := _body.get_world_3d().direct_space_state.intersect_ray(query)
	var wanted := 0.0 if hit.is_empty() else (hit["position"] as Vector3).y - ground.y
	leg.land = lerpf(leg.land, wanted, 1.0 - exp(-LAND_EASE * delta))
	_feel_relief(leg, at, hit, front, delta)
