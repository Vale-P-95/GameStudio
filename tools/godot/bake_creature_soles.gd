## Writes src/gameplay/creatures/creature_soles.tres: the points of the underside of every foot,
## read from the meshes. Run it when the model or the rig of a creature changes.
##
## godot --headless --path . -s res://tools/godot/bake_creature_soles.gd [-- hodag,humbaba]
## Without names it bakes every creature with a `_rigged.glb`; the others keep their points.
extends SceneTree

const MODELS := "res://assets/art/creatures/"
const FEET: Array[String] = ["hind_foot", "hind_toe", "front_foot", "front_toe", "foot", "toe"]
const SHINS: Array[String] = ["hind_lower", "front_lower", "shin"]
## Skin that follows other bones by more than the rest of this is no sole: an armpit, a belly.
const WHOLE := 0.9
## Nor is skin that follows the shin by more than this, or more than any bone of the foot.
const SHIN := 0.5
## Nor is skin farther from the ankle or the toes than this many heights of the ankle.
const NEAR := 1.8
## Views of the foot from below: straight, and leaning by these angles to six sides.
const LEANS: Array[float] = [0.6, 1.1]


func _initialize() -> void:
	var path := "res://src/gameplay/creatures/creature_soles.tres"
	var soles: Resource = load("res://src/gameplay/creatures/creature_soles.gd").new()
	if ResourceLoader.exists(path):
		soles = load(path)
	var args := OS.get_cmdline_user_args()
	var names := args[0].split(",") if not args.is_empty() else DirAccess.get_directories_at(MODELS)
	for id in names:
		var file := "%s%s/%s_rigged.glb" % [MODELS, id, id]
		if not ResourceLoader.exists(file):
			continue
		var model := (load(file) as PackedScene).instantiate()
		var found := _bake(model)
		if not found.is_empty():
			soles.models["%s_rigged" % id] = found
			print("%s: %s" % [id, found.keys()])
		model.free()
	ResourceSaver.save(soles, path)
	quit()


func _bake(model: Node) -> Dictionary:
	var skeletons := model.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return {}
	var skeleton := skeletons[0] as Skeleton3D
	var ways: Array[Vector3] = [Vector3.DOWN]
	for lean in LEANS:
		for side in 6:
			var flat := Vector2.from_angle(TAU * side / 6.0) * sin(lean)
			ways.append(Vector3(flat.x, -cos(lean), flat.y))
	var farthest := {}
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.skin != null and mesh.mesh != null:
			_read(mesh, skeleton, ways, farthest)
	var out := {}
	for bone: String in farthest:
		var sole := [
			PackedVector3Array(),
			PackedVector3Array(),
			PackedFloat32Array(),
			PackedVector3Array(),
			PackedFloat32Array(),
		]
		for best: Array in farthest[bone].values():
			if best[1] not in sole[0]:
				for i in 5:
					sole[i].append(best[i + 1])
		out[bone] = sole
	return out


## A vertex counts for the foot or toe that moves it most, if together they move it enough.
func _read(
	mesh: MeshInstance3D, skeleton: Skeleton3D, ways: Array[Vector3], farthest: Dictionary
) -> void:
	var names := PackedStringArray()
	var binds := {}
	var labels := PackedStringArray()
	for i in mesh.skin.get_bind_count():
		var bone := skeleton.find_bone(mesh.skin.get_bind_name(i))
		var bone_name := skeleton.get_bone_name(bone if bone >= 0 else mesh.skin.get_bind_bone(i))
		names.append(bone_name if bone_name.get_basename() in FEET else "")
		labels.append(bone_name)
		binds[bone_name] = mesh.skin.get_bind_pose(i)
	for surface in mesh.mesh.get_surface_count():
		var arrays := mesh.mesh.surface_get_arrays(surface)
		var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var owners: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		var each := owners.size() / maxi(places.size(), 1)
		for v in places.size():
			var bone := ""
			var most := 0.0
			var feet := 0.0
			for k in range(v * each, (v + 1) * each):
				if names[owners[k]] == "":
					continue
				feet += weights[k]
				if weights[k] > most:
					most = weights[k]
					bone = names[owners[k]]
			if feet < 0.4:
				continue
			var before := skeleton.get_bone_name(skeleton.get_bone_parent(skeleton.find_bone(bone)))
			var share := 1.0 - most if before in names else 1.0 - feet
			if (
				share > minf(SHIN, most)
				or _known(owners, weights, v * each, each, bone, before, labels) < WHOLE
			):
				continue
			if not _is_near(skeleton, bone, places[v]):
				continue
			var after := bone.replace("foot", "toe")
			var ahead := feet - most if after != bone and after in names else 0.0
			var best: Dictionary = farthest.get_or_add(bone, {})
			for w in ways.size():
				var far := ways[w].dot(places[v])
				if not best.has(w) or far > best[w][0]:
					best[w] = [
						far,
						binds[bone] * places[v],
						binds[before] * places[v],
						share,
						binds.get(after, binds[bone]) * places[v],
						ahead,
					]


## How much of a vertex follows `bone`, the one before it or a part of the same foot.
static func _known(
	owners: PackedInt32Array,
	weights: PackedFloat32Array,
	from: int,
	count: int,
	bone: String,
	before: String,
	labels: PackedStringArray
) -> float:
	var sum := 0.0
	for k in range(from, from + count):
		var label := labels[owners[k]]
		if label in [bone, before] or label.get_basename() in FEET + SHINS:
			sum += weights[k]
	return sum


static func _is_near(skeleton: Skeleton3D, bone: String, at: Vector3) -> bool:
	var side := "." + bone.get_extension()
	var foot := bone.get_basename().replace("toe", "foot")
	var ankle := skeleton.get_bone_global_rest(skeleton.find_bone(foot + side)).origin
	var toe := skeleton.find_bone(foot.replace("foot", "toe") + side)
	var far := Vector2(at.x - ankle.x, at.z - ankle.z).length()
	if toe >= 0:
		var tip := skeleton.get_bone_global_rest(toe).origin
		far = minf(far, Vector2(at.x - tip.x, at.z - tip.z).length())
	return far < ankle.y * NEAR
