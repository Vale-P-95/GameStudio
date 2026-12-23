@tool
extends EditorPlugin
## Compresses the 3D textures after the editor has imported them, on every copy of the
## project, without anyone having to run a script.
##
## The work is done from a timer and in blocks: asking for an import from a signal of the
## importer or from a deferred call crashes the editor.

const BLOCK := 100
## Seconds of calm between two looks.
const PAUSE := 2.0

var _pending := PackedStringArray()


func _enter_tree() -> void:
	var timer := Timer.new()
	timer.wait_time = PAUSE
	timer.autostart = true
	timer.timeout.connect(_compress)
	add_child(timer)


func _compress() -> void:
	var files := EditorInterface.get_resource_filesystem()
	if files.is_scanning():
		return
	if _pending.is_empty():
		for root: String in VramTextures.ROOTS:
			_pending.append_array(VramTextures.fix_folder(root))
		if _pending.is_empty():
			return
		print("VRAM textures: %d pictures to compress" % _pending.size())
	var block := _pending.slice(0, BLOCK)
	_pending = _pending.slice(BLOCK)
	files.reimport_files(block)
