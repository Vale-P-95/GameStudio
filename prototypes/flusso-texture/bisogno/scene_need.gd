# PROTOTYPE - NOT FOR PRODUCTION
class_name SceneNeed
extends RefCounted
## Which level every texture of a scene needs from a camera: {texture path: level}.
## Call it from the main thread only. It reads the scene and never changes it. The sums run on a
## thread of the engine, over a copy of the places taken before: that thread never touches a node.
##
## All at once, on the main thread:
##   var need := SceneNeed.new()
##   var levels := need.needs(camera, world)
## A little per frame, looking 0.5 s ahead (what a streamer wants):
##   tree.node_added.connect(need.add)            # both only take note: about a microsecond a node
##   tree.node_removed.connect(need.remove)
##   need.refresh(world)                          # once, while loading
##   need.begin(need.poses(camera, velocity, spin, 0.5))
##   if need.step(500):                           # each frame, about 500 microseconds
##       use(need.levels)
##       need.begin(...)                          # the next round
##
## A path that is not in the answer belongs to nothing in the picture. A path that is not in
## paths() is unknown here: decals, projectors, skies, GridMap, Terrain3D.
## `levels` is safe by itself: what cannot be worked out stays in it at level 0.

## Instances of a MultiMesh that share one box.
const CHUNK := 48
## Slots of BaseMaterial3D that read the second UVs only when asked to.
const DETAIL: Array[int] = [
	BaseMaterial3D.TEXTURE_DETAIL_ALBEDO, BaseMaterial3D.TEXTURE_DETAIL_NORMAL
]
## Shares of the scale of a triplanar projection on the axis that faces the surface most.
const TRIPLANAR_SLANT := 0.577


## The textures that a surface shows with the same UVs. Never changed after it is made.
class Item:
	extends RefCounted
	var clusters: MeshClusters
	var both_sides := false
	var whole_only := false
	var grow := 0.0
	## Triplanar surfaces: metres of texture per metre are fixed by the material.
	var stretch_free := false
	## Slot of each texture, texels per UV unit (shorter side) and whether it is anisotropic.
	var textures := PackedInt32Array()
	var texels := PackedFloat32Array()
	var sharp := PackedByteArray()
	## MultiMesh only: places in the space of the node, grouped in boxes.
	var many := false
	var places: Array[Transform3D] = []
	var chunks: Array[MeshClusters] = []
	var members: Array[PackedInt32Array] = []


## A node: its items, and the copy of where it is. The copy is written only while no task runs.
class Record:
	extends RefCounted
	var id := 0
	var node: GeometryInstance3D
	var items: Array[Item] = []
	var range_end := 0.0
	var middle := Vector3.ZERO
	var place := Transform3D()
	var shown := false


## One look at the whole scene. The task works on this alone.
class Round:
	extends RefCounted
	var records: Array[Record] = []
	var poses: Array[ViewPose] = []
	var paths: Array[String] = []
	var sizes := PackedFloat32Array()
	var fewest := PackedFloat32Array()
	var bias := 0.0
	var levels: Dictionary[String, float] = {}
	## Records already copied, and pairs of record and pose already looked at.
	var copied := 0
	var next := 0
	var cancelled := false

	func run() -> void:
		if look(0):
			finish()

	## Goes on until the clock shows `end` (0 = to the end). True when nothing is left.
	func look(end: int) -> bool:
		var total := records.size() * poses.size()
		while next < total and not cancelled:
			@warning_ignore("integer_division")
			var record := records[next / poses.size()]
			var pose := poses[next % poses.size()]
			next += 1
			if record.shown:
				_look(record, pose)
			if end > 0 and Time.get_ticks_usec() >= end:
				break
		return next >= total

	func finish() -> void:
		for i in paths.size():
			if fewest[i] < INF:
				var level := NeededLevel.raw_level(fewest[i]) + bias
				levels[paths[i]] = NeededLevel.clamp_level(level, sizes[i])

	func _look(record: Record, pose: ViewPose) -> void:
		for item in record.items:
			if item.clusters == null:
				_take(item, 0.0, 0.0)
			elif record.range_end > 0.0 and (
				pose.position().distance_to(record.place * record.middle)
				> record.range_end + pose.reach()
			):
				continue
			elif item.many:
				_look_at_many(item, pose, record.place)
			elif pose.measure(
				item.clusters, record.place, item.both_sides, item.whole_only, item.grow, item.stretch_free
			):
				_take(item, pose.plain, pose.sharp)

	func _take(item: Item, plain: float, sharp: float) -> void:
		for i in item.textures.size():
			var texture := item.textures[i]
			var texels := item.texels[i] * (sharp if item.sharp[i] else plain)
			if texels < fewest[texture]:
				fewest[texture] = texels

	## Best first: the box that could ask for the finest level is opened first, and the search
	## ends when no other box can ask for a finer one than the instances already seen.
	func _look_at_many(item: Item, pose: ViewPose, place: Transform3D) -> void:
		var ranks := PackedVector3Array()
		for i in item.chunks.size():
			if pose.measure(
				item.chunks[i], place, true, true, item.grow, item.stretch_free
			):
				ranks.append(Vector3(pose.plain, pose.sharp, i))
		ranks.sort()
		var plain := INF
		var sharp := INF
		for rank in ranks:
			if rank.x >= plain and rank.y >= sharp:
				continue
			for member in item.members[int(rank.z)]:
				var spot := place * item.places[member]
				if not pose.measure(
					item.clusters, spot, item.both_sides, true, item.grow, item.stretch_free
				):
					continue
				if pose.plain >= plain and pose.sharp >= sharp:
					continue
				if pose.measure(
					item.clusters, spot, item.both_sides, item.whole_only, item.grow, item.stretch_free
				):
					plain = minf(plain, pose.plain)
					sharp = minf(sharp, pose.sharp)
		if plain < INF:
			_take(item, plain, sharp)


## The last complete answer.
var levels: Dictionary[String, float] = {}
## Paths read by a triplanar projection: their level is worked out from the scale alone.
var triplanar: Dictionary[String, bool] = {}
## Paths kept at level 0 because the shader does something unknown, with the reason.
var unresolved: Dictionary[String, String] = {}
## Share of the area of each mesh, the sparsest in UVs, that may be ignored. 0 = strict.
var trim := 0.0
## Pixels of the height of the 3D picture. 0 = ask the viewport.
var height := 0.0
## False = step() does the sums itself, a slice per frame: much slower to complete.
var threaded := true

var _records: Dictionary[int, Record] = {}  # by id of the node
var _waiting: Dictionary[int, bool] = {}  # ids of the nodes to read
var _order: Array[int] = []  # the same ids, some no longer waiting
# One slot per texture. A slot whose texture nobody shows any more is used again.
var _paths: Array[String] = []
var _sizes := PackedFloat32Array()
var _uses := PackedInt32Array()
var _free := PackedInt32Array()
var _index: Dictionary[String, int] = {}
var _poses: Array[ViewPose] = []
var _bias := 0.0
var _mask := 0xFFFFF
var _busy := false
var _round: Round
var _last: Round
var _task := -1
var _dropped := false
var _codes: Dictionary[int, Dictionary] = {}


func _notification(what: int) -> void:
	# No calls here: an object without references left cannot call its own functions.
	if what == NOTIFICATION_PREDELETE and _task >= 0:
		_round.cancelled = true
		WorkerThreadPool.wait_for_task_completion(_task)


## Looks at the whole scene from the camera, now or `lead` seconds ahead. All on this thread.
func needs(
	camera: Camera3D, root: Node, velocity := Vector3.ZERO, spin := Vector3.ZERO, lead := 0.0
) -> Dictionary[String, float]:
	refresh(root)
	begin(poses(camera, velocity, spin, lead))
	step(0)
	return levels


## The places to look from: now and, with a `lead` in seconds, half way and at its end.
## `velocity` in m/s and `spin` in rad/s, both in the world. `turn` (radians) and `reach` (metres)
## add one more place that covers any turn and any move up to that much.
func poses(
	camera: Camera3D,
	velocity := Vector3.ZERO,
	spin := Vector3.ZERO,
	lead := 0.0,
	turn := 0.0,
	reach := 0.0
) -> Array[ViewPose]:
	var viewport := camera.get_viewport()
	var tall := height
	if tall <= 0.0:
		tall = viewport.get_visible_rect().size.y
		if viewport is Window:
			tall = (viewport as Window).size.y
		tall *= viewport.scaling_3d_scale
	_bias = NeededLevel.viewport_bias(viewport)
	_mask = camera.cull_mask
	var anisotropy := float(1 << int(viewport.anisotropic_filtering_level))
	var here := ViewPose.of_camera(camera, tall, anisotropy)
	var list: Array[ViewPose] = [here]
	if lead > 0.0 and (velocity != Vector3.ZERO or spin != Vector3.ZERO):
		# The eye is not where the node is when the camera has an offset: it turns with it.
		var body := camera.global_transform.orthonormalized()
		var eye := body.affine_inverse() * camera.get_camera_transform()
		for share: float in [0.5, 1.0]:
			var place := body
			place.origin += velocity * lead * share
			if spin != Vector3.ZERO:
				var angle := spin.length() * lead * share
				place.basis = Basis(spin.normalized(), angle) * place.basis
			list.append(ViewPose.of_camera(camera, tall, anisotropy, place * eye))
	if turn > 0.0 or reach > 0.0:
		list.append(here.guard(turn, reach))
	return list


## Starts a new look from these places, which must not be used elsewhere until it ends. A look not
## finished yet is thrown away. The old answer stays until the new one is complete.
func begin(from: Array[ViewPose]) -> void:
	_stop()
	_poses = from
	_busy = true


## Goes on for about this many microseconds; the sums do not count, they are on another thread.
## 0 = here and now, to the end. True when `levels` is new.
func step(budget_usec: int) -> bool:
	var end := Time.get_ticks_usec() + budget_usec if budget_usec > 0 else 0
	if _task >= 0:
		if end > 0 and not WorkerThreadPool.is_task_completed(_task):
			_read_waiting(end)
			return false
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_publish()
		return true
	if not _busy:
		_read_waiting(end)
		return false
	if _round == null:
		# Half of the time for new nodes, so that neither they nor the look wait for ever.
		@warning_ignore("integer_division")
		_read_waiting(end - budget_usec / 2 if end > 0 else 0)
		_start()
	if not _copy_places(end):
		return false
	if threaded and end > 0:
		_task = WorkerThreadPool.add_task(_round.run, false, "SceneNeed")
		return false
	if not _round.look(end):
		return false
	_round.finish()
	_publish()
	return true


## Surfaces and textures known now.
func size() -> Vector2i:
	var surfaces := 0
	for record: Record in _records.values():
		surfaces += record.items.size()
	return Vector2i(surfaces, _index.size())


## Every path in the scene, seen or not. Nodes just added are not in it until step() has read them.
func paths() -> Array[String]:
	return _index.keys()


## Reads all the nodes under `root` again, now, and forgets the others.
func refresh(root: Node) -> void:
	_stop()
	_records.clear()
	_waiting.clear()
	_order.clear()
	_paths.clear()
	_sizes.clear()
	_uses.clear()
	_free.clear()
	_index.clear()
	_codes.clear()
	triplanar.clear()
	unresolved.clear()
	_dropped = true
	for node: GeometryInstance3D in _under(root):
		_read(node)


## Takes note of a node: the next step() calls read it. Also for one that is known already and has
## changed mesh, material, UV scale or visibility range. Anything that is not a GeometryInstance3D is
## ignored, so it can be connected to SceneTree.node_added. `deep`: all that is under it too.
func add(node: Node, deep := false) -> void:
	if deep:
		for child in _under(node):
			add(child)
	elif node is GeometryInstance3D:
		var id := node.get_instance_id()
		if not _waiting.has(id):
			_waiting[id] = true
			_order.append(id)


## Forgets a node; for SceneTree.node_removed. A node that is freed without telling is found out by
## the next look.
func remove(node: Node, deep := false) -> void:
	if deep:
		for child in _under(node):
			remove(child)
	elif node is GeometryInstance3D:
		_waiting.erase(node.get_instance_id())
		_drop(node.get_instance_id())


## Lets go of a land about to be unloaded, or of everything. Nothing here keeps a mesh, a material or
## a texture alive; the groups of the meshes that are gone go away after the next look.
func forget(root: Node = null) -> void:
	if root != null:
		remove(root, true)
		return
	_stop()
	var nothing := Node.new()
	refresh(nothing)
	nothing.free()
	_poses = []
	_last = null
	levels = {}
	_dropped = false
	MeshClusters.prune()


## Level of a path in the last answer before it is cut to the range of the texture. INF = not asked.
func raw_level(path: String) -> float:
	if not levels.has(path):
		return INF
	return NeededLevel.raw_level(_last.fewest[_last.paths.find(path)]) + _last.bias


# --- One look ---------------------------------------------------------------------------------


func _start() -> void:
	_round = Round.new()
	_round.records = _records.values()
	_round.poses = _poses
	_round.bias = _bias
	_round.paths = _paths.duplicate()
	_round.sizes = _sizes.duplicate()
	_round.fewest.resize(_paths.size())
	_round.fewest.fill(INF)


## Copies where the nodes are. True when all are done.
func _copy_places(end: int) -> bool:
	var records := _round.records
	var at := _round.copied
	while at < records.size():
		var record := records[at]
		at += 1
		var node := record.node
		record.shown = false
		if not is_instance_valid(node):
			_drop(record.id)
		elif node.is_inside_tree() and node.is_visible_in_tree() and node.layers & _mask != 0:
			record.shown = true
			record.place = node.global_transform
		if end > 0 and at % 16 == 0 and Time.get_ticks_usec() >= end:
			break
	_round.copied = at
	return at >= records.size()


func _publish() -> void:
	levels = _round.levels
	_last = _round
	_last.records = []
	_round = null
	_busy = false
	if _dropped:
		_dropped = false
		MeshClusters.prune()


func _stop() -> void:
	if _task >= 0:
		_round.cancelled = true
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
	_round = null
	_busy = false


# --- Reading the scene ------------------------------------------------------------------------


static func _under(root: Node) -> Array[Node]:
	var nodes := root.find_children("*", "GeometryInstance3D", true, false)
	if root is GeometryInstance3D:
		nodes.append(root)
	return nodes


func _read_waiting(end: int) -> void:
	while not _order.is_empty() and (end == 0 or Time.get_ticks_usec() < end):
		var id: int = _order.pop_back()
		if _waiting.erase(id) and is_instance_id_valid(id):
			_read(instance_from_id(id) as GeometryInstance3D)


func _read(node: GeometryInstance3D) -> void:
	var id := node.get_instance_id()
	var old: Record = _records.get(id)
	var record := Record.new()
	record.id = id
	record.node = node
	if node.visibility_range_end > 0.0:
		record.range_end = node.visibility_range_end + node.visibility_range_end_margin
		record.middle = node.get_aabb().get_center()
	if node is MeshInstance3D and (node as MeshInstance3D).mesh != null:
		_add_mesh(record, (node as MeshInstance3D).mesh, null)
	elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
		var many := (node as MultiMeshInstance3D).multimesh
		if many.mesh != null:
			_add_mesh(record, many.mesh, many)
	else:
		_add_unknown(record)
	if old != null:
		_release(old)
	if record.items.is_empty():
		_records.erase(id)
	else:
		_records[id] = record


func _drop(id: int) -> void:
	var record: Record = _records.get(id)
	if record != null:
		_records.erase(id)
		_release(record)


## Gives back the slots of the textures. A look under way has its own copy of the list.
func _release(record: Record) -> void:
	_dropped = true
	for item in record.items:
		for slot in item.textures:
			_uses[slot] -= 1
			if _uses[slot] == 0:
				_index.erase(_paths[slot])
				triplanar.erase(_paths[slot])
				unresolved.erase(_paths[slot])
				_free.append(slot)


func _add_mesh(record: Record, mesh: Mesh, many: MultiMesh) -> void:
	var node := record.node
	for surface in mesh.get_surface_count():
		var material := node.material_override
		if material == null and node is MeshInstance3D:
			material = (node as MeshInstance3D).get_surface_override_material(surface)
		if material == null:
			material = mesh.surface_get_material(surface)
		var passes: Array[Material] = []
		for first: Material in [material, node.material_overlay]:
			while first != null and not first in passes:
				passes.append(first)
				first = first.next_pass
		for pass_of in passes:
			_add_material(record, mesh, surface, pass_of, many)


func _add_material(
	record: Record, mesh: Mesh, surface: int, material: Material, many: MultiMesh
) -> void:
	# Slots with the same UVs share one measure: channel (0, 1, or 2 = triplanar) to item.
	var parts: Dictionary[String, Item] = {}
	var slots: Array[Dictionary] = []
	var both_sides := false
	if material is BaseMaterial3D:
		slots = _base_slots(material as BaseMaterial3D)
		both_sides = (material as BaseMaterial3D).cull_mode != BaseMaterial3D.CULL_BACK
	elif material is ShaderMaterial:
		slots = _shader_slots(material as ShaderMaterial)
		var code := _code_of((material as ShaderMaterial).shader)
		both_sides = code.contains("cull_disabled") or code.contains("cull_front")
	for slot in slots:
		var path: String = slot.path
		# Texels per UV unit along the two axes, as the smaller one times `weights`.
		var side := Vector2(slot.size) * (slot.scale as Vector2).abs()
		var texels := minf(side.x, side.y)
		var weights := side / texels if texels > 0.0 else Vector2.ONE
		var key := "%d/%s/%.3v" % [slot.channel, slot.why, weights]
		if not parts.has(key):
			var made := Item.new()
			made.both_sides = both_sides
			made.grow = record.node.extra_cull_margin
			if slot.why == "":
				_give_clusters(made, record.node, mesh, surface, int(slot.channel), weights, many)
			parts[key] = made
			record.items.append(made)
		var item := parts[key]
		if item.clusters == null and not unresolved.has(path):
			unresolved[path] = slot.why if slot.why != "" else "mesh without UVs"
		if slot.channel >= 2:
			triplanar[path] = true
		item.textures.append(_texture_index(path, slot.size))
		item.texels.append(texels)
		item.sharp.append(1 if slot.sharp else 0)


func _give_clusters(
	item: Item, node: Node, mesh: Mesh, surface: int, channel: int, weights: Vector2, many: MultiMesh
) -> void:
	var body := node as MeshInstance3D
	if channel >= 2:
		item.clusters = MeshClusters.box(mesh.get_aabb(), 1.0, TRIPLANAR_SLANT)
		item.whole_only = true
		item.stretch_free = channel == 3
	else:
		item.clusters = MeshClusters.of(mesh, surface, channel, trim, weights)
		if item.clusters == null:
			return
	var shapes := mesh as ArrayMesh
	var bends := shapes != null and shapes.get_blend_shape_count() > 0
	if body != null and (body.skin != null or bends):
		# Bones move the triangles away from their groups: one box, half a body wider.
		item.whole_only = true
		item.grow += mesh.get_aabb().get_longest_axis_size() * 0.5
	if many == null:
		return
	item.many = true
	item.places = _places_of(many)
	_make_chunks(item)


## Places of the instances that are drawn, read all together from the buffer.
static func _places_of(many: MultiMesh) -> Array[Transform3D]:
	var list: Array[Transform3D] = []
	var count := many.visible_instance_count
	if count < 0:
		count = many.instance_count
	var data := many.buffer
	if data.is_empty() or many.transform_format != MultiMesh.TRANSFORM_3D:
		for i in count:
			list.append(many.get_instance_transform(i))
		return list
	@warning_ignore("integer_division")
	var stride := data.size() / many.instance_count
	for i in count:
		var at := i * stride
		list.append(Transform3D(
			Vector3(data[at], data[at + 4], data[at + 8]),
			Vector3(data[at + 1], data[at + 5], data[at + 9]),
			Vector3(data[at + 2], data[at + 6], data[at + 10]),
			Vector3(data[at + 3], data[at + 7], data[at + 11])
		))
	return list


## Halves the instances along their longest side until each box holds CHUNK of them at most.
func _make_chunks(item: Item) -> void:
	var whole := item.clusters
	var waiting: Array[PackedInt32Array] = []
	if not item.places.is_empty():
		waiting.append(PackedInt32Array(range(item.places.size())))
	while not waiting.is_empty():
		var group: PackedInt32Array = waiting.pop_back()
		var box := AABB()
		var stretch := 0.0
		var body := AABB(whole.centres[0] - whole.halves[0], whole.halves[0] * 2.0)
		for i in group.size():
			var place := item.places[group[i]]
			box = place * body if i == 0 else box.merge(place * body)
			var own := 1.0 if item.stretch_free else NeededLevel.largest_scale(place.basis)
			stretch = maxf(stretch, own)
		if group.size() <= CHUNK:
			if stretch > 0.0:
				item.chunks.append(MeshClusters.box(
					box, whole.dense[0] / stretch, whole.sparse[0] / stretch
				))
				item.members.append(group)
			continue
		var axis := box.get_longest_axis_index()
		var ranks := PackedVector2Array()
		for member in group:
			ranks.append(Vector2(item.places[member].origin[axis], member))
		ranks.sort()
		var order := PackedInt32Array()
		for rank in ranks:
			order.append(int(rank.y))
		@warning_ignore("integer_division")
		var middle := order.size() / 2
		waiting.append(order.slice(0, middle))
		waiting.append(order.slice(middle))


## Particles, CSG, sprites, labels: their textures stay at level 0.
func _add_unknown(record: Record) -> void:
	var node := record.node
	var item := Item.new()
	var found: Array[Material] = [node.material_override, node.material_overlay]
	if node is GPUParticles3D:
		for i in (node as GPUParticles3D).draw_passes:
			var mesh := (node as GPUParticles3D).get_draw_pass_mesh(i)
			for surface in mesh.get_surface_count() if mesh != null else 0:
				found.append(mesh.surface_get_material(surface))
	elif node is CPUParticles3D and (node as CPUParticles3D).mesh != null:
		found.append((node as CPUParticles3D).mesh.surface_get_material(0))
	elif node.get("material") is Material:
		found.append(node.get("material"))
	var textures: Array[Dictionary] = []
	for material in found:
		if material is BaseMaterial3D:
			textures.append_array(_base_slots(material as BaseMaterial3D))
		elif material is ShaderMaterial:
			textures.append_array(_shader_slots(material as ShaderMaterial))
	if node.get("texture") is Texture2D:
		textures.append(_slot(node.get("texture") as Texture2D, Vector2.ONE, 0, false, ""))
	for slot in textures:
		if slot.path != "":
			unresolved[slot.path] = "drawn by a " + node.get_class()
			item.textures.append(_texture_index(slot.path, slot.size))
			item.texels.append(1.0)
			item.sharp.append(0)
	if not item.textures.is_empty():
		record.items.append(item)


## The slot of a texture, one use more.
func _texture_index(path: String, size_of: Vector2i) -> int:
	var slot: int = _index.get(path, -1)
	if slot < 0:
		if _free.is_empty():
			slot = _paths.size()
			_paths.append("")
			_sizes.append(0.0)
			_uses.append(0)
		else:
			slot = _free[-1]
			_free.resize(_free.size() - 1)
		_index[path] = slot
		_paths[slot] = path
		_sizes[slot] = maxf(size_of.x, size_of.y)
	_uses[slot] += 1
	return slot


static func _slot(
	texture: Texture2D, scale: Vector2, channel: int, sharp: bool, why: String
) -> Dictionary:
	return {
		"path": texture.resource_path,
		"size": Vector2i(texture.get_width(), texture.get_height()),
		"scale": scale,
		"channel": channel,
		"sharp": sharp,
		"why": why,
	}


## Channel 0 = UV, 1 = UV2, 2 = triplanar in the space of the object, 3 = in the world.
func _base_slots(material: BaseMaterial3D) -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	var filter := material.texture_filter
	var sharp := filter in [
		BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC,
		BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS_ANISOTROPIC
	]
	var why := ""
	if filter in [BaseMaterial3D.TEXTURE_FILTER_NEAREST, BaseMaterial3D.TEXTURE_FILTER_LINEAR]:
		why = "filter without smaller levels"
	elif material.billboard_mode != BaseMaterial3D.BILLBOARD_DISABLED:
		why = "billboard"
	elif material.fixed_size:
		why = "fixed size on screen"
	elif material.heightmap_enabled:
		why = "heightmap moves the UVs"
	for param in BaseMaterial3D.TEXTURE_MAX:
		var texture := material.get_texture(param as BaseMaterial3D.TextureParam)
		if texture == null or texture.resource_path == "":
			continue
		var second: bool = (
			(param in DETAIL and material.detail_uv_layer == BaseMaterial3D.DETAIL_UV_2)
			or (param == BaseMaterial3D.TEXTURE_EMISSION and material.emission_on_uv2)
			or (param == BaseMaterial3D.TEXTURE_AMBIENT_OCCLUSION and material.ao_on_uv2)
		)
		var scale := material.uv2_scale if second else material.uv1_scale
		var three := material.uv2_triplanar if second else material.uv1_triplanar
		var world := material.uv2_world_triplanar if second else material.uv1_world_triplanar
		var channel := 1 if second else 0
		var flat := Vector2(scale.x, scale.y)
		if three:
			channel = 3 if world else 2
			flat = Vector2.ONE * minf(absf(scale.x), minf(absf(scale.y), absf(scale.z)))
		list.append(_slot(texture, flat, channel, sharp, why))
	return list


# --- Shaders ------------------------------------------------------------------------------------


## Finds how the code reads each texture. Only plain forms are understood: UV or UV2, times or
## plus numbers and uniforms, also through one `vec2 name = ...;`. The rest stays at level 0.
func _shader_slots(material: ShaderMaterial) -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	if material.shader == null:
		return list
	var reads := _reads_of(material.shader)
	for uniform: Dictionary in material.shader.get_shader_uniform_list():
		var value: Variant = material.get_shader_parameter(uniform.name)
		if value == null:
			value = material.shader.get_default_texture_parameter(uniform.name)
		var several: Array = value if value is Array else [value]
		for texture: Variant in several:
			if not texture is Texture2D or (texture as Texture2D).resource_path == "":
				continue
			var read: Dictionary = reads.get(uniform.name, {"why": "not read by a plain texture()"})
			if read.why != "":
				list.append(_slot(texture, Vector2.ONE, 0, false, read.why))
				continue
			for use: Dictionary in read.uses:
				var scale := Vector2.ONE * float(use.number)
				var why := ""
				for name_of: String in use.factors:
					var factor: Variant = material.get_shader_parameter(name_of)
					if factor == null:
						factor = RenderingServer.shader_get_parameter_default(
							material.shader.get_rid(), name_of
						)
					if factor is Vector2:
						scale *= factor as Vector2
					elif factor is float or factor is int:
						scale *= float(factor)
					else:
						why = "scale '%s' unknown" % name_of
				list.append(_slot(texture, scale, int(use.channel), read.sharp, why))
	return list


## {uniform: {why, sharp, uses: [{channel, number, factors}]}} of a shader, read once.
func _reads_of(shader: Shader) -> Dictionary:
	var id := shader.get_rid().get_id()
	if _codes.has(id):
		return _codes[id]
	var code := _code_of(shader)
	var reads: Dictionary = {}
	_codes[id] = reads
	var moved := RegEx.create_from_string("\\bUV2?(\\.\\w+)?\\s*[-+*/]?=[^=]").search(code) != null
	var vertex := _body_of(code, "vertex")
	var declared := RegEx.create_from_string("uniform\\s+sampler2D\\s+(\\w+)([^;]*);")
	for found in declared.search_all(code):
		var name_of := found.get_string(1)
		var hints := found.get_string(2)
		var read := {"why": "", "sharp": hints.contains("anisotropic"), "uses": []}
		reads[name_of] = read
		if moved:
			read.why = "the shader moves the UVs"
		elif hints.contains("filter_") and not hints.contains("mipmap"):
			read.why = "filter without smaller levels"
		elif RegEx.create_from_string("\\b%s\\b" % name_of).search(vertex) != null:
			read.why = "read in vertex(), where the card uses level 0"
		else:
			_find_uses(code, name_of, read)
	return reads


## What is between the brackets of a function without arguments. "" when there is none.
static func _body_of(code: String, function: String) -> String:
	var start := RegEx.create_from_string("\\bvoid\\s+%s\\s*\\([^)]*\\)\\s*\\{" % function).search(code)
	if start == null:
		return ""
	var depth := 1
	for at in range(start.get_end(), code.length()):
		if code[at] == "{":
			depth += 1
		elif code[at] == "}":
			depth -= 1
			if depth == 0:
				return code.substr(start.get_end(), at - start.get_end())
	return code.substr(start.get_end())


func _find_uses(code: String, name_of: String, read: Dictionary) -> void:
	var mentions := RegEx.create_from_string("\\b%s\\b" % name_of).search_all(code).size() - 1
	# Questions about the texture read no texels.
	var asks := "\\btexture(Size|QueryLod|QueryLevels)\\s*\\(\\s*%s\\b" % name_of
	mentions -= RegEx.create_from_string(asks).search_all(code).size()
	var calls := RegEx.create_from_string("\\btexture\\s*\\(\\s*%s\\s*," % name_of).search_all(code)
	if calls.is_empty() or calls.size() != mentions:
		read.why = "not read by a plain texture()"
		return
	for call_of in calls:
		var use := _parse(code, _argument(code, call_of.get_end()), true)
		if use.is_empty():
			read.why = "UVs worked out by the shader"
			return
		read.uses.append(use)


## The text up to the comma or bracket that ends an argument. "" when a bias follows.
static func _argument(code: String, from: int) -> String:
	var depth := 0
	for at in range(from, code.length()):
		match code[at]:
			"(", "[":
				depth += 1
			")", "]":
				if depth == 0:
					return code.substr(from, at - from).strip_edges()
				depth -= 1
			",":
				if depth == 0:
					return ""
	return ""


## {channel, number, factors} of `UV * a * 2.0 + b`, {} when it is anything else.
func _parse(code: String, text: String, follow: bool) -> Dictionary:
	var product := text
	var plus := RegEx.create_from_string("\\s[+-]\\s").search(text)
	if plus != null:
		product = text.substr(0, plus.get_start())
		var rest := text.substr(plus.get_end())
		# What is added must be the same for the whole surface: numbers, uniforms and TIME.
		for word in RegEx.create_from_string("[A-Za-z_]\\w*").search_all(rest):
			var known := word.get_string() in ["TIME", "vec2", "x", "y"]
			if not known and not _is_uniform(code, word.get_string()):
				return {}
	var use := {"channel": -1, "number": 1.0, "factors": []}
	for piece in product.split("*"):
		var word := piece.strip_edges()
		if word == "UV" or word == "UV2":
			if use.channel >= 0:
				return {}
			use.channel = 0 if word == "UV" else 1
		elif word.is_valid_float():
			use.number *= float(word)
		elif _is_uniform(code, word):
			use.factors.append(word)
		else:
			var made := RegEx.create_from_string("\\bvec2\\s+%s\\s*=\\s*([^;]+);" % word)
			if not follow or not word.is_valid_identifier():
				return {}
			var first := made.search_all(code)
			var writes := RegEx.create_from_string("\\b%s(\\.\\w+)?\\s*[-+*/]?=[^=]" % word)
			if first.size() != 1 or writes.search_all(code).size() != 1:
				return {}
			var inner := _parse(code, first[0].get_string(1).strip_edges(), false)
			if inner.is_empty() or use.channel >= 0:
				return {}
			use.channel = inner.channel
			use.number *= float(inner.number)
			use.factors.append_array(inner.factors)
	return use if use.channel >= 0 else {}


static func _is_uniform(code: String, word: String) -> bool:
	if not word.is_valid_identifier():
		return false
	# The value of an instance or global uniform is not in the material.
	return RegEx.create_from_string(
		"(?<!instance )(?<!global )\\buniform\\s+\\w+\\s+%s\\b" % word
	).search(code) != null


## The code with its includes and without comments, in single spaces.
static func _code_of(shader: Shader) -> String:
	if shader == null:
		return ""
	var code := _with_includes(shader.code, shader.resource_path, 16)
	code = RegEx.create_from_string("//[^\\n]*|/\\*[\\s\\S]*?\\*/").sub(code, "", true)
	return RegEx.create_from_string("\\s+").sub(code, " ", true)


## A relative include starts from the folder of the file that names it.
static func _with_includes(code: String, from: String, depth: int) -> String:
	var whole := ""
	var at := 0
	for found in RegEx.create_from_string("#include\\s+\"([^\"]+)\"").search_all(code):
		var path := found.get_string(1)
		if path.is_relative_path():
			path = from.get_base_dir().path_join(path).simplify_path()
		var part := load(path) as ShaderInclude if ResourceLoader.exists(path) else null
		whole += code.substr(at, found.get_start() - at)
		if part != null and depth > 0:
			whole += _with_includes(part.code, path, depth - 1)
		at = found.get_end()
	return whole + code.substr(at)
