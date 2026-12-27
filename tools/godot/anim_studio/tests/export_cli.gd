extends SceneTree
## Uso nei test: godot --headless --path <pannello> -s res://tests/export_cli.gd -- corr.json in.glb out.glb
## Applica le correzioni con il codice del pannello e ricarica il risultato con il lettore glTF di Godot.

const ClipGlb := preload("res://clip_glb.gd")
const Corrections := preload("res://corrections.gd")


func _init() -> void:
	quit(_run())


func _run() -> int:
	var args := OS.get_cmdline_user_args()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var clip := ClipGlb.new()
	var error: String = clip.load_file(args[1])
	if error != "":
		return _fail(error)
	var anim: int = clip.animation_names().find(data.clip)
	var baked: Dictionary = clip.bake(anim)
	var corr := Corrections.new()
	corr.reset(baked.frames, data.clip, args[1].get_file())
	error = corr.from_dict(data)
	if error != "":
		return _fail(error)
	# salvare e rileggere non deve cambiare nulla
	var again := Corrections.new()
	again.reset(baked.frames, data.clip, "")
	again.from_dict(JSON.parse_string(JSON.stringify(corr.to_dict())))
	if again.out_frames() != corr.out_frames() or again.keys != corr.keys:
		return _fail("andata e ritorno del file di correzioni: %s / %s" % [corr.keys, again.keys])
	# modifiche dalla linea del tempo
	var edit := Corrections.new()
	edit.reset(31, "x", "")
	edit.add_key(10)
	edit.add_key(20)
	edit.retime(1, 14)
	if not is_equal_approx(edit.source_of(14), 10.0) or not is_equal_approx(edit.source_of(20), 20.0):
		return _fail("cambio di ritmo")
	edit.move_marker(2, 22)
	if edit.out_frames() != 31 or not is_equal_approx(edit.source_of(22), 22.0):
		return _fail("spostamento del segno: %s" % [edit.keys])
	edit.retime(3, 36)
	if edit.out_frames() != 37:
		return _fail("allungamento della clip")
	error = clip.save_with(args[2], anim, corr.apply(clip, baked))
	if error != "":
		return _fail(error)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(args[2], state) != OK:
		return _fail("Godot non rilegge il GLB esportato")
	var scene := doc.generate_scene(state)
	var players := scene.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty() or not players[0].has_animation(data.clip):
		return _fail("clip assente nel GLB esportato")
	print("GODOT_OK %d %.4f" % [corr.out_frames(), players[0].get_animation(data.clip).length])
	scene.free()
	return 0


func _fail(text: String) -> int:
	printerr("ERRORE: " + text)
	return 1
