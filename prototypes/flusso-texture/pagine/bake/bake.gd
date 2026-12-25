# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Makes the test data once: chains, then page files. Run through godot_forward.sh with bake/bake.tscn.

const BakeSource := preload("res://bake/bake_source.gd")
const VtBlockChain := preload("res://vt_block_chain.gd")
const VtLayout := preload("res://vt_layout.gd")
const VtPageFile := preload("res://vt_page_file.gd")
const FOLDER := "/tmp/vt/data/"


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	for spec: Array in [["wall4k", 4096, 2], ["wall16k", 16384, 1]]:
		var path: String = FOLDER + spec[0]
		var start := Time.get_ticks_msec()
		if not FileAccess.file_exists(path + ".bc5"):
			BakeSource.new().run(spec[1], spec[2], path)
			print("%s source: %d ms" % [spec[0], Time.get_ticks_msec() - start])
		for layout: VtLayout in [VtLayout.new(128, 8, 2), VtLayout.new(128, 4, 1)]:
			start = Time.get_ticks_msec()
			var chains := [
				VtBlockChain.from_file(path + ".bc7", spec[1], Image.FORMAT_BPTC_RGBA),
				VtBlockChain.from_file(path + ".bc5", spec[1], Image.FORMAT_RGTC_RG)
			]
			var target := "%s_%d_%d.vtp" % [path, layout.border, layout.mips]
			var pages := VtPageFile.cut(chains, layout, target)
			var bytes := FileAccess.open(target, FileAccess.READ).get_length()
			var took := Time.get_ticks_msec() - start
			print("%s: %d pages, %.0f MiB, %d ms" % [target, pages, bytes / 1048576.0, took])
	get_tree().quit()
