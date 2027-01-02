## CI: writes down what a scene loads, for tools/ci/scene_memory.py, which works out the video
## memory it takes. No graphics card is needed: the pictures are only named here, because those of
## the CI are shrunk, and their true size is read from the file they come from.
##
## Usage: godot --headless --path . res://tools/ci/scene_memory.tscn -- <scene> <out.json>
extends Node

const MemoryLens := preload("res://tools/godot/memory_lens/memory_lens.gd")
## Frames the scene has to build what it makes by code.
const FRAMES := 10
const PARTS: Array[String] = ["vertex", "index", "levels", "shapes", "skin", "shadow"]


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("scene_memory: a scene and an output file are needed")
		get_tree().quit(2)
		return
	var packed := load(args[0]) as PackedScene
	if packed == null:
		push_error("scene_memory: %s does not load" % args[0])
		get_tree().quit(2)
		return
	add_child(packed.instantiate())
	for i in FRAMES:
		await get_tree().process_frame
	# The worst case counts: every place with the eye in it.
	get_tree().call_group(NearTextures.GROUP, &"fetch_now")
	var lens := MemoryLens.new()
	lens.walk(get_tree().root, self)
	lens.walk_cache()
	var pictures: Array[String] = []
	_find_pictures("res://", pictures)
	pictures.sort()
	var file := FileAccess.open(args[1], FileAccess.WRITE)
	file.store_string(JSON.stringify({"textures": pictures, "meshes": _meshes_by_file(lens)}, "\t"))
	file.close()
	print("scene_memory: %d pictures, %d meshes" % [pictures.size(), lens.meshes.size()])
	get_tree().quit()


## The pictures of res:// that are loaded now.
func _find_pictures(folder: String, found: Array[String]) -> void:
	var dir := DirAccess.open(folder)
	if dir == null or dir.file_exists(".gdignore"):
		return
	for sub in dir.get_directories():
		if not sub.begins_with("."):
			_find_pictures(folder.path_join(sub), found)
	for name_of in dir.get_files():
		if name_of.get_extension() != "import":
			continue
		var path := folder.path_join(name_of.trim_suffix(".import"))
		if ResourceLoader.has_cached(path) and ResourceLoader.get_cached_ref(path) is Texture:
			found.append(path)


## Bytes of the meshes of each model; those made by code go together under "".
func _meshes_by_file(lens: MemoryLens) -> Dictionary:
	var files := {}
	for entry: Dictionary in lens.meshes.values():
		var path: String = entry.name if String(entry.name).begins_with("res://") else ""
		var sums: Dictionary = files.get_or_add(path.get_slice("::", 0), {})
		for part in PARTS:
			sums[part] = int(sums.get(part, 0)) + int(entry[part])
	return files
