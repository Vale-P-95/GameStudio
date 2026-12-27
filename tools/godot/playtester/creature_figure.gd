## Where the drawn body of a creature is, clip by clip: the box around its skin in the pose it has
## now. The engine only knows the box of the pose the model was made in, and without a graphics
## card it bends no skin at all: here the outermost points of each bone's skin follow the bone.
extends RefCounted

## Ways in which the outermost points of a bone are kept: faces, edges and corners of a cube.
const SPREAD := 1
## Most frames to wait for the bones to be posed.
const PATIENCE := 6

var _skeleton: Skeleton3D
## Bone -> points of the skin it carries, in the frame of the bone.
var _skin: Dictionary[int, PackedVector3Array] = {}
var _loose: Array[MeshInstance3D] = []
var _posed := false


## `model` holds the skeleton and every mesh of the body.
func _init(model: Node3D) -> void:
	var found := model.find_children("*", "Skeleton3D", true, false)
	_skeleton = found[0] as Skeleton3D if not found.is_empty() else null
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null or not mesh.is_visible_in_tree():
			continue
		if mesh.skin != null and _skeleton != null and mesh.mesh is ArrayMesh:
			_take_skin(mesh)
		else:
			_loose.append(mesh)


## The box around the body, seen from `frame`, after every correction of the pose (feet).
func box(tree: SceneTree, frame: Transform3D) -> AABB:
	var out := [AABB(), false]
	var back := frame.affine_inverse()
	if _skeleton != null:
		var take := func() -> void:
			out[0] = _measure(back)
			out[1] = true
		_skeleton.skeleton_updated.connect(take, CONNECT_ONE_SHOT)
		for i in PATIENCE:
			await tree.process_frame
			if out[1]:
				return out[0]
		_skeleton.skeleton_updated.disconnect(take)
	return _measure(back)


## How many points stand for the skin: none means that the model could not be read.
func points() -> int:
	var count := 0
	for bone in _skin:
		count += _skin[bone].size()
	return count


static func joined(box: AABB, holder: CollisionShape3D, frame: Transform3D) -> AABB:
	if holder == null or holder.shape == null:
		return box
	var part := frame * holder.global_transform * holder.shape.get_debug_mesh().get_aabb()
	return part if box.size == Vector3.ZERO else box.merge(part)


## Metres from its middle to the end of what is solid in front.
static func front(creature: Creature) -> float:
	var frame := Transform3D(creature.visual.global_basis, creature.global_position)
	frame = frame.orthonormalized().affine_inverse()
	var solid := AABB()
	for node in creature.find_children("*", "CollisionShape3D", false, false):
		solid = joined(solid, node as CollisionShape3D, frame)
	return maxf(-solid.position.z, 0.3)


func _measure(back: Transform3D) -> AABB:
	var low := Vector3.INF
	var high := -Vector3.INF
	for bone in _skin:
		var frame := back * _skeleton.global_transform * _skeleton.get_bone_global_pose(bone)
		for point in _skin[bone]:
			var at := frame * point
			low = low.min(at)
			high = high.max(at)
	for mesh in _loose:
		if is_instance_valid(mesh) and mesh.is_visible_in_tree():
			var part := back * mesh.global_transform * mesh.get_aabb()
			low = low.min(part.position)
			high = high.max(part.end)
	return AABB(low, high - low) if low.is_finite() else AABB()


## Gives every vertex to the bone that pulls it most, and keeps the outermost ones.
func _take_skin(mesh: MeshInstance3D) -> void:
	var piles: Dictionary[int, PackedVector3Array] = {}
	for surface in mesh.mesh.get_surface_count():
		var arrays := mesh.mesh.surface_get_arrays(surface)
		var spots: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_BONES] == null or spots.is_empty():
			continue
		var bones := PackedInt32Array(arrays[Mesh.ARRAY_BONES])
		var weights := PackedFloat32Array(arrays[Mesh.ARRAY_WEIGHTS])
		var each := bones.size() / spots.size()
		for i in spots.size():
			var best := i * each
			for k in range(best + 1, (i + 1) * each):
				if weights[k] > weights[best]:
					best = k
			if not piles.has(bones[best]):
				piles[bones[best]] = PackedVector3Array()
			piles[bones[best]].append(spots[i])
	for bind in piles:
		var bone := mesh.skin.get_bind_bone(bind)
		if bone < 0:
			bone = _skeleton.find_bone(mesh.skin.get_bind_name(bind))
		if bone < 0:
			continue
		var kept := _outermost(piles[bind])
		var pose := mesh.skin.get_bind_pose(bind)
		for i in kept.size():
			kept[i] = pose * kept[i]
		var all := _skin.get_or_add(bone, PackedVector3Array()) as PackedVector3Array
		all.append_array(kept)
		_skin[bone] = all


static func _outermost(spots: PackedVector3Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	for x in range(-SPREAD, SPREAD + 1):
		for y in range(-SPREAD, SPREAD + 1):
			for z in range(-SPREAD, SPREAD + 1):
				var way := Vector3(x, y, z)
				if way == Vector3.ZERO:
					continue
				var best := spots[0]
				var far := best.dot(way)
				for spot in spots:
					var reach := spot.dot(way)
					if reach > far:
						far = reach
						best = spot
				if not out.has(best):
					out.append(best)
	return out
