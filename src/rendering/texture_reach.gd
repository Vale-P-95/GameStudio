class_name TextureReach
extends Node
## Keeps the large textures of the models whole only where the camera can tell. A 4K picture on a
## model thirty metres away is drawn from its copy of 1024 texels or less: the rest of it fills the
## video memory and is never read. Here such a texture keeps on the card only the levels that can
## be read, and gets the others back some metres before the camera is near enough to see them.
##
## No shader and no material changes: the texture keeps its place, only its content is replaced.
## What cannot be measured stays whole: repeated plants and kit pieces (MultiMesh), shaders not
## listed in READS, whatever Wren wears or holds, models that arrive while playing.
##
## Example, once the land is loaded:
##     TextureReach.watch(world, player)
## When the land goes away, what others still use goes back to full size and the node frees itself.

## Textures with a longer side than this are looked after, and none goes below it.
const SMALL_SIDE := 1024
## Metres the camera is taken to be nearer than it is, so that the levels arrive before they show.
const AHEAD := 5.0
## More metres to go away before a level is let go, so that it does not come and go.
const BEHIND := 4.0
## Levels kept finer than the sums ask, for what the card may round differently.
const SPARE_LEVEL := 0.5
## Models looked at in one frame, and pictures read at the same time.
const LOOKS_PER_FRAME := 96
const READS_AT_ONCE := 3
## How each shader reads its textures: the UVs of the model times `scale`, and times the smaller
## side of the parameter `by`. With `metres` it lays them by metre instead, on three sides.
const READS := {
	"weapon_part":
	{
		"detail_map": {"scale": 0.23, "by": "tiles"},
		"relief_map": {"scale": 1.0, "by": "tiles"},
	},
	"weapon_hero":
	{
		"albedo_map": {"scale": 1.0},
		"normal_map": {"scale": 1.0},
		"orm_map": {"scale": 1.0},
		"steel_detail": {"scale": 0.577, "by": "tiles", "metres": true},
	},
	"creature_paint":
	{"skin_tex": {"scale": 1.0}, "relief_tex": {"scale": 1.0}, "orm_tex": {"scale": 1.0}},
	"creature_paint_thin":
	{"skin_tex": {"scale": 1.0}, "relief_tex": {"scale": 1.0}, "orm_tex": {"scale": 1.0}},
	"creature_ink": {"skin": {"scale": 1.0}},
}


## One model that shows a texture.
class Look:
	extends RefCounted
	var node: GeometryInstance3D
	var box := AABB()
	## Sparsest texels on a metre, at scale 1. 0 = whole: not measured, or not measured yet.
	var texels := 0.0
	## Texels that one UV unit is worth.
	var texels_per_uv := 0.0
	var place := Transform3D()
	var bounds := AABB()
	var scale := 0.0


class Entry:
	extends RefCounted
	var levels: TextureLevels
	var texture: WeakRef
	var source := ""
	var looks: Array[Look] = []
	## Some model of the land shows it in a way that cannot be measured: it stays whole for good.
	var fixed := false
	var now := 0
	var coarsest := 0
	var task := -1
	var asked := 0
	var asked_at := 0
	var fresh := RID()

	## On a thread of the engine: reads the file and gives the picture to the card.
	func load_level() -> void:
		var image := levels.read(asked)
		if image != null:
			fresh = RenderingServer.texture_2d_create(image)


static var _only: TextureReach


## One surface of a mesh whose UVs have to be measured, and the models that wait for it.
class Measure:
	extends RefCounted
	var mesh: Mesh
	var surface := 0
	var key := ""
	var looks: Array[Look] = []
	var uv := 0.0

	## On a thread of the engine: it reads the triangles back from the card.
	func run() -> void:
		uv = TextureLevels.sparsest_uv(mesh, surface)


## The node whose models are always seen from near: Wren.
var near: Node
## True = everything goes back to full size and stays there: to compare.
var whole := false
## Size of the screen to work for; zero = that of the window. To weigh a large one from a small one.
var screen := Vector2.ZERO
## Milliseconds spent on reading the models, all together, and the longest that a finer level took
## from when it was asked for to when it was in place.
var read_msec := 0
var slowest_msec := 0

var _entries: Array[Entry] = []
var _by_texture: Dictionary[int, Entry] = {}
var _densities: Dictionary[String, float] = {}
var _measures: Dictionary[String, Measure] = {}
var _measuring: Measure
var _measure_task := -1
## What each material reads, while the models of a land are being read.
var _slots: Dictionary[int, Array] = {}
var _waiting: Array[Entry] = []
var _next := 0
var _closing := false


## Looks after the textures of `world` until it leaves the tree. It does nothing without a graphics
## card (tests, servers), where there is no video memory to spare.
static func watch(world: Node, player: Node) -> void:
	if RenderingServer.get_rendering_device() == null:
		return
	# Many models get their materials in their first frame.
	for frame in 3:
		await world.get_tree().process_frame
		if not is_instance_valid(world) or not world.is_inside_tree():
			return
	# One only: two would each believe to know what is on the card.
	if not is_instance_valid(_only) or _only.is_queued_for_deletion():
		_only = TextureReach.new()
		_only.name = "TextureReach"
		# Beside the land and not in it, to outlive it.
		world.get_tree().root.add_child(_only)
	_only._closing = false
	_only.near = player
	_only.read(world)
	world.tree_exiting.connect(_only.close, CONNECT_ONE_SHOT)


## Notes the models under `root` now. Their UVs are measured afterwards, one mesh at a time.
func read(root: Node) -> void:
	var started := Time.get_ticks_msec()
	for node in root.find_children("*", "GeometryInstance3D", true, false):
		_add(node, true)
	_slots.clear()
	_drop_useless_measures()
	read_msec += Time.get_ticks_msec() - started


## Stops saving memory: what is still alive is made whole again, a few textures at a time.
func close() -> void:
	_closing = true
	_measures.clear()


## Megabytes on the card for the textures looked after, and what they would take whole.
func weight() -> Vector2:
	var sum := Vector2.ZERO
	for entry in _entries:
		sum += Vector2(entry.levels.bytes_from(entry.now), entry.levels.bytes_from(0))
	return sum / 1048576.0


## How many textures are looked after, how many wait for a finer level, and how many for a coarser
## one or for a measure.
func state() -> Vector3i:
	var late := 0
	var early := 0
	for entry in _entries:
		late += int(wanted(entry, 0.0) < entry.now)
		early += int(wanted(entry, BEHIND) > entry.now)
	return Vector3i(_entries.size(), late, early + _measures.size())


## The level that `entry` needs now, seen from `behind` metres nearer still.
func wanted(entry: Entry, behind: float) -> int:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if entry.fixed or whole or _closing or camera == null:
		return 0
	var size := screen if screen != Vector2.ZERO else Vector2(get_window().size)
	var pixels := TextureLevels.pixels_per_metre(
		size.y, deg_to_rad(camera.fov), size.x / maxf(size.y, 1.0)
	)
	var eye := camera.global_position
	var level := float(entry.coarsest)
	var alive := false
	for i in range(entry.looks.size() - 1, -1, -1):
		var look := entry.looks[i]
		if not is_instance_valid(look.node):
			entry.looks.remove_at(i)
			continue
		alive = true
		if look.texels <= 0.0:
			return 0
		if not look.node.is_inside_tree():
			continue
		var distance := _distance(look, eye) - AHEAD - behind
		if distance <= 0.0:
			return 0
		var needed := TextureLevels.level_at(look.texels / look.scale, distance, pixels)
		level = minf(level, needed - SPARE_LEVEL)
		if level < 1.0:
			return 0
	return floori(level) if alive else 0


## The entry of a texture by the name of its file; null when it is not looked after.
func entry_of_file(file: String) -> Entry:
	for entry in _entries:
		if entry.source.get_file() == file:
			return entry
	return null


## The entries of the textures that a model shows.
func entries_of(node: Node) -> Array[Entry]:
	return _entries.filter(
		func(entry: Entry) -> bool:
			return entry.looks.any(func(look: Look) -> bool: return look.node == node)
	)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().node_added.connect(_on_node_added)


func _exit_tree() -> void:
	while _measure_task >= 0 and not WorkerThreadPool.is_task_completed(_measure_task):
		# The thread waits for the card, and the card waits for this one.
		RenderingServer.force_sync()
		OS.delay_usec(100)
	if _measure_task >= 0:
		WorkerThreadPool.wait_for_task_completion(_measure_task)
	for entry in _waiting:
		WorkerThreadPool.wait_for_task_completion(entry.task)
		if entry.fresh.is_valid():
			RenderingServer.free_rid(entry.fresh)
	_waiting.clear()


func _process(_delta: float) -> void:
	_swap_one()
	_measure_one()
	var seen := 0
	for i in _entries.size():
		if seen >= LOOKS_PER_FRAME or _waiting.size() >= READS_AT_ONCE:
			break
		_next = (_next + 1) % _entries.size()
		var entry := _entries[_next]
		if entry.texture.get_ref() == null:
			if entry.task < 0:
				_forget(entry)
				break
			continue
		seen += 1 + entry.looks.size()
		if entry.fixed and entry.now == 0 and entry.task < 0:
			_entries.erase(entry)
			break
		if entry.task < 0:
			_decide(entry)
	if _closing and _waiting.is_empty() and _all_whole():
		queue_free()


## Asks for another level when the camera has come nearer, or has gone well away.
func _decide(entry: Entry) -> void:
	var finer := wanted(entry, 0.0)
	if finer < entry.now:
		_ask(entry, finer)
		return
	var coarser := wanted(entry, BEHIND)
	# One at a time, and never before the needs of the near ones.
	if coarser > entry.now and _waiting.is_empty():
		_ask(entry, coarser)


## Forgets the measures that only textures left whole for good were waiting for.
func _drop_useless_measures() -> void:
	var needed: Dictionary[Look, bool] = {}
	for entry in _entries:
		for look in entry.looks:
			needed[look] = true
	for key: String in _measures.keys():
		if not _measures[key].looks.any(func(look: Look) -> bool: return needed.has(look)):
			_measures.erase(key)


## Takes the UVs of the mesh just measured and sends the next one.
func _measure_one() -> void:
	if _measure_task >= 0:
		if not WorkerThreadPool.is_task_completed(_measure_task):
			return
		WorkerThreadPool.wait_for_task_completion(_measure_task)
		_measure_task = -1
		_measures.erase(_measuring.key)
		_densities[_measuring.key] = _measuring.uv
		for look in _measuring.looks:
			look.texels = _measuring.uv * look.texels_per_uv
		_measuring = null
	if _measures.is_empty() or _closing:
		return
	_measuring = _measures.values()[0]
	_measure_task = WorkerThreadPool.add_task(_measuring.run, false, "TextureReach")


func _ask(entry: Entry, level: int) -> void:
	entry.asked = level
	entry.asked_at = Time.get_ticks_msec()
	# What is coming near goes before the rest of the work of the engine's threads.
	var urgent := level < entry.now
	entry.task = WorkerThreadPool.add_task(entry.load_level, urgent, "TextureReach")
	_waiting.append(entry)


## Puts in place one picture that has arrived: one a frame, so that no frame pays for many.
func _swap_one() -> void:
	for entry in _waiting:
		if not WorkerThreadPool.is_task_completed(entry.task):
			continue
		WorkerThreadPool.wait_for_task_completion(entry.task)
		_waiting.erase(entry)
		entry.task = -1
		var texture: Texture2D = entry.texture.get_ref()
		var fresh := entry.fresh
		entry.fresh = RID()
		if not fresh.is_valid():
			push_warning("TextureReach: %s cannot be read, it stays as it is" % entry.source)
			_forget(entry)
		elif texture == null:
			RenderingServer.free_rid(fresh)
		else:
			var rid := texture.get_rid()
			RenderingServer.texture_replace(rid, fresh)
			# The new content brings its own size and no name: put the old ones back.
			RenderingServer.texture_set_size_override(rid, entry.levels.width, entry.levels.height)
			RenderingServer.texture_set_path(rid, entry.source)
			if entry.asked < entry.now:
				slowest_msec = maxi(slowest_msec, Time.get_ticks_msec() - entry.asked_at)
			entry.now = entry.asked
		return


## Metres from the camera to the box around a model.
static func _distance(look: Look, eye: Vector3) -> float:
	var place := look.node.global_transform
	if look.scale == 0.0 or place != look.place:
		look.place = place
		look.bounds = place * look.box
		var size := place.basis.get_scale().abs()
		look.scale = maxf(maxf(size.x, maxf(size.y, size.z)), 0.001)
	return eye.distance_to(eye.clamp(look.bounds.position, look.bounds.end))


func _all_whole() -> bool:
	for entry in _entries:
		if entry.now > 0 and entry.texture.get_ref() != null:
			return false
	return true


func _forget(entry: Entry) -> void:
	_entries.erase(entry)
	for key: int in _by_texture.keys():
		if _by_texture[key] == entry:
			_by_texture.erase(key)


# --- Reading the models -------------------------------------------------------------------------


func _on_node_added(node: Node) -> void:
	if node is GeometryInstance3D and not _closing:
		# Its materials are often given in _ready.
		_add_later.call_deferred(node.get_instance_id())


func _add_later(id: int) -> void:
	if is_instance_id_valid(id):
		_add(instance_from_id(id) as GeometryInstance3D, false)


## Notes the textures of a model. While playing it only adds to the textures already looked after:
## what comes with the model itself is near, and stays whole.
func _add(node: GeometryInstance3D, loading: bool) -> void:
	var mesh: Mesh = null
	if node is MeshInstance3D:
		mesh = (node as MeshInstance3D).mesh
	elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
		mesh = (node as MultiMeshInstance3D).multimesh.mesh
	var measured := node is MeshInstance3D and not _is_near(node)
	if mesh == null:
		for material: Material in [node.material_override, node.get("process_material")]:
			_note(node, null, 0, material, false, loading)
		return
	for surface in mesh.get_surface_count():
		var material := node.material_override
		if material == null and node is MeshInstance3D:
			material = (node as MeshInstance3D).get_surface_override_material(surface)
		if material == null:
			material = mesh.surface_get_material(surface)
		for first: Material in [material, node.material_overlay]:
			while first != null:
				_note(node, mesh, surface, first, measured, loading)
				first = first.next_pass


## True for Wren and for what is drawn in another picture than the game's.
func _is_near(node: Node) -> bool:
	if near != null and is_instance_valid(near) and near.is_ancestor_of(node):
		return true
	return node.is_inside_tree() and node.get_viewport() != node.get_tree().root


func _note(
	node: GeometryInstance3D,
	mesh: Mesh,
	surface: int,
	material: Material,
	measured: bool,
	loading: bool
) -> void:
	if material == null:
		return
	var key := material.get_instance_id()
	var slots: Array = _slots.get(key, [])
	if not _slots.has(key):
		slots = _slots_with_entries(material, loading)
		if loading:
			_slots[key] = slots
	for slot: Dictionary in slots:
		var entry: Entry = slot.entry
		if entry.fixed:
			continue
		if loading and not (measured and slot.scale > 0.0):
			_fix(entry)
			continue
		if not loading and entry.looks.any(func(known: Look) -> bool: return known.node == node):
			continue
		var look := Look.new()
		look.node = node
		look.box = node.get_aabb()
		if node is MeshInstance3D and (node as MeshInstance3D).skin != null:
			# Bones carry the body out of the box it was made in.
			look.box = look.box.grow(look.box.get_longest_axis_size() * 0.5)
		if measured and slot.scale > 0.0:
			look.texels_per_uv = slot.scale * mini(entry.levels.width, entry.levels.height)
			if slot.metres:
				look.texels = look.texels_per_uv
			else:
				_measure(look, mesh, surface)
		entry.looks.append(look)


## The slots of a material whose textures are looked after, each with its entry.
func _slots_with_entries(material: Material, loading: bool) -> Array[Dictionary]:
	var kept: Array[Dictionary] = []
	for slot in slots_of(material):
		slot.entry = _entry_of(slot.texture, loading)
		slot.erase("texture")
		if slot.entry != null:
			kept.append(slot)
	return kept


## Leaves a texture whole for good and stops to look at it.
func _fix(entry: Entry) -> void:
	entry.fixed = true
	entry.looks.clear()
	# One made small in an earlier land is let go when it is whole again (_process).
	if entry.now == 0 and entry.task < 0:
		_entries.erase(entry)


## Gives `look` the density of its mesh, now if it is known or when its turn comes.
func _measure(look: Look, mesh: Mesh, surface: int) -> void:
	var key := "%d/%d" % [mesh.get_rid().get_id(), surface]
	if _densities.has(key):
		look.texels = _densities[key] * look.texels_per_uv
		return
	if not _measures.has(key):
		var measure := Measure.new()
		measure.key = key
		measure.mesh = mesh
		measure.surface = surface
		_measures[key] = measure
	_measures[key].looks.append(look)


func _entry_of(texture: Texture2D, loading: bool) -> Entry:
	var id := texture.get_instance_id()
	if _by_texture.has(id):
		return _by_texture[id]
	if not loading or maxi(texture.get_width(), texture.get_height()) <= SMALL_SIDE:
		return null
	var file := texture as CompressedTexture2D
	var levels := TextureLevels.open(file.load_path) if file != null else null
	if levels == null:
		return null
	var entry := Entry.new()
	entry.levels = levels
	entry.texture = weakref(texture)
	entry.source = texture.resource_path
	entry.coarsest = levels.level_for_side(SMALL_SIDE)
	_entries.append(entry)
	_by_texture[id] = entry
	return entry


## The textures of a material as {texture, scale, metres}. `scale` multiplies the UVs; 0 when it is
## not known how the material reads the texture.
static func slots_of(material: Material) -> Array[Dictionary]:
	var slots: Array[Dictionary] = []
	if material is BaseMaterial3D:
		var base := material as BaseMaterial3D
		var scale := _base_scale(base)
		for param in BaseMaterial3D.TEXTURE_MAX:
			var texture := base.get_texture(param)
			if texture != null:
				slots.append({"texture": texture, "scale": scale, "metres": base.uv1_triplanar})
	elif material is ShaderMaterial and (material as ShaderMaterial).shader != null:
		var custom := material as ShaderMaterial
		# The bodies with pose memory move their vertices, not their UVs.
		var code := custom.shader.resource_path.get_file().get_basename().trim_suffix("_living")
		var reads: Dictionary = READS.get(code, {})
		for uniform: Dictionary in custom.shader.get_shader_uniform_list():
			var value: Variant = custom.get_shader_parameter(uniform.name)
			for texture: Variant in value if value is Array else [value]:
				if texture is Texture2D:
					var read_as: Dictionary = reads.get(uniform.name, {})
					var scale := _shader_scale(custom, read_as)
					(
						slots
						. append(
							{
								"texture": texture,
								"scale": scale,
								"metres": read_as.get("metres", false),
							}
						)
					)
	return slots


static func _base_scale(base: BaseMaterial3D) -> float:
	var smooth := (
		base.texture_filter
		in [
			BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS,
			BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC,
		]
	)
	var plain := (
		base.billboard_mode == BaseMaterial3D.BILLBOARD_DISABLED
		and not base.fixed_size
		and not base.heightmap_enabled
		and not base.detail_enabled
		and not base.emission_on_uv2
		and not base.ao_on_uv2
	)
	if not smooth or not plain or base.uv1_world_triplanar:
		return 0.0
	var scale := base.uv1_scale.abs()
	if base.uv1_triplanar:
		return minf(scale.x, minf(scale.y, scale.z)) * 0.577
	return minf(scale.x, scale.y)


static func _shader_scale(material: ShaderMaterial, read_as: Dictionary) -> float:
	if read_as.is_empty():
		return 0.0
	var scale: float = read_as.scale
	if read_as.has("by"):
		var by: Variant = material.get_shader_parameter(read_as.by)
		if by == null:
			by = RenderingServer.shader_get_parameter_default(material.shader.get_rid(), read_as.by)
		if by is Vector2:
			scale *= minf(absf(by.x), absf(by.y))
		elif by is float or by is int:
			scale *= absf(float(by))
		else:
			return 0.0
	return scale
