## Says when a land takes more video memory than a 6 GB card has room for. It loads the land with
## Wren, as the game does, and keeps the highest figure the engine reports.
##
## Usage (needs a graphics card; the figure of software drawing is not the one of a player):
##   godot --path . --resolution 1920x1080 res://tools/godot/verify_vram.tscn -- <land>
## `land` is a folder of src/levels. With --headless it only counts the pictures of the models
## that are still uncompressed, the usual reason a land is over the limit.
extends Node

const Pack := preload("res://tools/godot/memory_lens/pack_textures.gd")
## Peak of video memory, in MB, that leaves a margin on a 6 GB card.
const LIMIT_MB := 4500.0
const FRAMES := 240
## Frames given to the far textures to become small.
const REST_FRAMES := 1200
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
		print("verify_vram: %s peaks at %.0f MB (limit %.0f)" % [args[0], peak, LIMIT_MB])
		if peak > LIMIT_MB:
			problems.append("%s is over the limit of video memory" % args[0])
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
	await _print_rest()
	return peak


## The peak is that of the loading. Where the far textures are made small (TextureReach) the land
## then weighs less: this is what the game has while it is played.
func _print_rest() -> void:
	var reach := get_node_or_null("/root/TextureReach") as TextureReach
	if reach == null:
		return
	for frame in REST_FRAMES:
		if reach.state().z == 0:
			break
		await get_tree().process_frame
	var rest := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB
	var weight := reach.weight()
	print("verify_vram: at rest %.0f MB, models read in %d ms" % [rest, reach.read_msec])
	print("verify_vram: far textures take %.0f of %.0f MB" % [weight.x, weight.y])
