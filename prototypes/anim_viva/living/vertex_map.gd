## Reads a skinned mesh and works out, with no painting by hand, what each vertex
## is: how soft (far from its bone, or part of a tail, mane, beard...), and whether
## it sits on the belly of a muscle that should swell when the next joint bends.
## One RGBA float texture per surface, addressed by VERTEX_ID:
##   r softness 0..1, g muscle weight 0..1,
##   b bind index of the driving joint,
##   a distance from the bone axis (metres).
class_name VertexMap
extends RefCounted

const WIDTH := 1024
## Bone names that hang or swing, and those that never give way.
const HANGING: Array[String] = ["tail", "mane", "beard", "skirt", "tassel", "fern", "wattle", "ear"]
const STIFF: Array[String] = ["root", "head", "eye", "foot", "toe", "hand", "finger", "horn", "hook"]
## Meshes that stay rigid whole.
const RIGID_MESHES: Array[String] = ["occhio", "eye", "horn", "corn"]


## Skeleton bone behind every bind of the skin (BONE_INDICES count binds).
static func bind_bones(mesh: MeshInstance3D, skeleton: Skeleton3D) -> PackedInt32Array:
	var out := PackedInt32Array()
	var skin := mesh.skin
	if skin == null:
		for i in skeleton.get_bone_count():
			out.append(i)
		return out
	for i in skin.get_bind_count():
		var bone := skin.get_bind_bone(i)
		if bone < 0:
			bone = skeleton.find_bone(skin.get_bind_name(i))
		out.append(maxi(bone, 0))
	return out


## [param reach] is the radius of the flesh around this bone, [param below] how much
## the vertex looks down from the bone (-1 above, 1 under it): bellies and jowls
## give way, backs and the spikes on them are held.
static func softness_of(bone_name: String, depth: int, distance: float, reach: float, below := 1.0) -> float:
	var lower := bone_name.to_lower()
	var far := smoothstep(0.35, 1.0, distance / reach)
	for word in HANGING:
		if lower.contains(word):
			return clampf(0.45 + 0.14 * depth + 0.3 * far, 0.0, 1.0)
	for word in STIFF:
		if lower.contains(word):
			return 0.0
	# Trunk and limbs: only the flesh that stands out from the bone, mostly the trunk.
	var limb := lower.contains("lower") or lower.contains("shin") or lower.contains("forearm")
	var hangs := 0.12 + 0.88 * smoothstep(-0.3, 0.8, below)
	return far * hangs * (0.25 if limb else 0.8)


## How many bones of the same hanging chain come before this one.
static func chain_depth(skeleton: Skeleton3D, bone: int) -> int:
	var stem := skeleton.get_bone_name(bone).rstrip("0123456789.LR_")
	var depth := 0
	var parent := skeleton.get_bone_parent(bone)
	while parent >= 0 and skeleton.get_bone_name(parent).begins_with(stem):
		depth += 1
		parent = skeleton.get_bone_parent(parent)
	return depth


## Returns { "texture": ImageTexture, "soft": PackedFloat32Array, "muscle": PackedFloat32Array }.
static func build(mesh: MeshInstance3D, surface: int, skeleton: Skeleton3D,
		reach: PackedFloat32Array, within := Transform3D.IDENTITY) -> Dictionary:
	var arrays := mesh.mesh.surface_get_arrays(surface)
	var vertices: PackedVector3Array = within * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var count := vertices.size()
	var per := bones.size() / count
	var binds := bind_bones(mesh, skeleton)
	var bind_of := {}
	for i in binds.size():
		bind_of[binds[i]] = i
	var segments := _segments(skeleton)
	var from: Array[Vector3] = segments[0]
	var to: Array[Vector3] = segments[1]
	var child_of := PackedInt32Array()
	var depth := PackedInt32Array()
	var names: Array[String] = []
	for b in skeleton.get_bone_count():
		var kids := skeleton.get_bone_children(b)
		child_of.append(kids[0] if not kids.is_empty() else -1)
		depth.append(chain_depth(skeleton, b))
		names.append(skeleton.get_bone_name(b))
	var rigid := false
	for word in RIGID_MESHES:
		rigid = rigid or String(mesh.name).to_lower().contains(word)

	var data := PackedFloat32Array()
	var height_rows := ceili(count / float(WIDTH))
	data.resize(WIDTH * height_rows * 4)
	var soft := PackedFloat32Array()
	soft.resize(count)
	var muscle := PackedFloat32Array()
	muscle.resize(count)
	for v in count:
		var p := vertices[v]
		var total := 0.0
		var s := 0.0
		var top := -1
		var top_weight := 0.0
		for k in per:
			var w := weights[v * per + k]
			if w <= 0.0:
				continue
			var b := binds[bones[v * per + k]]
			var near := Geometry3D.get_closest_point_to_segment(p, from[b], to[b])
			var out := p - near
			var below := -out.y / maxf(out.length(), 0.0001)
			s += w * softness_of(names[b], depth[b], out.length(), reach[b], below)
			total += w
			if w > top_weight:
				top_weight = w
				top = b
		if total > 0.0:
			s /= total
		if rigid:
			s = 0.0
		var swell := 0.0
		var joint := 0
		var radius := 0.0
		if top >= 0:
			var axis := to[top] - from[top]
			radius = p.distance_to(Geometry3D.get_closest_point_to_segment(p, from[top], to[top]))
			var child := child_of[top]
			if not rigid and child >= 0 and bind_of.has(child) and axis.length_squared() > 1e-8:
				var t := clampf((p - from[top]).dot(axis) / axis.length_squared(), 0.0, 1.0)
				# A hump in the second half of the bone, fading with the weight: no seams.
				swell = pow(sin(PI * t), 2.0) * smoothstep(0.35, 0.9, top_weight)
				joint = bind_of[child]
				var lower := names[child].to_lower()
				if not (lower.contains("lower") or lower.contains("forearm") or lower.contains("shin") or lower.contains("foot")):
					swell = 0.0
		soft[v] = s
		muscle[v] = swell
		data[v * 4] = s
		data[v * 4 + 1] = swell
		data[v * 4 + 2] = joint
		data[v * 4 + 3] = radius
	var image := Image.create_from_data(WIDTH, height_rows, false, Image.FORMAT_RGBAF, data.to_byte_array())
	return {"texture": ImageTexture.create_from_image(image), "soft": soft, "muscle": muscle}


## Radius of the flesh around every bone: the distance that 9 vertices in 10 of
## its own, over all the meshes, stay within.
static func radii(meshes: Array, skeleton: Skeleton3D) -> PackedFloat32Array:
	var segments := _segments(skeleton)
	var found: Array = []
	for b in skeleton.get_bone_count():
		found.append(PackedFloat32Array())
	for node in meshes:
		var mesh := node as MeshInstance3D
		if mesh.mesh == null or mesh.skin == null:
			continue
		var binds := bind_bones(mesh, skeleton)
		for surface in mesh.mesh.get_surface_count():
			var arrays := mesh.mesh.surface_get_arrays(surface)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
			var per := bones.size() / vertices.size()
			for v in vertices.size():
				var best := 0
				for k in range(1, per):
					if weights[v * per + k] > weights[v * per + best]:
						best = k
				var b := binds[bones[v * per + best]]
				var near := Geometry3D.get_closest_point_to_segment(vertices[v], segments[0][b], segments[1][b])
				found[b].append(vertices[v].distance_to(near))
	var out := PackedFloat32Array()
	for b in found.size():
		var list: PackedFloat32Array = found[b]
		list.sort()
		out.append(maxf(list[int(list.size() * 0.9)], 0.01) if not list.is_empty() else 0.1)
	return out


## Rest segment of every bone, as [starts, ends].
static func _segments(skeleton: Skeleton3D) -> Array:
	var from: Array[Vector3] = []
	var to: Array[Vector3] = []
	for b in skeleton.get_bone_count():
		var origin := skeleton.get_bone_global_rest(b).origin
		var kids := skeleton.get_bone_children(b)
		var end := origin
		if not kids.is_empty():
			end = skeleton.get_bone_global_rest(kids[0]).origin
		elif skeleton.get_bone_parent(b) >= 0:
			end = origin + (origin - skeleton.get_bone_global_rest(skeleton.get_bone_parent(b)).origin) * 0.6
		from.append(origin)
		to.append(end)
	return [from, to]
