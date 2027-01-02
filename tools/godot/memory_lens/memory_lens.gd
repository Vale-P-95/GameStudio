## Finds what fills the video memory of a loaded land. It walks from the nodes in the tree to
## every texture and mesh they lead to, asks the graphics device for the real format of each
## one, and counts the bytes. Then it looks at the contents: same picture twice, one colour
## only, no smaller copies, more texels than the surface can show.
##
## How a texture is reached is kept apart:
##  - "drawn": from the properties of a node (mesh, materials, particles, sky, terrain);
##  - "held": only from a variable, constant or static of a script, or from a scene it keeps;
##  - "cached": loaded from a file, but none of the walks above meets it.
##
## Observations only, no verdicts. Run it with memory_lens_run.tscn.
extends RefCounted

const DRAWN := "drawn"
const HELD := "held"
const CACHED := "cached"
## Triangles measured for each surface: enough for an average.
const TRIANGLE_SAMPLES := 1500
## Instances of a MultiMesh looked at to find the smallest and the largest.
const SCALE_SAMPLES := 512
## Side of the small copy that tells whether a picture is nearly one colour.
const GLANCE := 64
## Steps out of 255 that a channel may move in a picture of "nearly one colour".
const NEARLY := 2
## Classes that hold no picture and no mesh, or that are too big to walk through.
const CLOSED: Array[String] = [
	"Image",
	"Animation",
	"AnimationLibrary",
	"AudioStream",
	"BitMap",
	"Curve",
	"Font",
	"Gradient",
	"Noise",
	"Shader",
	"Shape3D",
	"Skin",
	"Translation"
]
## Bytes of a block of 4x4 pixels, where they are not 16.
const BLOCK_BYTES: Dictionary[String, int] = {"BC1": 8, "BC4": 8}


## Writes down the resources that the engine could not load: what they hold is not in the lists.
class Misses:
	extends Logger
	var paths: Dictionary[String, bool] = {}
	var _lock := Mutex.new()

	func _log_error(
		_function: String,
		_file: String,
		_line: int,
		code: String,
		rationale: String,
		_editor_notify: bool,
		_error_type: int,
		_script_backtraces: Array[ScriptBacktrace]
	) -> void:
		var text := rationale if rationale != "" else code
		if not text.contains("Failed loading resource"):
			return
		_lock.lock()
		paths[text.get_slice(": ", 1).trim_suffix(".")] = true
		_lock.unlock()


## Every texture met, by its id on the graphics device.
var textures: Dictionary[int, Dictionary] = {}
## Every mesh met, by its id on the rendering server.
var meshes: Dictionary[int, Dictionary] = {}
## MultiMesh buffers: id to {label, instances, bytes}.
var multimeshes: Dictionary[int, Dictionary] = {}
## Bytes of the copies of the vertices that skinned meshes keep for each body.
var skinned_bytes := 0
var nodes_walked := 0

var _rd := RenderingServer.get_rendering_device()
var _formats: Dictionary[int, String] = {}
var _computed := {}
var _children: Dictionary[int, Array] = {}
var _closures: Dictionary[int, Dictionary] = {}
var _held_seen: Dictionary[int, bool] = {}
## Objects made by getters (a PackedScene bundle...) must live as long as their ids are used.
var _kept: Array[Object] = []


func _init() -> void:
	for constant in ClassDB.class_get_enum_constants("RenderingDevice", "DataFormat"):
		var value := ClassDB.class_get_integer_constant("RenderingDevice", constant)
		_formats[value] = constant.trim_prefix("DATA_FORMAT_")


## Walks every node under `root`. What draws is followed first, for all the nodes, and only then
## what scripts hold: so "held" means that no node draws it.
## The node `skip` is left out: it is the one that measures.
func walk(root: Node, skip: Node = null) -> void:
	var nodes := root.find_children("*", "", true, false)
	nodes.append(root)
	nodes.erase(skip)
	nodes_walked = nodes.size()
	var held: Array[Array] = []
	for node: Node in nodes:
		_walk_node(node, held)
	for pair in held:
		_hold(pair[1], pair[0])


## Follows the resources of res:// that are loaded now: whatever this adds was met by no node
## and no script variable. Pictures of the interface kept by a theme can be among them.
func walk_cache(folder: String = "res://") -> void:
	var dir := DirAccess.open(folder)
	if dir == null or dir.file_exists(".gdignore"):
		return
	for sub in dir.get_directories():
		if not sub.begins_with("."):
			walk_cache(folder.path_join(sub))
	for file in dir.get_files():
		var path := folder.path_join(file).trim_suffix(".import")
		if file.get_extension() == "gd" or not ResourceLoader.has_cached(path):
			continue
		var found := ResourceLoader.get_cached_ref(path)
		if found != null:
			_hold(found, "cache: " + path, CACHED)


## Bytes of a texture on the device: its format, size, layers and smaller copies.
static func bytes_of(format: String, size: Vector3i, layers: int, mips: int) -> int:
	var total := 0
	for mip in mips:
		var wide := maxi(size.x >> mip, 1)
		var high := maxi(size.y >> mip, 1)
		var deep := maxi(size.z >> mip, 1)
		if format.begins_with("BC"):
			@warning_ignore("integer_division")
			var blocks := ((wide + 3) / 4) * ((high + 3) / 4)
			total += blocks * deep * BLOCK_BYTES.get(format.left(3), 16)
		else:
			total += wide * high * deep * pixel_bytes(format)
	return total * layers


## Bytes of one pixel of an uncompressed format, read from its name (R8G8B8A8_UNORM is 4).
static func pixel_bytes(format: String) -> int:
	if format.contains("PACK32"):
		return 4
	var bits := 0
	var digits := ""
	for letter in format + "_":
		if letter.is_valid_int():
			digits += letter
		else:
			bits += int(digits)
			digits = ""
	@warning_ignore("integer_division")
	return bits / 8


## Looks inside every texture. Adds `prints` (one fingerprint for each layer), `flat` ("",
## "exact" or "nearly") and `colour` to its entry. Slow: it reads each one back.
func look_inside() -> void:
	for entry: Dictionary in textures.values():
		entry.prints = []
		entry.flat = ""
		if entry.rid == RID() or int(entry.depth) > 1 or not entry.readable:
			continue
		var flats: Array[String] = []
		for layer: int in entry.layers:
			var image := _picture(entry, layer)
			if image == null or image.is_empty():
				continue
			entry.prints.append(_fingerprint(image))
			var glance := _flatness(image)
			flats.append(glance[0])
			entry.colour = glance[1]
		if not flats.is_empty() and not flats.has(""):
			entry.flat = "nearly" if flats.has("nearly") else "exact"


## The path of a texture or a mesh, or else who uses it: things made by code have no path.
static func full_name(entry: Dictionary) -> String:
	if String(entry.name).begins_with("res://"):
		return entry.name
	return "%s in %s" % [entry.name, entry.user]


## Groups of the same contents under different textures: `extra` is what the copies after the
## first one take. A layer of an array counts for its share of the array.
func same_pictures() -> Array[Dictionary]:
	var groups: Dictionary[String, Array] = {}
	for key in textures:
		var entry := textures[key]
		for i: int in entry.prints.size():
			var share: int = entry.bytes / entry.prints.size()
			var name_of := full_name(entry) + (" [layer %d]" % i if entry.layers > 1 else "")
			var group: Array = groups.get_or_add(entry.prints[i], [])
			# Layers of one array cannot share their memory: only the first of them counts.
			if not group.any(func(member: Array) -> bool: return member[3] == key):
				group.append([name_of, share, entry.reach, key])
	return _repeated(groups)


## Groups of meshes with the same vertices and indices under different resources.
func same_meshes() -> Array[Dictionary]:
	var groups: Dictionary[String, Array] = {}
	for entry: Dictionary in meshes.values():
		if entry.bytes > 0:
			groups.get_or_add(entry.print, []).append([full_name(entry), entry.bytes, entry.reach])
	return _repeated(groups)


func _repeated(groups: Dictionary[String, Array]) -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	for members: Array in groups.values():
		if members.size() < 2:
			continue
		var bytes := 0
		var largest := 0
		for member: Array in members:
			bytes += int(member[1])
			largest = maxi(largest, int(member[1]))
		list.append({"extra": bytes - largest, "copies": members.size(), "members": members})
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.extra > b.extra)
	return list


# --- The walk ------------------------------------------------------------------------------


func _walk_node(node: Node, held: Array[Array]) -> void:
	var label := _label(node)
	for property in node.get_property_list():
		if not int(property.type) in [TYPE_OBJECT, TYPE_ARRAY, TYPE_DICTIONARY]:
			continue
		var slot: String = property.name
		if slot.begins_with("draw_pass_") and node is GPUParticles3D:
			if int(slot) > (node as GPUParticles3D).draw_passes:
				continue
		var value: Variant = node.get(slot)
		if slot == "script" or int(property.usage) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			for child in _resources_in(value, slot):
				held.append(["%s.%s" % [label, slot], child[1]])
			continue
		for child in _resources_in(value, slot):
			_draw(child[1], node, slot)
	if node is GeometryInstance3D:
		_look_at_geometry(node as GeometryInstance3D)
	if node.is_class("Terrain3D"):
		_look_at_terrain(node)


## Counts `node` as a user of everything `thing` leads to.
func _draw(thing: Object, node: Node, slot: String) -> void:
	var reached := _closure(thing, slot)
	var in_space := node is Node3D or node is WorldEnvironment
	for key: int in reached.textures:
		var entry := textures[key]
		entry.nodes[node.get_instance_id()] = true
		entry.in_space = entry.in_space or in_space
		if entry.user == "":
			entry.user = _label(node)
	for key: int in reached.meshes:
		meshes[key].nodes[node.get_instance_id()] = true
		if meshes[key].user == "":
			meshes[key].user = _label(node)


## Everything that a resource leads to, met once and remembered.
func _closure(thing: Object, slot: String) -> Dictionary:
	var id := thing.get_instance_id()
	if _closures.has(id):
		return _closures[id]
	var reached := {"textures": {}, "meshes": {}}
	var seen := {id: true}
	var waiting: Array[Array] = [[slot, thing, 0]]
	while not waiting.is_empty():
		var step: Array = waiting.pop_back()
		var here: Object = step[1]
		var material: int = here.get_instance_id() if here is Material else step[2]
		_note(here, step[0], material, DRAWN, "", reached)
		if here is Script or here is PackedScene:
			continue
		for child: Array in _children_of(here):
			var child_id: int = child[1].get_instance_id()
			if not seen.has(child_id):
				seen[child_id] = true
				waiting.append([child[0], child[1], material])
			elif child[1] is Texture:
				_note(child[1], child[0], material, DRAWN, "", reached)
	_closures[id] = reached
	return reached


## Follows what a script or the cache keeps alive.
func _hold(thing: Object, holder: String, reach: String = HELD) -> void:
	var waiting: Array[Array] = [["", thing, 0]]
	while not waiting.is_empty():
		var step: Array = waiting.pop_back()
		var here: Object = step[1]
		if _held_seen.has(here.get_instance_id()):
			continue
		_held_seen[here.get_instance_id()] = true
		var material: int = here.get_instance_id() if here is Material else step[2]
		_note(here, step[0], material, reach, holder, {})
		for child: Array in _children_of(here):
			waiting.append([child[0], child[1], material])


## Writes a texture or a mesh in the lists, or adds a user to one already there.
func _note(
	thing: Object, slot: String, material: int, reach: String, holder: String, reached: Dictionary
) -> void:
	if thing is Texture:
		var texture := thing as Texture
		var key := note_texture(texture.get_rid(), texture.get_class(), reach, holder)
		if key == 0:
			return
		var entry := textures[key]
		if texture.resource_path != "" and not texture.resource_path in entry.paths:
			entry.paths.append(texture.resource_path)
			entry.name = entry.paths[0]
		if slot != "" and entry.slots.size() < 6 and not slot in entry.slots:
			entry.slots.append(slot)
		if material != 0:
			entry.materials[material] = true
		if not reached.is_empty():
			reached.textures[key] = true
	elif thing is Mesh:
		var mesh_key := _note_mesh(thing as Mesh, reach, holder)
		if not reached.is_empty():
			reached.meshes[mesh_key] = true
	elif thing is MultiMesh:
		_note_multimesh(thing as MultiMesh, reach)


## Adds a texture known by its rendering server id. Returns its key, or 0 when the device does
## not have it.
func note_texture(rid: RID, kind: String, reach: String, holder: String) -> int:
	if _rd == null or not rid.is_valid():
		return 0
	var device := RenderingServer.texture_get_rd_texture(rid)
	if not device.is_valid() or not _rd.texture_is_valid(device):
		return 0
	var key := device.get_id()
	if textures.has(key):
		return key
	var form := _rd.texture_get_format(device)
	var format: String = _formats.get(form.format, "?")
	var size := Vector3i(form.width, form.height, form.depth)
	textures[key] = {
		"name": "(%s %s)" % [kind, holder],
		"paths": [],
		"kind": kind,
		"format": format,
		"width": form.width,
		"height": form.height,
		"depth": form.depth,
		"layers": form.array_layers,
		"mips": form.mipmaps,
		"bytes": bytes_of(format, size, form.array_layers, form.mipmaps),
		"reach": reach,
		"holder": holder,
		"user": "",
		"slots": [],
		"materials": {},
		"nodes": {},
		"in_space": false,
		"readable": not kind.ends_with("RD") and kind != "ViewportTexture",
		"rid": rid,
	}
	return key


## The resources that one resource points to: [slot, object] pairs.
func _children_of(thing: Object) -> Array:
	var id := thing.get_instance_id()
	if _children.has(id):
		return _children[id]
	var list: Array = []
	_children[id] = list
	_kept.append(thing)
	if thing is Mesh:
		var mesh := thing as Mesh
		for i in mesh.get_surface_count():
			list.append_array(_resources_in(mesh.surface_get_material(i), "surface material"))
	elif thing is ShaderMaterial:
		list.append_array(_shader_children(thing as ShaderMaterial))
	elif thing is Script:
		list.append_array(_script_children(thing as Script))
	elif not _is_closed(thing):
		var computed := _computed_by(thing.get_script())
		for property in thing.get_property_list():
			if computed.has(property.name):
				continue
			if int(property.type) in [TYPE_OBJECT, TYPE_ARRAY, TYPE_DICTIONARY]:
				var slot: String = property.name
				list.append_array(_resources_in(thing.get(slot), slot))
	if thing.is_class("Terrain3DMaterial") and thing.get("shader_override") != null:
		for uniform: Dictionary in (
			(thing.get("shader_override") as Shader).get_shader_uniform_list()
		):
			var value: Variant = thing.call("get_shader_param", uniform.name)
			list.append_array(_resources_in(value, uniform.name))
	return list


func _shader_children(material: ShaderMaterial) -> Array:
	var list := _resources_in(material.next_pass, "next_pass")
	if material.shader == null:
		return list
	for uniform: Dictionary in material.shader.get_shader_uniform_list():
		var slot: String = uniform.name
		var value: Variant = material.get_shader_parameter(slot)
		if value == null:
			value = material.shader.get_default_texture_parameter(slot)
		list.append_array(_resources_in(value, slot))
	return list


## The variables a script works out when asked. Asking would load what nobody is showing
## (LazyScene), and the lens would count memory that only the lens takes.
func _computed_by(script: Script) -> Dictionary:
	if script == null:
		return {}
	if not _computed.has(script):
		var names := {}
		for method in script.get_script_method_list():
			var of: String = method.name
			if of.begins_with("@") and of.ends_with("_getter"):
				names[of.trim_prefix("@").trim_suffix("_getter")] = true
		_computed[script] = names
	return _computed[script]


## What a script keeps for itself: its constants (preloads) and its static variables.
func _script_children(script: Script) -> Array:
	var list := _resources_in(script.get_script_constant_map(), "const")
	if script is GDScript:
		var finder := RegEx.create_from_string("(?m)^static var (\\w+)")
		for found in finder.search_all((script as GDScript).source_code):
			list.append_array(_resources_in(script.get(found.get_string(1)), found.get_string(1)))
	return list


## The resources inside a value: itself, or the items of arrays and dictionaries.
func _resources_in(value: Variant, slot: String, depth: int = 0) -> Array:
	var list: Array = []
	if depth > 6:
		return list
	if value is Array:
		if value.is_typed() and value.get_typed_builtin() < TYPE_OBJECT:
			return list
		for item: Variant in value:
			if item is Object or item is Array or item is Dictionary:
				list.append_array(_resources_in(item, slot, depth + 1))
	elif value is Dictionary:
		for key: Variant in value:
			for item: Variant in [key, value[key]]:
				if item is Object or item is Array or item is Dictionary:
					list.append_array(_resources_in(item, slot, depth + 1))
	elif is_instance_valid(value) and value is RefCounted and not value is WeakRef:
		list.append([slot, value])
	return list


func _is_closed(thing: Object) -> bool:
	return CLOSED.any(func(name_of: String) -> bool: return thing.is_class(name_of))


# --- Meshes ---------------------------------------------------------------------------------


func _note_mesh(mesh: Mesh, reach: String, holder: String) -> int:
	var key := mesh.get_rid().get_id()
	if meshes.has(key):
		return key
	var entry := _weigh(mesh.get_rid())
	entry.name = mesh.resource_path if mesh.resource_path != "" else mesh.resource_name
	if entry.name == "":
		entry.name = "(%s %s)" % [mesh.get_class(), holder]
	entry.reach = reach
	entry.holder = holder
	entry.user = ""
	entry.nodes = {}
	entry.instances = 0
	entry.shadow = 0
	if mesh is ArrayMesh and (mesh as ArrayMesh).shadow_mesh != null:
		entry.shadow = _weigh((mesh as ArrayMesh).shadow_mesh.get_rid()).bytes
		entry.bytes += entry.shadow
	entry.densities = []
	for i in mesh.get_surface_count():
		entry.densities.append(_uv_per_metre(mesh, i))
	meshes[key] = entry
	return key


## Bytes of the buffers of a mesh, read back from the rendering server.
func _weigh(rid: RID) -> Dictionary:
	var entry := {"vertex": 0, "index": 0, "levels": 0, "shapes": 0, "skin": 0, "vertices": 0}
	var hasher := HashingContext.new()
	hasher.start(HashingContext.HASH_MD5)
	for i in RenderingServer.mesh_get_surface_count(rid):
		var surface := RenderingServer.mesh_get_surface(rid, i)
		var solid: int = surface.vertex_data.size()
		for part: String in ["vertex_data", "attribute_data", "skin_data", "index_data"]:
			var data: PackedByteArray = surface.get(part, PackedByteArray())
			if not data.is_empty():
				hasher.update(data)
		hasher.update(var_to_bytes([surface.format, surface.primitive, surface.aabb]))
		entry.vertex += solid + surface.get("attribute_data", PackedByteArray()).size()
		entry.skin += surface.get("skin_data", PackedByteArray()).size()
		entry.index += surface.get("index_data", PackedByteArray()).size()
		entry.shapes += surface.get("blend_shape_data", PackedByteArray()).size()
		entry.vertices += int(surface.vertex_count)
		for level: Dictionary in surface.get("lods", []):
			entry.levels += level.index_data.size()
	entry.print = hasher.finish().hex_encode()
	entry.bytes = entry.vertex + entry.skin + entry.index + entry.levels + entry.shapes
	return entry


func _note_multimesh(many: MultiMesh, reach: String) -> void:
	var rid := many.get_rid()
	if multimeshes.has(rid.get_id()):
		return
	var count := RenderingServer.multimesh_get_instance_count(rid)
	var floats := 12 + (4 if many.use_colors else 0) + (4 if many.use_custom_data else 0)
	multimeshes[rid.get_id()] = {
		"name": _mesh_name(many.mesh),
		"instances": count,
		"bytes": count * floats * 4,
		"reach": reach,
		"scales": _scales_in(rid, count),
	}


## Smallest and largest scale of the instances of a MultiMesh.
func _scales_in(rid: RID, count: int) -> Vector2:
	var range_of := Vector2(INF, 0.0)
	if count == 0:
		return Vector2.ONE
	var data := RenderingServer.multimesh_get_buffer(rid)
	@warning_ignore("integer_division")
	var stride := data.size() / count
	if stride < 12:
		return Vector2.ONE
	@warning_ignore("integer_division")
	for i in range(0, count, maxi(1, count / SCALE_SAMPLES)):
		var at := i * stride
		var size := _scale_of(
			Basis(
				Vector3(data[at], data[at + 1], data[at + 2]),
				Vector3(data[at + 4], data[at + 5], data[at + 6]),
				Vector3(data[at + 8], data[at + 9], data[at + 10])
			)
		)
		if size > 0.001:
			range_of = Vector2(minf(range_of.x, size), maxf(range_of.y, size))
	return range_of if range_of.y > 0.0 else Vector2.ONE


static func _scale_of(basis: Basis) -> float:
	return pow(absf(basis.determinant()), 1.0 / 3.0)


## UV units covered by one metre of a surface: the square root of UV area over area, on a sample
## of triangles. 0 when the surface has no UV.
func _uv_per_metre(mesh: Mesh, surface: int) -> float:
	if mesh is ArrayMesh:
		if (mesh as ArrayMesh).surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			return 0.0
	var arrays := mesh.surface_get_arrays(surface)
	if arrays.is_empty() or arrays[Mesh.ARRAY_TEX_UV] == null:
		return 0.0
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order := PackedInt32Array()
	if arrays[Mesh.ARRAY_INDEX] != null:
		order = arrays[Mesh.ARRAY_INDEX]
	var corners := order.size() if not order.is_empty() else points.size()
	@warning_ignore("integer_division")
	var triangles := corners / 3
	var area := 0.0
	var uv_area := 0.0
	@warning_ignore("integer_division")
	for i in range(0, triangles, maxi(1, triangles / TRIANGLE_SAMPLES)):
		var a := i * 3
		var b := a + 1
		var c := a + 2
		if not order.is_empty():
			a = order[a]
			b = order[b]
			c = order[c]
		area += (points[b] - points[a]).cross(points[c] - points[a]).length()
		uv_area += absf((uvs[b] - uvs[a]).cross(uvs[c] - uvs[a]))
	return sqrt(uv_area / area) if area > 0.0 else 0.0


# --- Nodes that draw -------------------------------------------------------------------------


## Measures how dense the textures of a node are on its surfaces.
func _look_at_geometry(node: GeometryInstance3D) -> void:
	var mesh: Mesh = null
	var scales := Vector2.ONE * _scale_of(node.global_basis)
	var count := 1
	if node is MeshInstance3D:
		mesh = (node as MeshInstance3D).mesh
	elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
		var many := (node as MultiMeshInstance3D).multimesh
		mesh = many.mesh
		count = multimeshes[many.get_rid().get_id()].instances
		scales *= multimeshes[many.get_rid().get_id()].scales
	if mesh == null:
		return
	var entry := meshes[mesh.get_rid().get_id()]
	entry.instances += count
	if node is MeshInstance3D and (node as MeshInstance3D).skin != null:
		skinned_bytes += int(entry.vertex)
	for i in mesh.get_surface_count():
		var material := node.material_override
		if material == null and node is MeshInstance3D:
			material = (node as MeshInstance3D).get_surface_override_material(i)
		if material == null:
			material = mesh.surface_get_material(i)
		if material != null and scales.x > 0.0:
			_spread(material, entry.densities[i], scales, node)


## Notes on each texture of `material` how many texels it lays on one metre.
func _spread(material: Material, uv_per_metre: float, scales: Vector2, node: Node) -> void:
	var how := "mesh UV, shader scale unknown"
	var base := material as BaseMaterial3D
	if base != null:
		how = "mesh UV"
		var repeat := sqrt(absf(base.uv1_scale.x * base.uv1_scale.y))
		if base.uv1_triplanar:
			how = "triplanar"
			uv_per_metre = 1.0
			if base.uv1_world_triplanar:
				scales = Vector2.ONE
		uv_per_metre *= repeat
	if uv_per_metre <= 0.0:
		return
	for key: int in _closure(material, "material").textures:
		var entry := textures[key]
		var texels := sqrt(float(entry.width) * float(entry.height)) * uv_per_metre
		var low := texels / scales.y
		if low < float(entry.get("texels_low", INF)):
			entry.texels_low = low
			entry.texels_low_on = _label(node)
			entry.texels_how = how
		entry.texels_high = maxf(float(entry.get("texels_high", 0.0)), texels / scales.x)


## The maps and the ground arrays that the terrain builds for itself.
func _look_at_terrain(terrain: Node) -> void:
	var data: Object = terrain.get("data")
	var assets: Object = terrain.get("assets")
	var maps := {
		"terrain heights": data.call("get_height_maps_rid"),
		"terrain control": data.call("get_control_maps_rid"),
		"terrain colours": data.call("get_color_maps_rid"),
		"terrain ground albedo": assets.call("get_albedo_array_rid"),
		"terrain ground normal": assets.call("get_normal_array_rid"),
	}
	for slot: String in maps:
		var key := note_texture(maps[slot], "Texture2DArray", DRAWN, slot)
		if key != 0:
			textures[key].nodes[terrain.get_instance_id()] = true
			textures[key].in_space = true
			textures[key].slots.append(slot)
			textures[key].user = _label(terrain)


# --- Contents ---------------------------------------------------------------------------------


func _picture(entry: Dictionary, layer: int) -> Image:
	if int(entry.layers) > 1:
		return RenderingServer.texture_2d_layer_get(entry.rid, layer)
	return RenderingServer.texture_2d_get(entry.rid)


func _fingerprint(image: Image) -> String:
	var hasher := HashingContext.new()
	hasher.start(HashingContext.HASH_MD5)
	hasher.update(var_to_bytes([image.get_format(), image.get_size()]))
	hasher.update(_first_mip(image))
	return hasher.finish().hex_encode()


func _first_mip(image: Image) -> PackedByteArray:
	var data := image.get_data()
	return data.slice(0, image.get_mipmap_offset(1)) if image.has_mipmaps() else data


## ["exact", "nearly" or "", mean colour]. Exact: every pixel, or every compressed block, equals
## the first one. Nearly: the copy of 64 pixels moves by NEARLY steps at most in every channel;
## not asked of formats with decimals, where a step out of 255 means nothing.
func _flatness(image: Image) -> Array:
	var data := _first_mip(image)
	var format := image.get_format()
	@warning_ignore("integer_division")
	var step := (
		16 if image.is_compressed() else data.size() / (image.get_width() * image.get_height())
	)
	var same := data.slice(step) == data.slice(0, data.size() - step)
	if format >= Image.FORMAT_RF and format <= Image.FORMAT_RGBE9995:
		return ["exact" if same else "", ""]
	var small := _small_copy(image)
	if small == null:
		return ["", ""]
	var bytes := small.get_data()
	var low := [255, 255, 255, 255]
	var high := [0, 0, 0, 0]
	for i in bytes.size():
		low[i & 3] = mini(low[i & 3], bytes[i])
		high[i & 3] = maxi(high[i & 3], bytes[i])
	var widest := 0
	for channel in 4:
		widest = maxi(widest, high[channel] - low[channel])
	var colour := "%s-%s" % [low, high]
	if widest > NEARLY:
		return ["", colour]
	return ["exact" if same else "nearly", colour]


## The smaller copy nearest to GLANCE pixels, as plain RGBA.
func _small_copy(image: Image) -> Image:
	var level := 0
	var side := maxi(image.get_width(), image.get_height())
	while image.has_mipmaps() and side > GLANCE and level < image.get_mipmap_count():
		side >>= 1
		level += 1
	var start := image.get_mipmap_offset(level)
	var last := level >= image.get_mipmap_count()
	var data := image.get_data()
	var end := data.size() if last else image.get_mipmap_offset(level + 1)
	var small := Image.create_from_data(
		maxi(1, image.get_width() >> level),
		maxi(1, image.get_height() >> level),
		false,
		image.get_format(),
		data.slice(start, end)
	)
	if small == null or small.is_empty():
		return null
	if small.is_compressed() and small.decompress() != OK:
		return null
	if small.get_width() > GLANCE or small.get_height() > GLANCE:
		small.resize(GLANCE, GLANCE, Image.INTERPOLATE_TRILINEAR)
	small.convert(Image.FORMAT_RGBA8)
	return small


# --- Names ------------------------------------------------------------------------------------


func _mesh_name(mesh: Mesh) -> String:
	if mesh == null:
		return "(no mesh)"
	return mesh.resource_path if mesh.resource_path != "" else mesh.resource_name


func _label(node: Node) -> String:
	var at := String(node.get_path()) if node.is_inside_tree() else String(node.name)
	return at.right(90)
