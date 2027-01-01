## Reports the video memory a land takes, for comparison with earlier runs: there is no fixed limit
## (docs/REGOLE.md, 3.12). It loads the land with Wren, as the game does, and keeps the peak.
##
## Usage (needs a graphics card; the figure of software drawing is not the one of a player):
##   godot --path . --resolution 1920x1080 res://tools/godot/verify_vram.tscn -- <land>
## `land` is a folder of src/levels. With --headless it only counts the pictures of the models
## that are still uncompressed, the usual reason a land takes too much.
extends Node

const Pack := preload("res://tools/godot/memory_lens/pack_textures.gd")
const FRAMES := 240
const MB := 1048576.0


func _ready() -> void:
	var problems: Array[String] = []
	var plain := Pack.unpacked()
	if not plain.is_empty():
		problems.append(
			"%d pictures of the models are uncompressed: run import_compresso" % plain.size()
		)
	var args := OS.get_cmdline_user_args()
	if RenderingServer.get_rendering_device() == null:
		print("verify_vram: no graphics card, the peak of the land is not measured")
	elif args.is_empty():
		problems.append("no land given")
	else:
		var peak := await _peak_of(args[0])
		print("verify_vram: %s peaks at %.0f MB" % [args[0], peak])
	for problem in problems:
		print("PROBLEM: %s" % problem)
	print("verify_vram: %s" % ("OK" if problems.is_empty() else "%d problems" % problems.size()))
	get_tree().quit(0 if problems.is_empty() else 1)


func _peak_of(land: String) -> float:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var path := "res://src/levels/%s/%s_world.tscn" % [land, land]
	add_child((load(path) as PackedScene).instantiate())
	var peak := 0.0
	for frame in FRAMES:
		await get_tree().process_frame
		for node in get_tree().root.find_children("*", "PresetScreen", true, false):
			node.queue_free()
		get_tree().paused = false
		peak = maxf(peak, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB)
	return peak
