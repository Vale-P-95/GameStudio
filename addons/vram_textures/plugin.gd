@tool
extends EditorPlugin
## Compresses the 3D textures as soon as the editor has imported them, on every copy of the
## project, without anyone having to run a script.

var _busy := false


func _enter_tree() -> void:
	var files := EditorInterface.get_resource_filesystem()
	files.resources_reimported.connect(_on_reimported)
	files.filesystem_changed.connect(_compress, CONNECT_DEFERRED)
	_compress.call_deferred()


func _exit_tree() -> void:
	var files := EditorInterface.get_resource_filesystem()
	files.resources_reimported.disconnect(_on_reimported)
	files.filesystem_changed.disconnect(_compress)


func _on_reimported(_paths: PackedStringArray) -> void:
	_compress.call_deferred()


func _compress() -> void:
	var files := EditorInterface.get_resource_filesystem()
	if _busy or files.is_scanning() or not is_inside_tree():
		return
	_busy = true
	var changed := PackedStringArray()
	for root: String in VramTextures.ROOTS:
		changed.append_array(VramTextures.fix_folder(root))
	if not changed.is_empty():
		print("VRAM textures: %d pictures compressed" % changed.size())
		files.reimport_files(changed)
	_busy = false
