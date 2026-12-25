@tool
## Works out, with no painting by hand, what each vertex of a skinned mesh is: how
## soft (far from its bone and hanging under it, or part of a tail, mane, beard) and
## whether it wraps a muscle that swells when the next joint bends. The answer is
## written in CUSTOM0 of a copy of the mesh, which keeps the levels of detail:
## r softness, g muscle weight, b bind of the driving joint, a distance from the bone.
class_name LivingMesh

## Bones that hang or swing, and those that never give way: how a part of the name
## starts ("hair_02", "beard_01"; the "ear" inside "forearm" does not count).
const HANGING: Array[String] = [
	"tail", "mane", "beard", "hair", "skirt", "tassel", "fern", "herb", "wattle", "ear", "tongue"
]
const STIFF: Array[String] = [
	"root",
	"tongue",
	"head",
	"eye",
	"jaw",
	"brow",
	"lid",
	"foot",
	"toe",
	"hand",
	"finger",
	"thumb",
	"horn",
	"hook",
	"shell",
	"ring",
	"club",
	"prop",
	"perch"
]
## Skin over which softness may go from none to full, as a share of the body's size.
const EASE := 0.05
const EASE_SWEEPS := 60
## Meshes that stay rigid whole.
const RIGID_MESHES: Array[String] = ["occhio", "eye", "horn", "corn"]


## Skeleton bone behind every bind of the skin (BONE_INDICES count binds).
static func bind_bones(mesh: MeshInstance3D, skeleton: Skeleton3D) -> PackedInt32Array:
	var out := PackedInt32Array()
	for i in mesh.skin.get_bind_count():
		var bone := mesh.skin.get_bind_bone(i)
		if bone < 0:
			bone = skeleton.find_bone(mesh.skin.get_bind_name(i))
		out.append(maxi(bone, 0))
	return out


static func hangs_loose(bone_name: String) -> bool:
	# A tongue of a single bone lies in the mouth; one made of a chain lolls out of it.
	if bone_name.to_lower() == "tongue":
		return false
	return _named(bone_name, HANGING)


static func _named(bone_name: String, words: Array[String]) -> bool:
	for part in bone_name.to_lower().replace(".", "_").split("_"):
		if words.any(func(word: String) -> bool: return part.begins_with(word)):
			return true
	return false


## Surfaces that keep a material of their own (wings, lights) do not swing: their
## shader does not know the pose memory, and the skin must not leave them behind.
static func _swings(material: Material) -> bool:
	var plain := material as BaseMaterial3D
	return (
		plain != null
		and not plain.emission_enabled
		and plain.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
		and plain.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED
	)


## [param reach] is the radius of the flesh around this bone, [param below] how much
## the vertex looks down from it (-1 above, 1 under): bellies and jowls give way,
## backs and the spikes on them are held.
static func softness_of(bone_name: String, distance: float, reach: float, below := 1.0) -> float:
	var lower := bone_name.to_lower()
	var far := smoothstep(0.35, 1.0, distance / reach)
	# Whole: a chain follows its swinging bones as it is, so it never thins out.
	if hangs_loose(bone_name):
		return 1.0
	if _named(bone_name, STIFF):
		return 0.0
	var limb := lower.contains("lower") or lower.contains("shin") or lower.contains("forearm")
	var hangs := 0.12 + 0.88 * smoothstep(-0.3, 0.8, below)
	return far * hangs * (0.25 if limb else 0.8)


## Rest segment of every bone, as [starts, ends].
static func segments(skeleton: Skeleton3D) -> Array:
	var from: Array[Vector3] = []
	var to: Array[Vector3] = []
	for b in skeleton.get_bone_count():
		var origin := skeleton.get_bone_global_rest(b).origin
		var kids := skeleton.get_bone_children(b)
		var end := origin
		if not kids.is_empty():
			end = skeleton.get_bone_global_rest(kids[0]).origin
		elif skeleton.get_bone_parent(b) >= 0:
			var parent := skeleton.get_bone_global_rest(skeleton.get_bone_parent(b)).origin
			end = origin + (origin - parent) * 0.6
		from.append(origin)
		to.append(end)
	return [from, to]


## Radius of the flesh around every bone: the distance that 9 vertices in 10 of its
## own stay within, over all the meshes (a tail tip modelled apart must swing
## exactly like the tail it sits on).
static func radii(meshes: Array[MeshInstance3D], skeleton: Skeleton3D) -> PackedFloat32Array:
	var ends := segments(skeleton)
	var found: Array = []
	for b in skeleton.get_bone_count():
		found.append(PackedFloat32Array())
	for mesh in meshes:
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
				var near := Geometry3D.get_closest_point_to_segment(
					vertices[v], ends[0][b], ends[1][b]
				)
				found[b].append(vertices[v].distance_to(near))
	var out := PackedFloat32Array()
	for b in found.size():
		var list: PackedFloat32Array = found[b]
		list.sort()
		out.append(maxf(list[int(list.size() * 0.9)], 0.01) if not list.is_empty() else 0.1)
	return out


## Whether [param mesh] already carries the map, worked out when it was imported.
static func is_mapped(mesh: Mesh) -> bool:
	if mesh.get_surface_count() == 0 or not mesh is ArrayMesh:
		return false
	var custom: int = mesh.surface_get_format(0) >> Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	return (
		mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_CUSTOM0 != 0
		and custom & Mesh.ARRAY_FORMAT_CUSTOM_MASK == Mesh.ARRAY_CUSTOM_RGBA_HALF
	)


## Skinned meshes of [param model] that can swing.
static func skinned(model: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh is ArrayMesh and mesh.skin != null and mesh.mesh.get_blend_shape_count() == 0:
			out.append(mesh)
	return out


## A copy of the mesh of [param mesh] with the map in CUSTOM0.
static func build(
	mesh: MeshInstance3D, skeleton: Skeleton3D, reach: PackedFloat32Array
) -> ArrayMesh:
	var source := mesh.mesh as ArrayMesh
	var out := ArrayMesh.new()
	var binds := bind_bones(mesh, skeleton)
	var rigid := false
	for word in RIGID_MESHES:
		rigid = rigid or String(mesh.name).to_lower().contains(word)
	var maps: Array[PackedFloat32Array] = []
	for surface in source.get_surface_count():
		var skin := source.surface_get_material(surface)
		var still := rigid or not _swings(skin)
		maps.append(_map(source.surface_get_arrays(surface), binds, skeleton, reach, still))
	_ease_edges(source, maps, EASE * source.get_aabb().size.length())
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		arrays[Mesh.ARRAY_CUSTOM0] = _halved(maps[surface])
		var flags := Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		flags |= source.surface_get_format(surface) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		out.add_surface_from_arrays(
			source.surface_get_primitive_type(surface), arrays, [], _lods(source, surface), flags
		)
		out.surface_set_material(surface, source.surface_get_material(surface))
		out.surface_set_name(surface, source.surface_get_name(surface))
	out.custom_aabb = source.custom_aabb
	return out


## The levels of detail made at import, read back so the copy does not lose them.
static func _lods(source: ArrayMesh, surface: int) -> Dictionary:
	var data := RenderingServer.mesh_get_surface(source.get_rid(), surface)
	var short: bool = int(data.get("vertex_count", 0)) <= 65536
	var out := {}
	for lod: Dictionary in data.get("lods", []):
		var bytes: PackedByteArray = lod["index_data"]
		var indices := PackedInt32Array()
		indices.resize(bytes.size() / (2 if short else 4))
		for i in indices.size():
			indices[i] = bytes.decode_u16(i * 2) if short else bytes.decode_u32(i * 4)
		out[lod["edge_length"]] = indices
	return out


## Softness never grows faster than from 0 to 1 in [param over] metres of skin: where
## a rigid part (a shell, a foot) meets a loose one, the skin bends instead of tearing.
static func _ease_edges(source: ArrayMesh, maps: Array[PackedFloat32Array], over: float) -> void:
	# The same point, split by a seam or by a change of material, is one point here.
	var id_of := {}
	var points := PackedVector3Array()
	var soft := PackedFloat32Array()
	var welded: Array[PackedInt32Array] = []
	var seen := {}
	var ends := PackedInt32Array()
	var rise := PackedFloat32Array()
	for surface in maps.size():
		var arrays := source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var ids := PackedInt32Array()
		ids.resize(vertices.size())
		for v in vertices.size():
			var key := vertices[v].snapped(Vector3.ONE * 0.0005)
			var id: int = id_of.get(key, -1)
			if id < 0:
				id = points.size()
				id_of[key] = id
				points.append(vertices[v])
				soft.append(maps[surface][v * 4])
			soft[id] = minf(soft[id], maps[surface][v * 4])
			ids[v] = id
		welded.append(ids)
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for i in indices.size():
			var a := ids[indices[i]]
			var b := ids[indices[i + 1 if i % 3 < 2 else i - 2]]
			var edge := mini(a, b) * 4294967296 + maxi(a, b)
			if a == b or seen.has(edge):
				continue
			seen[edge] = true
			ends.append(a)
			ends.append(b)
			rise.append(points[a].distance_to(points[b]) / over)
	for sweep in EASE_SWEEPS:
		var changed := false
		for k in rise.size():
			var e := k if sweep % 2 == 0 else rise.size() - 1 - k
			var a := ends[e * 2]
			var b := ends[e * 2 + 1]
			if soft[a] > soft[b] + rise[e] + 0.001:
				soft[a] = soft[b] + rise[e]
				changed = true
			elif soft[b] > soft[a] + rise[e] + 0.001:
				soft[b] = soft[a] + rise[e]
				changed = true
		if not changed:
			break
	for surface in maps.size():
		var map := maps[surface]
		for v in welded[surface].size():
			map[v * 4] = soft[welded[surface][v]]
		maps[surface] = map


## Half floats: enough for the map, and half the video memory.
static func _halved(map: PackedFloat32Array) -> PackedByteArray:
	const WIDTH := 1024
	var bytes := map.size() * 2
	var rows := ceili(map.size() / 4.0 / WIDTH)
	map.resize(WIDTH * rows * 4)
	var image := Image.create_from_data(WIDTH, rows, false, Image.FORMAT_RGBAF, map.to_byte_array())
	image.convert(Image.FORMAT_RGBAH)
	return image.get_data().slice(0, bytes)


static func _map(
	arrays: Array,
	binds: PackedInt32Array,
	skeleton: Skeleton3D,
	reach: PackedFloat32Array,
	rigid: bool
) -> PackedFloat32Array:
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var per := bones.size() / vertices.size()
	var bind_of := {}
	for i in binds.size():
		bind_of[binds[i]] = i
	var ends := segments(skeleton)
	var from: Array[Vector3] = ends[0]
	var to: Array[Vector3] = ends[1]
	var child := PackedInt32Array()
	var names: Array[String] = []
	var stiff: Array[bool] = []
	# Whether the joint after a bone is a knee or an elbow: the bone wraps a muscle.
	var muscled: Array[bool] = []
	for b in skeleton.get_bone_count():
		var kids := skeleton.get_bone_children(b)
		child.append(kids[0] if not kids.is_empty() else -1)
		names.append(skeleton.get_bone_name(b))
		stiff.append(not hangs_loose(names[b]) and _named(names[b], STIFF))
		var next := skeleton.get_bone_name(kids[0]).to_lower() if not kids.is_empty() else ""
		muscled.append(
			["lower", "forearm", "shin", "foot"].any(
				func(w: String) -> bool: return next.contains(w)
			)
		)
	var out := PackedFloat32Array()
	out.resize(vertices.size() * 4)
	for v in vertices.size():
		var p := vertices[v]
		var total := 0.0
		var soft := 0.0
		var held := 0.0
		var top := -1
		var top_weight := 0.0
		for k in per:
			var w := weights[v * per + k]
			if w <= 0.0:
				continue
			var b := binds[bones[v * per + k]]
			var away := p - Geometry3D.get_closest_point_to_segment(p, from[b], to[b])
			var far := away.length()
			soft += w * softness_of(names[b], far, reach[b], -away.y / maxf(far, 0.0001))
			if stiff[b]:
				held += w
			total += w
			if w > top_weight:
				top_weight = w
				top = b
		if total > 0.0 and not rigid:
			# What is partly foot or hand stays with it: a planted heel does not slide.
			out[v * 4] = soft / total * (1.0 - held / total)
		if top < 0 or rigid or child[top] < 0 or not muscled[top] or not bind_of.has(child[top]):
			continue
		var axis := to[top] - from[top]
		if axis.length_squared() < 1e-8:
			continue
		var t := clampf((p - from[top]).dot(axis) / axis.length_squared(), 0.0, 1.0)
		out[v * 4 + 1] = pow(sin(PI * t), 2.0) * smoothstep(0.35, 0.9, top_weight)
		out[v * 4 + 2] = bind_of[child[top]]
		out[v * 4 + 3] = p.distance_to(
			Geometry3D.get_closest_point_to_segment(p, from[top], to[top])
		)
	return out
