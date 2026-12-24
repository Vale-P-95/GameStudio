extends SceneTree
## Camera automatica, cartella risultato, report, trascinamenti veri, immagine singola, confronto A/B.
## godot --headless --path <pannello> -s res://tests/smoke_auto.gd -- --result=cartella --out=cartella_vuota
## La cartella risultato è quella di studio.pipeline (o una con clip, .kp2d.npz, <presa>.frames e report);
## le prove sul clic di un fallimento si saltano se il report non ne ha.

const CameraSolve := preload("res://camera_solve.gd")

var fails := 0
var p: Control


func _init() -> void:
	_run.call_deferred()


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "NO   ") + what)
	fails += 0 if ok else 1


func _frames(n := 3) -> void:
	for i in n:
		await process_frame


func _button(at: Vector2, pressed: bool, button := MOUSE_BUTTON_LEFT) -> void:
	var e := InputEventMouseButton.new()
	e.position = at
	e.global_position = at
	e.button_index = button
	e.pressed = pressed
	e.button_mask = (1 << (button - 1)) if pressed else 0
	root.push_input(e, true)


func _drag(from: Vector2, to: Vector2, button := MOUSE_BUTTON_LEFT, shift := false, steps := 8) -> void:
	_button(from, true, button)
	var last := from
	for i in range(1, steps + 1):
		var e := InputEventMouseMotion.new()
		e.position = from.lerp(to, float(i) / steps)
		e.global_position = e.position
		e.relative = e.position - last
		e.button_mask = 1 << (button - 1)
		e.shift_pressed = shift
		last = e.position
		root.push_input(e, true)
		await process_frame
	_button(to, false, button)
	await _frames()


func _run() -> void:
	root.size = Vector2i(1600, 900)
	p = load("res://main.tscn").instantiate()
	root.add_child(p)
	await _frames(5)

	check(p.clip != null and p.video_count() > 1 and not p.kp2d.is_empty(), "cartella risultato: clip, fotogrammi, punti 2D")
	check(not p.report_rows.is_empty() and not p.hints.is_empty(), "cartella risultato: report e dati di ripresa")
	check(p._ui.view.selected == 1 and p.camera_error >= 0, "camera calcolata da sola")
	var size := Vector2(p.kp2d.size.data[0], p.kp2d.size.data[1])
	check(p.camera_error < 0.05 * size.y, "camera: scarto mediano %.1f px su %d di altezza" % [p.camera_error, size.y])
	check(is_equal_approx(p._ui.fps.value, 30.0) and p._ui.offset.value == 0.0, "fotogrammi della presa: 30 fps, scarto 0")
	var pipeline: bool = not p.sync.is_empty()
	if pipeline:
		check(p.out_dir.ends_with("pannello/correzioni") or p._args.has("out"), "pipeline: correzioni in pannello/correzioni")
		check(p.take_frame(50) == 50, "pipeline: pannello numerato come la clip, niente warp doppio")

	# la camera di Godot deve mettere i punti dove li mette il calcolo
	await _frames()
	var data: Dictionary = p.camera_points()
	p._refresh()
	await _frames()
	data = p.camera_points()
	var view: Dictionary = p.corr.view
	var errors: Array = []
	var box := Vector2(p._viewport.size)
	for i in data.points.size():
		errors.append(p._camera.unproject_position(data.points[i]).distance_to(data.pixels[i] * box.y / size.y))
	errors.sort()
	var drawn: float = errors[errors.size() / 2] * size.y / box.y
	check(absf(drawn - p.camera_error) < 3.0, "Camera3D conferma: %.1f px (riquadro %s)" % [drawn, box])

	# verità nota: camera scelta, punti proiettati, camera ritrovata
	var truth := PackedFloat64Array([-4.2, 1.6, 1.3, deg_to_rad(-80.0), deg_to_rad(-6.0), 38.0])
	var exact := CameraSolve.project(truth, data.points, size)
	var weights := PackedFloat64Array()
	weights.resize(exact.size())
	weights.fill(1.0)
	var found := CameraSolve.solve(data.points, exact, weights, size)
	check(found.position.distance_to(Vector3(truth[0], truth[1], truth[2])) < 0.25 and absf(rad_to_deg(found.yaw) + 80) < 1.0
			and absf(rad_to_deg(found.pitch) + 6) < 1.0 and absf(found.fov - 38) < 2.0 and found.error_px < 1.0,
			"camera nota ritrovata: pos %s imbardata %.1f beccheggio %.1f fov %.1f" % [found.position,
			rad_to_deg(found.yaw), rad_to_deg(found.pitch), found.fov])

	# scarto dal meta della presa e dall'argomento
	var video: PackedStringArray = p._video.duplicate()
	var saved_sync: Dictionary = p.sync
	p.sync = {}
	var raw := PackedStringArray()  # fotogrammi fuori da una cartella .frames, come da un mp4
	DirAccess.make_dir_recursive_absolute(p.out_dir.path_join("grezzi"))
	for i in 2:
		raw.append(p.out_dir.path_join("grezzi/f%05d.jpg" % i))
		DirAccess.copy_absolute(video[i], raw[i])
	p._video = raw
	p.take_meta.merge({"video_offset_s": 0.4167, "source_fps": 24.0}, true)
	p.apply_timing()
	check(is_equal_approx(p._ui.offset.value, 0.417) and p._ui.fps.value == 24.0, "video originale: scarto e fps dal meta")
	p._args["video-offset"] = "0.25"
	p.apply_timing()
	check(is_equal_approx(p._ui.offset.value, 0.25), "--video-offset prevale")
	p._args.erase("video-offset")
	p._video = video
	p.sync = saved_sync
	p.apply_timing()
	if pipeline:  # video originale: ogni fotogramma della clip va al suo secondo di sync.json
		var many := PackedStringArray()
		many.resize(400)
		many.fill(raw[0])
		p._video = many
		p.apply_timing()
		var want := int(round(float(saved_sync.video_seconds[50]) * float(saved_sync.video_fps)))
		p._ui.follow.button_pressed = false
		check(p.video_index(50) == want, "video originale con sync.json: fotogramma %d (atteso %d)" % [p.video_index(50), want])
		p._video = video
		p._video_cache.clear()
		p.apply_timing()

	# report: clic su un fallimento
	var row := -1
	for i in p.report_rows.size():
		if p.report_rows[i].status == "fail" and p.report_rows[i].from > 0:
			row = i
			break
	if row < 0:
		print("--   nessun fallimento nel report: clic sulla riga non provato")
	if row >= 0:
		p._ui.tabs.current_tab = 1
		await _frames()
		var list: ItemList = p._ui.report
		var at: Vector2 = list.get_global_position() + list.get_item_rect(row).get_center()
		_button(at, true)
		_button(at, false)
		await _frames()
		check(p.frame == p.out_of(p.report_rows[row].from), "clic sulla riga: fotogramma %d" % p.frame)

	# trascinamenti veri: linea del tempo
	p.loop_in = -1
	p.loop_out = -1
	p._refresh()
	await _frames()
	var line: Control = p._timeline
	var origin := line.get_global_position()
	var y: float = origin.y + line.ROW_H * 4.5
	await _drag(Vector2(origin.x + line._x(10), y), Vector2(origin.x + line._x(70), y))
	check(p.frame == 70, "trascinare sulla linea del tempo scorre (fotogramma %d)" % p.frame)
	# una posa non scavalca le vicine: la prova usa il vuoto più largo tra le pose chiave
	var at := 0
	var gap := 0
	for i in range(1, p.corr.keys.size()):
		var width: int = p.corr.keys[i][1] - p.corr.keys[i - 1][1]
		if width > gap:
			gap = width
			at = p.corr.keys[i - 1][1] + width / 2 - 3
	check(gap >= 14, "spazio per la prova: %d fotogrammi tra due pose" % gap)
	p.set_frame(at)
	p.add_key()
	var key: int = p.corr.key_at(at)
	var key_y: float = origin.y + line.ROW_H * 1.5
	await _drag(Vector2(origin.x + line._x(at), key_y), Vector2(origin.x + line._x(at + 6), key_y))
	check(p.corr.keys[key][1] == at + 6 and is_equal_approx(p.corr.source_of(at + 6), at),
			"trascinare un rombo ritempora (%d)" % p.corr.keys[key][1])
	await _drag(Vector2(origin.x + line._x(at + 6), key_y), Vector2(origin.x + line._x(at + 2), key_y), MOUSE_BUTTON_LEFT, true)
	check(p.corr.keys[key][1] == at + 2, "Maiusc+trascina sposta il segno (%d)" % p.corr.keys[key][1])
	p.undo()
	p.undo()
	p.set_frame(at + 1)
	p.add_key()
	check(line._key_under(line._x(at + 1)) == p.corr.key_at(at + 1), "rombi sovrapposti: si prende il più vicino")
	p.undo()
	p.undo()
	var last: int = p.corr.keys.size() - 1
	var total: int = p.total_frames()
	await _drag(Vector2(origin.x + line._x(total - 1), key_y), Vector2(origin.x + line._x(total - 6), key_y))
	check(p.total_frames() == total - 5, "ultima posa a sinistra: la clip passa da %d a %d fotogrammi" % [total, p.total_frames()])
	p.undo()
	check(p.total_frames() == total and last > 0, "annulla il trascinamento")

	# orbita, spostamento, rotella
	var centre: Vector2 = p._view_input.get_global_position() + p._view_input.size * 0.5
	var before: Dictionary = p.corr.view.duplicate(true)
	await _drag(centre, centre + Vector2(100, 40))
	check(absf(p.corr.view.azimuth - (before.azimuth - 40.0)) < 0.6 and absf(p.corr.view.elevation - (before.elevation + 12.0)) < 0.6,
			"trascinare col sinistro orbita")
	before = p.corr.view.duplicate(true)
	await _drag(centre, centre + Vector2(60, 0), MOUSE_BUTTON_RIGHT)
	check(p.corr.view.target != before.target and p.corr.view.azimuth == before.azimuth, "trascinare col destro sposta")
	before = p.corr.view.duplicate(true)
	_button(centre, true, MOUSE_BUTTON_WHEEL_UP)
	_button(centre, false, MOUSE_BUTTON_WHEEL_UP)
	await _frames()
	check(p.corr.view.distance < before.distance, "rotella avvicina")
	check(p.corr.view.manual and not p.solve_camera(), "la camera regolata a mano non viene ricalcolata")
	check(p.solve_camera(true) and not p.corr.view.manual, "\"Camera dal video\" la ricalcola")

	# confronto A/B
	p._ui.ab.select(1)
	p._refresh()
	check(p._ui.ab.selected == 0, "senza clip B resta solo A")
	var a_file: String = p.clip.path
	p.load_clip_b(a_file)
	p._ui.view.select(0)
	for mode: int in [1, 2, 3]:
		p._ui.ab.select(mode)
		p.set_frame(40)
		await _frames()
		var a: Node3D = p._chars[0].root
		var b: Node3D = p._chars[1].root
		var meshes := b.find_children("*", "MeshInstance3D", true, false)
		var ghost: bool = meshes[0].material_override != null
		match mode:
			1: check(not a.visible and b.visible and not ghost, "solo B: visibile a colori pieni")
			2: check(a.visible and b.visible and ghost and b.position.x == 0.0, "B fantasma su A")
			3: check(a.visible and b.visible and b.position.x > 1.0, "A e B affiancati")
		if p._args.has("shots"):
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(String(p._args.shots).path_join("ab%d.jpg" % mode), 0.85)
	p._ui.ab.select(0)

	# immagine singola: resta ferma
	var still: String = video[60]
	p.load_video(still)
	p._ui.view.select(1)
	p.set_frame(0)
	var tex: Texture2D = p._video_rect.texture
	p.set_frame(90)
	await _frames()
	check(p.video_count() == 1 and tex != null and p._video_rect.texture == tex and p.video_index(90) == 0, "immagine singola: ferma")
	if p._args.has("shots"):
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(String(p._args.shots).path_join("still.jpg"), 0.85)
	print("FALLITI: %d" % fails)
	quit(1 if fails else 0)
