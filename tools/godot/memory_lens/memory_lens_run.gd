## Lists what fills the video memory of a whole land, and what in it repeats or is more than the
## surfaces can show (memory_lens.gd). It counts and lists; the choice is of who reads.
##
## Usage: tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/memory_lens/memory_lens_run.tscn -- <land> <out_dir>
## `land` is a folder of src/levels, or the res:// path of any scene, to look at one thing.
## Writes <out_dir>/<land>.json, with every texture and mesh, and prints the summary. It needs a
## graphics device (software Vulkan is enough): with --headless there is nothing to measure.
extends Node

const MemoryLens := preload("res://tools/godot/memory_lens/memory_lens.gd")
const ROWS := 25
const MB := 1048576.0
## The size and screen used to say how near one must stand to see every texel.
const SCREEN_HEIGHT := 1440.0
const FIELD_OF_VIEW := 70.0
## Distance, in metres, under which nobody is expected to look at a surface.
const NEAREST_LOOK := 1.0
## Pixels of the screen the drawing buffers are worked out for.
const SCREEN_PIXELS := 2560.0 * 1440.0
## Formats of the maps that a compressed format could hold.
const PLAIN_FORMATS: Array[String] = ["R8", "B8", "R5", "R16", "R32", "A2", "E5", "B10"]

var _lens := MemoryLens.new()
var _misses := MemoryLens.Misses.new()
var _camera := Camera3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or RenderingServer.get_rendering_device() == null:
		push_error("memory lens: land, output folder and a graphics device are needed")
		get_tree().quit(2)
		return
	DirAccess.make_dir_recursive_absolute(args[1])
	OS.add_logger(_misses)
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	await _frames(5)
	var engine := {"empty_textures": _texture_memory(), "empty_buffers": _buffer_memory()}
	await _open(args[0])
	engine.textures = _texture_memory()
	engine.buffers = _buffer_memory()
	_say("loaded; walking")
	_lens.walk(get_tree().root, self)
	_say("walked %d nodes; looking in the cache" % _lens.nodes_walked)
	_lens.walk_cache()
	_say("looking inside %d textures" % _lens.textures.size())
	_lens.look_inside()
	await _measure_engine(engine)
	var name_of := args[0].get_file().get_basename()
	_report(name_of, args[1], engine)
	OS.kill(OS.get_process_id())


func _say(what: String) -> void:
	print("memory lens [%d s]: %s" % [Time.get_ticks_msec() / 1000, what])


func _texture_memory() -> int:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)


func _buffer_memory() -> int:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)


## Loads the whole land as the game does, without the player, and looks from its first view.
func _open(land: String) -> void:
	var path := land
	if not land.begins_with("res://"):
		path = "res://src/levels/%s/%s_world.tscn" % [land, land]
	var place: Node = load(path).instantiate()
	var world := place as StillmereWorld
	if world == null:
		add_child(place)
		_camera.position = Vector3(0.0, 1.7, 6.0)
		await _frames(10)
		return
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	await _frames(10)
	var ground := world.terrain.material.shader_override
	if ground != null and RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		# Software drawing is unstable with anisotropy on the ground arrays (cost_lens_run.gd).
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	var shots := "res://tools/godot/%s_shots.gd" % land
	if ResourceLoader.exists(shots):
		var view: Array = (load(shots) as GDScript).get_script_constant_map().VIEWS.values()[0]
		_camera.position = view[0]
	_camera.position.y += world.height_at(_camera.position.x, _camera.position.z)
	await _frames(3)
	for ring in world.ground.grass:
		ring.finish()
	await _frames(3)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


## Weighs what the engine makes for itself by taking it away: the shadow maps, and the drawing
## buffers, that follow the number of pixels. Done last, because it changes the view.
func _measure_engine(engine: Dictionary) -> void:
	var viewport := get_viewport()
	await _frames(2)
	var before := _texture_memory()
	RenderingServer.directional_shadow_atlas_set_size(256, true)
	viewport.positional_shadow_atlas_size = 0
	await _frames(3)
	engine.shadows = before - _texture_memory()
	before = _texture_memory()
	var pixels := Vector2(viewport.size) * viewport.scaling_3d_scale
	engine.scaling = [viewport.scaling_3d_mode, viewport.scaling_3d_scale, viewport.msaa_3d]
	viewport.scaling_3d_scale *= 0.5
	await _frames(3)
	var per_pixel := (before - _texture_memory()) / (pixels.x * pixels.y * 0.75)
	engine.bytes_per_pixel = per_pixel
	engine.drawing = int(per_pixel * pixels.x * pixels.y)
	engine.drawing_at_1440p = int(per_pixel * SCREEN_PIXELS)


# --- Report ------------------------------------------------------------------------------------


func _report(name_of: String, out: String, engine: Dictionary) -> void:
	var textures := _sorted(_lens.textures.values())
	var meshes := _sorted(_lens.meshes.values())
	var total := _totals(textures, meshes, engine)
	var waste := {
		"same_pictures": _lens.same_pictures(),
		"same_meshes": _lens.same_meshes(),
		"uncompressed": _uncompressed(textures),
		"without_mipmaps": textures.filter(_lacks_mipmaps),
		"one_colour": textures.filter(func(t: Dictionary) -> bool: return t.flat != ""),
		"finer_than_seen": _finer_than_seen(textures),
	}
	var file := FileAccess.open("%s/%s.json" % [out, name_of], FileAccess.WRITE)
	var all := {"total": total, "textures": textures.map(_plain), "meshes": meshes.map(_plain)}
	all.not_loaded = _misses.paths.keys()
	all.multimeshes = _sorted(_lens.multimeshes.values())
	for kind: String in ["same_pictures", "same_meshes"]:
		all[kind] = waste[kind]
	for kind: String in ["uncompressed", "without_mipmaps", "one_colour", "finer_than_seen"]:
		all[kind] = waste[kind].map(func(t: Dictionary) -> String: return t.name)
	file.store_string(JSON.stringify(all, "\t"))
	file.close()
	print("\n== %s" % name_of)
	for key: String in total:
		print("%-34s %s" % [key, total[key]])
	_print_textures("largest textures", textures)
	_print_meshes(meshes)
	for kind: String in waste:
		if kind.begins_with("same"):
			_print_groups(kind, waste[kind])
		else:
			_print_textures(kind, waste[kind])


func _totals(
	textures: Array[Dictionary], meshes: Array[Dictionary], engine: Dictionary
) -> Dictionary:
	var total := {"nodes": _lens.nodes_walked, "textures": textures.size(), "meshes": meshes.size()}
	total.resources_not_loaded = _misses.paths.size()
	var listed := _sum(textures)
	total.engine_texture_mb = _mb(engine.textures)
	total.listed_texture_mb = _mb(listed)
	for reach: String in [MemoryLens.DRAWN, MemoryLens.HELD, MemoryLens.CACHED]:
		var here := func(entry: Dictionary) -> bool: return entry.reach == reach
		total["texture_%s_mb" % reach] = _mb(_sum(textures.filter(here)))
		total["mesh_%s_mb" % reach] = _mb(_sum(meshes.filter(here)))
	total.shadow_maps_mb = _mb(engine.shadows)
	total.drawing_buffers_mb = _mb(engine.drawing)
	total.unexplained_texture_mb = _mb(
		engine.textures - listed - int(engine.shadows) - int(engine.drawing)
	)
	total.empty_window_texture_mb = _mb(engine.empty_textures)
	total.drawing_buffers_at_1440p_mb = _mb(engine.drawing_at_1440p)
	total.scaling_mode_scale_msaa = str(engine.scaling)
	var mesh_bytes := _sum(meshes)
	var crowd_bytes := _sum(_lens.multimeshes.values())
	total.engine_buffer_mb = _mb(engine.buffers)
	total.listed_mesh_mb = _mb(mesh_bytes)
	for part: String in ["vertex", "index", "levels", "shapes", "skin", "shadow"]:
		total["mesh_%s_mb" % part] = _mb(_sum(meshes, part))
	total.multimesh_mb = _mb(crowd_bytes)
	total.skinned_copies_mb = _mb(_lens.skinned_bytes)
	total.unexplained_buffer_mb = _mb(
		engine.buffers - mesh_bytes - crowd_bytes - _lens.skinned_bytes
	)
	total.empty_window_buffer_mb = _mb(engine.empty_buffers)
	return total


## Textures used in space whose pixels are not in blocks: `saved` is what one byte for each
## pixel, as BC7 has, would leave free.
func _uncompressed(textures: Array[Dictionary]) -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	for entry in textures:
		if entry.in_space and _is_plain(entry.format):
			var depth := MemoryLens.pixel_bytes(entry.format)
			@warning_ignore("integer_division")
			entry.over_one_byte = int(entry.bytes) - int(entry.bytes) / maxi(depth, 1)
			list.append(entry)
	return list


func _is_plain(format: String) -> bool:
	return PLAIN_FORMATS.any(func(start: String) -> bool: return format.begins_with(start))


func _lacks_mipmaps(entry: Dictionary) -> bool:
	return entry.in_space and int(entry.mips) == 1 and maxi(entry.width, entry.height) > 4


## Textures that even on their largest surface have more texels than a 1440p screen has pixels
## from NEAREST_LOOK metres. `halvings` is how many times the side can be halved before that
## stops being true; `over` the bytes above that size.
func _finer_than_seen(textures: Array[Dictionary]) -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	var reach := SCREEN_HEIGHT * 0.5 / tan(deg_to_rad(FIELD_OF_VIEW * 0.5))
	for entry in textures:
		if not entry.has("texels_low"):
			continue
		entry.one_to_one_at = reach / float(entry.texels_low)
		var halvings := int(floorf(log(float(entry.texels_low) * NEAREST_LOOK / reach) / log(2.0)))
		if halvings < 1:
			continue
		entry.halvings = halvings
		entry.over = int(entry.bytes * (1.0 - pow(0.25, halvings)))
		list.append(entry)
	return list


func _print_textures(title: String, list: Array) -> void:
	print("\n-- %s: %d, %s MB" % [title, list.size(), _mb(_sum(list))])
	if title == "finer_than_seen":
		print("   over the size seen from %s m: %s MB" % [NEAREST_LOOK, _mb(_sum(list, "over"))])
	elif title == "uncompressed":
		print("   over one byte for each pixel: %s MB" % _mb(_sum(list, "over_one_byte")))
	for entry: Dictionary in list.slice(0, ROWS):
		var size := "%dx%dx%d m%d" % [entry.width, entry.height, entry.layers, entry.mips]
		print(
			(
				"%7.1f MB %-18s %-22s mat %-4d nodes %-5d %-6s tx/m %s-%s %s %s  %s  <- %s"
				% [
					entry.bytes / MB,
					size,
					String(entry.format).left(22),
					entry.materials.size(),
					entry.nodes.size(),
					entry.reach,
					_short(entry.get("texels_low")),
					_short(entry.get("texels_high")),
					entry.get("flat", ""),
					(
						"halve x%d (%s)" % [entry.halvings, entry.texels_how]
						if entry.has("halvings")
						else ""
					),
					MemoryLens.full_name(entry),
					",".join(entry.slots.slice(0, 3))
				]
			)
		)


func _print_meshes(list: Array[Dictionary]) -> void:
	print("\n-- largest meshes")
	for entry in list.slice(0, ROWS):
		print(
			(
				"%7.1f MB vertices %-8d vb %.1f ib %.1f levels %.1f shadow %.1f nodes %-4d %s %s"
				% [
					entry.bytes / MB,
					entry.vertices,
					entry.vertex / MB,
					entry.index / MB,
					entry.levels / MB,
					entry.shadow / MB,
					entry.nodes.size(),
					entry.reach,
					MemoryLens.full_name(entry)
				]
			)
		)


func _print_groups(title: String, groups: Array) -> void:
	print("\n-- %s: %d groups, %s MB in the copies" % [title, groups.size(), _sum_mb(groups)])
	for group: Dictionary in groups.slice(0, ROWS):
		var names: Array[String] = []
		for member: Array in group.members:
			if not member[0] in names:
				names.append(member[0])
		print(
			(
				"%7.1f MB x%d  %s"
				% [group.extra / MB, group.copies, " | ".join(PackedStringArray(names.slice(0, 4)))]
			)
		)


func _sorted(list: Array) -> Array[Dictionary]:
	var sorted: Array[Dictionary] = []
	sorted.assign(list)
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.bytes > b.bytes)
	return sorted


func _sum(list: Array, key: String = "bytes") -> int:
	var total := 0
	for entry: Dictionary in list:
		total += int(entry.get(key, 0))
	return total


func _sum_mb(groups: Array) -> String:
	return _mb(_sum(groups, "extra"))


func _mb(bytes: int) -> String:
	return "%.1f" % (bytes / MB)


func _short(value: Variant) -> String:
	return "?" if value == null else str(roundi(value))


## An entry as it goes in the file: users as counts, no ids.
func _plain(entry: Dictionary) -> Dictionary:
	var copy := entry.duplicate()
	copy.erase("rid")
	copy.nodes = entry.nodes.size()
	if entry.has("materials"):
		copy.materials = entry.materials.size()
	return copy
