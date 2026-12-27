extends SceneTree
## Prova i comandi del pannello senza finestra:
## godot --headless --path <pannello> -s res://tests/smoke_ui.gd -- --video=cartella --clip=clip.glb --out=cartella_vuota

var fails := 0


func _init() -> void:
	_run.call_deferred()


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "NO   ") + what)
	fails += 0 if ok else 1


func _run() -> void:
	var p: Control = load("res://main.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	check(p.clip != null and p.video_count() > 0, "clip e video caricati")
	var total: int = p.total_frames()
	p.set_frame(40)
	p.add_key()
	check(p.corr.key_at(40) == 1, "aggiunge una posa")
	p._snapshot()
	p._on_key_drag(1, 46, false)
	check(p.corr.key_at(46) == 1 and is_equal_approx(p.corr.source_of(46), 40.0), "trascina: cambia il ritmo")
	p.undo()
	check(p.corr.key_at(40) == 1, "annulla")
	p.redo()
	check(p.corr.key_at(46) == 1, "ripeti")
	p._select_bone("DEF-upper_arm.L")
	check(p.selected_bones().size() == 1, "seleziona un osso")
	var sk: Skeleton3D = p._chars[0].skeleton
	var bone: int = p._ui.bones.get_selected_items()[0]
	var before := sk.get_bone_pose_rotation(bone)
	p._ui.x.value = 30.0
	var turned := rad_to_deg(before.angle_to(sk.get_bone_pose_rotation(bone)))
	check(absf(turned - 30.0) < 0.5 and p.corr.offsets.size() == 1, "cursore: ruota l'osso di %.1f gradi" % turned)
	var was: bool = p.contact_at("foot_l", p.corr.source_of(p.frame))
	p.toggle_contact("foot_l")
	check(p.contact_at("foot_l", p.corr.source_of(p.frame)) != was, "segna un contatto")
	p.mark_hidden(true)
	check(p.hidden_at(p._glb_name(p.selected_bone()), p.corr.source_of(p.frame)), "segna una parte nascosta")
	p._ui.view.select(1)
	p._on_view(1)
	p._pick(p._camera.unproject_position(p._joint(sk, sk.find_bone("DEF-head"))), false)
	check(p.selected_bone().contains("head"), "clic sul 3D seleziona la testa (%s)" % p.selected_bone())
	p.set_frame(0)
	p.toggle_play()
	await create_timer(0.5).timeout
	p.toggle_play()
	check(p.frame > 0, "riproduzione (fotogramma %d)" % p.frame)
	p.export_glb()
	var out: String = p.out_dir
	var stem: String = p.corr.source_file.get_basename()
	check(FileAccess.file_exists(p.corrections_path()), "salva le correzioni")
	check(FileAccess.file_exists(out.path_join(stem + "_corretta.glb")), "esporta il GLB")
	p._set_out_dir(p._repo.path_join("assets/art"))
	check(p.out_dir == out, "rifiuta di scrivere in assets/")
	p._set_anim(p._anim)
	check(p.corr.key_at(46) == 1 and p.corr.offsets.size() == 1 and p.total_frames() == total, "riapre le correzioni salvate")
	print("FALLITI: %d" % fails)
	quit(1 if fails else 0)
