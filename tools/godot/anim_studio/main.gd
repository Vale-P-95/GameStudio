extends Control
## Pannello di revisione e correzione delle animazioni (vedi README.md).
## Argomenti dopo "--": --video= --clip= --anim= --clip-b= --anim-b= --char= --out= --hints=
## --frame= --view=video --offset= --overlay= --bone= --demo --shot=file.jpg

const ClipGlb := preload("res://clip_glb.gd")
const Corrections := preload("res://corrections.gd")
const Timeline := preload("res://timeline.gd")
const DEFAULT_CHAR := "assets/art/3d/characters/wren/char_wren_v01.glb"

var corr := Corrections.new()
var clip: RefCounted
var baked: Dictionary = {}
var shown: Dictionary = {}  ## clip A corretta
var clip_b: RefCounted
var baked_b: Dictionary = {}
var hints: Dictionary = {}
var frame := 0
var loop_in := -1
var loop_out := -1
var out_dir := ""

var _anim := 0
var _video: PackedStringArray = []
var _video_cache := {}
var _video_tex: Texture2D
var _play := false
var _clock := 0.0
var _undo: Array = []
var _redo: Array = []
var _args := {}
var _repo := ""
var _refreshing := false
var _bones: PackedStringArray = []
var _cam_free := {"azimuth": -55.0, "elevation": 10.0, "distance": 4.2, "fov": 35.0, "target": [0.0, 0.95, 0.0]}

var _viewport: SubViewport
var _view_box: AspectRatioContainer
var _view_input: SubViewportContainer
var _camera: Camera3D
var _chars: Array = []  ## [{root, skeleton}] A e B
var _ghost: StandardMaterial3D
var _lines: ImmediateMesh
var _video_rect: TextureRect
var _overlay_rect: TextureRect
var _timeline: Control
var _status: Label
var _info: Label
var _ui := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var p := a.trim_prefix("--").split("=", true, 1)
		_args[p[0]] = p[1] if p.size() > 1 else "1"
	_repo = ProjectSettings.globalize_path("res://").path_join("../../..").simplify_path()
	corr.reset(2, "", "")
	_build_ui()
	_build_world()
	_load_character(_args.get("char", _repo.path_join(DEFAULT_CHAR)))
	out_dir = _args.get("out", "")
	if _args.has("video"):
		load_video(_args.video)
	if _args.has("clip"):
		load_clip(_args.clip, _args.get("anim", ""))
	if _args.has("clip-b"):
		load_clip_b(_args["clip-b"], _args.get("anim-b", ""))
	if _args.has("hints"):
		load_hints(_args.hints)
	_apply_args()


func _apply_args() -> void:
	if _args.has("offset"):
		_ui.offset.value = float(_args.offset)
	if _args.has("video-fps"):
		_ui.fps.value = float(_args["video-fps"])
	if _args.has("demo") and clip != null:
		_demo()
	if _args.has("view"):
		_ui.view.select(1 if _args.view == "video" else 0)
		_on_view(_ui.view.selected)
	if _args.has("overlay"):
		_ui.overlay.button_pressed = true
		_ui.alpha.value = float(_args.overlay)
	if _args.has("bone"):
		_select_bone(_args.bone)
	if _args.has("frame"):
		set_frame(int(_args.frame))
	_refresh()
	if _args.has("shot"):
		for i in 20:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(_args.shot, 0.9)
		print("SHOT ", _args.shot)
		get_tree().quit()


func _demo() -> void:
	var mid := int(total_frames() * 0.4)
	for f in [mid - 20, mid, mid + 20]:
		corr.add_key(f)
	corr.retime(corr.key_at(mid + 20), mid + 26)
	_select_bone("DEF-upper_arm.L")
	corr.set_offset("DEF-upper_arm.L", corr.source_of(mid), Quaternion(Vector3.RIGHT, 0.4), 8, _parent_rest("DEF-upper_arm.L"))
	corr.mark(corr.contacts, "limb", "foot_l", 10, 24, true)
	corr.mark(corr.contacts, "limb", "foot_r", 70, 90, true)
	corr.mark(corr.hidden, "bone", "DEF-upper_arm.L", 30, 60, true)
	corr.mark(corr.hidden, "bone", "DEF-forearm.L", 30, 60, true)
	frame = mid
	_changed()


# ---- costruzione dell'interfaccia --------------------------------------------------------------

func _button(parent: Node, text: String, action: Callable, tip := "") -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(action)
	parent.add_child(b)
	return b


func _label(parent: Node, text: String) -> Label:
	var l := Label.new()
	l.text = text
	parent.add_child(l)
	return l


func _option(parent: Node, items: Array, action: Callable) -> OptionButton:
	var o := OptionButton.new()
	for i: String in items:
		o.add_item(i)
	o.focus_mode = Control.FOCUS_NONE
	o.item_selected.connect(action)
	parent.add_child(o)
	return o


func _spin(parent: Node, low: float, high: float, step: float, value: float, action: Callable) -> SpinBox:
	var s := SpinBox.new()
	s.min_value = low
	s.max_value = high
	s.step = step
	s.value = value
	s.value_changed.connect(action)
	parent.add_child(s)
	return s


func _build_ui() -> void:
	var t := Theme.new()
	t.default_font_size = 13
	theme = t
	var root := VBoxContainer.new()
	add_child(root)
	root.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 6)

	var top := HFlowContainer.new()
	root.add_child(top)
	_button(top, "Video (cartella)…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_DIR, [], load_video))
	_button(top, "Immagine / mp4…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_FILE, ["*.jpg,*.jpeg,*.png,*.webp,*.mp4;Immagini e video"], load_video))
	_button(top, "Personaggio…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_FILE, ["*.glb;GLB"], _load_character))
	_button(top, "Clip A…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_FILE, ["*.glb;GLB"], load_clip))
	_ui.anim = _option(top, [], func(i: int) -> void: _set_anim(i))
	_button(top, "Clip B…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_FILE, ["*.glb;GLB"], load_clip_b))
	_ui.anim_b = _option(top, [], func(i: int) -> void: _set_anim_b(i))
	_ui.ab = _option(top, ["solo A", "solo B", "B fantasma su A", "A e B affiancati"], func(_i: int) -> void: _refresh())
	_button(top, "Dati di ripresa…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_FILE, ["*.hints.json;Suggerimenti"], load_hints),
			"File .hints.json creato da apply_corrections.py --hints: pose chiave, contatti, parti non viste")

	var middle := HBoxContainer.new()
	middle.size_flags_vertical = SIZE_EXPAND_FILL
	root.add_child(middle)

	var left := VBoxContainer.new()
	left.size_flags_horizontal = SIZE_EXPAND_FILL
	middle.add_child(left)
	var vbar := HBoxContainer.new()
	left.add_child(vbar)
	_label(vbar, "Sorgente   fps")
	_ui.fps = _spin(vbar, 1, 120, 0.001, 24, func(_v: float) -> void: _refresh())
	_label(vbar, "scarto (s)")
	_ui.offset = _spin(vbar, -30, 30, 0.001, 0, func(_v: float) -> void: _refresh())
	_ui.follow = CheckBox.new()
	_ui.follow.text = "ritmo originale"
	_ui.follow.tooltip_text = "Il video segue la posa sorgente invece del tempo della clip corretta"
	_ui.follow.toggled.connect(func(_v: bool) -> void: _refresh())
	vbar.add_child(_ui.follow)
	_video_rect = TextureRect.new()
	_video_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_video_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_video_rect.size_flags_vertical = SIZE_EXPAND_FILL
	left.add_child(_video_rect)

	var right := VBoxContainer.new()
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	middle.add_child(right)
	var cbar := HBoxContainer.new()
	right.add_child(cbar)
	_ui.view = _option(cbar, ["Camera libera", "Come il video", "Lato", "Davanti", "Dietro", "Alto"], _on_view)
	_ui.skeleton = CheckBox.new()
	_ui.skeleton.text = "scheletro"
	_ui.skeleton.button_pressed = true
	_ui.skeleton.toggled.connect(func(_v: bool) -> void: _refresh())
	cbar.add_child(_ui.skeleton)
	_ui.overlay = CheckBox.new()
	_ui.overlay.text = "video sopra il 3D"
	_ui.overlay.toggled.connect(func(_v: bool) -> void: _refresh())
	cbar.add_child(_ui.overlay)
	_ui.alpha = HSlider.new()
	_ui.alpha.max_value = 1.0
	_ui.alpha.step = 0.01
	_ui.alpha.value = 0.4
	_ui.alpha.custom_minimum_size = Vector2(90, 0)
	_ui.alpha.size_flags_vertical = SIZE_SHRINK_CENTER
	_ui.alpha.value_changed.connect(func(_v: float) -> void: _refresh())
	cbar.add_child(_ui.alpha)
	_view_box = AspectRatioContainer.new()
	_view_box.size_flags_vertical = SIZE_EXPAND_FILL
	right.add_child(_view_box)
	var holder := Control.new()
	_view_box.add_child(holder)
	_view_input = SubViewportContainer.new()
	_view_input.stretch = true
	holder.add_child(_view_input)
	_view_input.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_view_input.gui_input.connect(_on_view_input)
	_viewport = SubViewport.new()
	_viewport.msaa_3d = Viewport.MSAA_2X
	_view_input.add_child(_viewport)
	_overlay_rect = TextureRect.new()
	_overlay_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_overlay_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_overlay_rect.mouse_filter = MOUSE_FILTER_IGNORE
	holder.add_child(_overlay_rect)
	_overlay_rect.set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	_build_side(middle)

	var transport := HBoxContainer.new()
	root.add_child(transport)
	_button(transport, "|<", func() -> void: set_frame(range_start()))
	_button(transport, "< 1", func() -> void: set_frame(frame - 1), "Freccia sinistra")
	_ui.play = _button(transport, "Riproduci", toggle_play, "Spazio")
	_button(transport, "1 >", func() -> void: set_frame(frame + 1), "Freccia destra")
	_button(transport, ">|", func() -> void: set_frame(range_end()))
	_ui.speed = _option(transport, ["0,1×", "0,25×", "0,5×", "1×"], func(_i: int) -> void: pass)
	_ui.speed.select(3)
	_ui.loop = CheckBox.new()
	_ui.loop.text = "ripeti"
	_ui.loop.button_pressed = true
	transport.add_child(_ui.loop)
	_button(transport, "Inizio [I]", func() -> void: _set_range(true))
	_button(transport, "Fine [O]", func() -> void: _set_range(false))
	_button(transport, "Tutto", func() -> void:
		loop_in = -1
		loop_out = -1
		_refresh())
	_info = _label(transport, "")
	_info.size_flags_horizontal = SIZE_EXPAND_FILL
	_button(transport, "Annulla", undo, "Ctrl+Z")
	_button(transport, "Ripeti", redo, "Ctrl+Y")
	_button(transport, "Cartella…", func() -> void: _dialog(FileDialog.FILE_MODE_OPEN_DIR, [], _set_out_dir), "Dove salvare correzioni ed esportazioni")
	_button(transport, "Salva correzioni", save_corrections, "Ctrl+S")
	_button(transport, "Esporta GLB", export_glb)

	_timeline = Timeline.new()
	_timeline.panel = self
	root.add_child(_timeline)
	_timeline.scrubbed.connect(set_frame)
	_timeline.key_drag_started.connect(func(_i: int) -> void: _snapshot())
	_timeline.key_dragged.connect(_on_key_drag)
	_timeline.key_drag_ended.connect(_changed)
	_status = _label(root, "Spazio riproduce, frecce un fotogramma, K nuova posa, Canc elimina; trascina un rombo per cambiare il ritmo (Maiusc: sposta solo il segno).")
	_status.clip_text = true


func _build_side(parent: Node) -> void:
	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(270, 0)
	parent.add_child(side)
	_label(side, "Pose chiave")
	var keys := HBoxContainer.new()
	side.add_child(keys)
	_button(keys, "Aggiungi [K]", add_key)
	_button(keys, "Elimina [Canc]", delete_key)
	_button(keys, "<<", func() -> void: _jump_key(-1), "Posa precedente")
	_button(keys, ">>", func() -> void: _jump_key(1), "Posa successiva")
	_label(side, "Contatti (fotogramma o intervallo I-O)")
	var contacts := GridContainer.new()
	contacts.columns = 4
	side.add_child(contacts)
	var limb_names := ["Piede sx", "Piede dx", "Mano sx", "Mano dx"]
	for i in 4:
		var limb: String = Corrections.LIMBS[i]
		_ui[limb] = _button(contacts, limb_names[i], func() -> void: toggle_contact(limb))
		_ui[limb].toggle_mode = true
	_label(side, "Ossa (clic sul 3D; Ctrl per più ossa)")
	_ui.bones = ItemList.new()
	_ui.bones.select_mode = ItemList.SELECT_MULTI
	_ui.bones.size_flags_vertical = SIZE_EXPAND_FILL
	_ui.bones.multi_selected.connect(func(_i: int, _s: bool) -> void: _refresh())
	side.add_child(_ui.bones)
	var hide := HBoxContainer.new()
	side.add_child(hide)
	_button(hide, "Segna nascosto/inventato", func() -> void: mark_hidden(true))
	_button(hide, "Segna visto", func() -> void: mark_hidden(false))
	_label(side, "Rotazione alla posa (assi del genitore, gradi)")
	for axis: String in ["x", "y", "z"]:
		var row := HBoxContainer.new()
		side.add_child(row)
		_label(row, axis.to_upper())
		var s := HSlider.new()
		s.min_value = -90
		s.max_value = 90
		s.step = 0.5
		s.size_flags_horizontal = SIZE_EXPAND_FILL
		s.size_flags_vertical = SIZE_SHRINK_CENTER
		s.drag_started.connect(_snapshot)
		s.value_changed.connect(_on_slider)
		row.add_child(s)
		_ui[axis] = s
		_ui[axis + "_value"] = _label(row, "0")
		_ui[axis + "_value"].custom_minimum_size = Vector2(40, 0)
	var fall := HBoxContainer.new()
	side.add_child(fall)
	_label(fall, "Sfumatura (fotogrammi)")
	_ui.falloff = _spin(fall, 0, 60, 1, 6, _on_slider)
	_button(fall, "Azzera", func() -> void:
		_snapshot()
		for bone in selected_bones():
			corr.set_offset(bone, _pose_source(), Quaternion.IDENTITY, 0, Quaternion.IDENTITY)
		_changed())


func _dialog(mode: FileDialog.FileMode, filters: Array, action: Callable) -> void:
	var d := FileDialog.new()
	d.file_mode = mode
	d.access = FileDialog.ACCESS_FILESYSTEM
	d.filters = PackedStringArray(filters)
	d.use_native_dialog = true
	d.file_selected.connect(action)
	d.dir_selected.connect(action)
	add_child(d)
	d.popup_centered(Vector2i(900, 600))


func say(text: String) -> void:
	_status.text = text
	print(text)


# ---- mondo 3D -----------------------------------------------------------------------------------

func _build_world() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.22, 0.23, 0.26)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.77, 0.82)
	env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new()
	we.environment = env
	_viewport.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, -35, 0)
	_viewport.add_child(sun)
	var grid := ImmediateMesh.new()
	var flat := StandardMaterial3D.new()
	flat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flat.vertex_color_use_as_albedo = true
	grid.surface_begin(Mesh.PRIMITIVE_LINES, flat)
	for i in range(-10, 11):  # quadri di un metro
		grid.surface_set_color(Color(0.55, 0.57, 0.6) if i == 0 else Color(0.36, 0.38, 0.42))
		for v: Vector3 in [Vector3(i, 0, -10), Vector3(i, 0, 10), Vector3(-10, 0, i), Vector3(10, 0, i)]:
			grid.surface_add_vertex(v)
	grid.surface_end()
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = grid
	_viewport.add_child(floor_mesh)
	_lines = ImmediateMesh.new()
	var lines := MeshInstance3D.new()
	lines.mesh = _lines
	_viewport.add_child(lines)
	_camera = Camera3D.new()
	_viewport.add_child(_camera)


func _load_character(file: String) -> void:
	for c: Dictionary in _chars:
		c.root.queue_free()
	_chars = []
	for i in 2:
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if doc.append_from_file(file, state) != OK:
			say("Personaggio non caricato: %s" % file)
			return
		var scene: Node = doc.generate_scene(state)
		var found := scene.find_children("*", "Skeleton3D", true, false)
		if found.is_empty():
			say("Il personaggio non ha uno scheletro: %s" % file)
			scene.free()
			return
		for p in scene.find_children("*", "AnimationPlayer", true, false):
			p.free()
		_viewport.add_child(scene)
		if i == 1:
			var ghost := StandardMaterial3D.new()
			ghost.albedo_color = Color(0.3, 0.6, 1.0, 0.4)
			ghost.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
			_ghost = ghost
		_chars.append({"root": scene, "skeleton": found[0], "targets": {}})
	var sk: Skeleton3D = _chars[0].skeleton
	_bones.clear()
	_ui.bones.clear()
	for i in sk.get_bone_count():
		_bones.append(sk.get_bone_name(i))
		_ui.bones.add_item(_bones[i])
	_refresh()


## Osso o nodo del personaggio che corrisponde a un nodo della clip.
func _target(who: int, name: String) -> Variant:
	var c: Dictionary = _chars[who]
	if not c.targets.has(name):
		var sk: Skeleton3D = c.skeleton
		var bone := sk.find_bone(name)
		if bone < 0:
			bone = sk.find_bone(name.replace(".", "_"))
		c.targets[name] = bone if bone >= 0 else c.root.find_child(name.replace(".", "_"), true, false)
	return c.targets[name]


func _pose(who: int, source: RefCounted, data: Dictionary, f: int) -> void:
	var c: Dictionary = _chars[who]
	var sk: Skeleton3D = c.skeleton
	sk.reset_bone_poses()
	if data.is_empty():
		return
	f = clampi(f, 0, int(data.frames) - 1)
	for node: int in data.tracks:
		var target: Variant = _target(who, source.names[node])
		if target == null:
			continue
		var t: Dictionary = data.tracks[node]
		if target is int:
			if t.has("r"):
				sk.set_bone_pose_rotation(target, t.r[f])
			if t.has("t"):
				sk.set_bone_pose_position(target, t.t[f])
		elif target is Node3D:
			if t.has("r"):
				target.quaternion = t.r[f]
			if t.has("t"):
				target.position = t.t[f]


# ---- caricamenti --------------------------------------------------------------------------------

func load_video(path: String) -> void:
	_video.clear()
	_video_cache.clear()
	if path.get_extension().to_lower() == "mp4":
		var into := ProjectSettings.globalize_path("user://fotogrammi").path_join(path.get_file().get_basename())
		DirAccess.make_dir_recursive_absolute(into)
		if OS.execute("ffmpeg", ["-v", "error", "-y", "-i", path, "-q:v", "3", "-start_number", "0", into.path_join("f%05d.jpg")]) != 0:
			say("Serve ffmpeg nel PATH per aprire un mp4: estrai i fotogrammi e apri la cartella (vedi README).")
			return
		path = into
	if DirAccess.dir_exists_absolute(path):
		for f in DirAccess.get_files_at(path):
			if f.get_extension().to_lower() in ["jpg", "jpeg", "png"]:
				_video.append(path.path_join(f))
		_video.sort()
	elif FileAccess.file_exists(path):
		_video.append(path)
	say("Sorgente: %d fotogrammi da %s" % [_video.size(), path])
	_refresh()


func load_clip(path: String, anim := "") -> void:
	var c := ClipGlb.new()
	var error: String = c.load_file(path)
	if error != "":
		say(error)
		return
	clip = c
	hints = {}
	var list: PackedStringArray = c.animation_names()
	_ui.anim.clear()
	var best := 0
	var longest := 0.0
	for i in list.size():
		_ui.anim.add_item(list[i])
		var length := 0.0
		for s: Dictionary in c.json.animations[i].samplers:
			length = maxf(length, c.json.accessors[int(s.input)].max[0])
		if anim == list[i] or (anim == "" and length > longest):
			best = i
			longest = INF if anim == list[i] else length
	if out_dir == "":
		var dir := path.get_base_dir()
		out_dir = ProjectSettings.globalize_path("user://esportazioni") if in_assets(dir) else dir
	_ui.anim.select(best)
	_set_anim(best)


func _set_anim(i: int) -> void:
	_anim = i
	baked = clip.bake(i)
	corr.reset(baked.frames, clip.animation_names()[i], clip.path.get_file())
	_undo.clear()
	_redo.clear()
	loop_in = -1
	loop_out = -1
	frame = 0
	var saved := corrections_path()
	if FileAccess.file_exists(saved):
		var error := corr.from_dict(JSON.parse_string(FileAccess.get_file_as_string(saved)))
		say(error if error != "" else "Correzioni riprese da %s" % saved)
	_auto_view()
	_changed()


func load_clip_b(path: String, anim := "") -> void:
	var c := ClipGlb.new()
	var error: String = c.load_file(path)
	if error != "":
		say(error)
		return
	clip_b = c
	_ui.anim_b.clear()
	var list: PackedStringArray = c.animation_names()
	for n in list:
		_ui.anim_b.add_item(n)
	var i := maxi(list.find(anim if anim != "" else corr.clip_name), 0)
	_ui.anim_b.select(i)
	_set_anim_b(i)
	if _ui.ab.selected == 0:
		_ui.ab.select(2)
	_refresh()


func _set_anim_b(i: int) -> void:
	baked_b = clip_b.bake(i)
	_refresh()


func load_hints(path: String) -> void:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or not d.has("hidden"):
		say("File di suggerimenti non valido: %s" % path)
		return
	hints = d
	_snapshot()
	for k: float in d.keyposes:
		if k < total_frames():
			corr.add_key(int(k))
	say("Dati di ripresa: %d fotogrammi (clip: %d)%s" % [d.frames, corr.frames,
			"" if int(d.frames) == corr.frames else " - ATTENZIONE: numeri diversi, contatti e parti non viste possono essere sfasati"])
	_changed()


# ---- stato --------------------------------------------------------------------------------------

func total_frames() -> int:
	var total: int = corr.out_frames()
	if not baked_b.is_empty() and _ui.ab.selected != 0:
		total = maxi(total, baked_b.frames)
	return maxi(total, 2)


func range_start() -> int:
	return maxi(loop_in, 0)


func range_end() -> int:
	return total_frames() - 1 if loop_out < 0 else mini(loop_out, total_frames() - 1)


func _set_range(start: bool) -> void:
	if start:
		loop_in = frame
		if loop_out >= 0 and loop_out < frame:
			loop_out = -1
	else:
		loop_out = frame
		if loop_in > frame:
			loop_in = -1
	_refresh()


func video_count() -> int:
	return _video.size()


func video_index(f: int) -> int:
	if _video.size() <= 1:
		return 0
	var at: float = corr.source_of(f) if _ui.follow.button_pressed else float(f)
	return clampi(int(round((at / 30.0 + _ui.offset.value) * _ui.fps.value)), 0, _video.size() - 1)


func contact_at(limb: String, src: float) -> bool:
	return corr.marked(corr.contacts, "limb", limb, src, corr.marked(hints.get("contacts", []), "limb", limb, src, false))


func hidden_at(bone: String, src: float) -> bool:
	return corr.marked(corr.hidden, "bone", bone, src, corr.marked(hints.get("hidden", []), "bone", bone, src, false))


func selected_bones() -> Array:
	return Array(_ui.bones.get_selected_items()).map(func(i: int) -> String: return _bones[i])


func selected_bone() -> String:
	var s := selected_bones()
	return "" if s.is_empty() else s[0]


func _select_bone(name: String, add := false) -> void:
	var i := _bones.find(name)
	if i < 0:
		i = _bones.find(name.replace(".", "_"))
	if i < 0:
		return
	if not add:
		_ui.bones.deselect_all()
	_ui.bones.select(i, false)
	_ui.bones.ensure_current_is_visible()
	_refresh()


## Nome dell'osso come è scritto nel GLB della clip.
func _glb_name(bone: String) -> String:
	if clip != null and clip.names.find(bone) >= 0:
		return bone
	for n: String in (clip.names if clip != null else PackedStringArray()):
		if n.replace(".", "_") == bone:
			return n
	return bone


func _parent_rest(bone: String) -> Quaternion:
	var node: int = clip.names.find(_glb_name(bone))
	return Quaternion.IDENTITY if node < 0 or clip.parents[node] < 0 else clip.world_rest(clip.parents[node])


## Fotogramma sorgente della posa al cursore.
func _pose_source() -> float:
	var i := corr.key_at(frame)
	return corr.keys[i][0] if i >= 0 else snappedf(corr.source_of(frame), 0.001)


func set_frame(f: int) -> void:
	frame = clampi(f, 0, total_frames() - 1)
	_refresh()


func toggle_play() -> void:
	_play = not _play
	_clock = float(frame)
	_ui.play.text = "Pausa" if _play else "Riproduci"


func _process(delta: float) -> void:
	if not _play:
		return
	_clock += delta * 30.0 * [0.1, 0.25, 0.5, 1.0][_ui.speed.selected]
	if _clock > range_end() + 1:
		if _ui.loop.button_pressed:
			_clock = range_start()
		else:
			_clock = range_end()
			toggle_play()
	set_frame(int(_clock))


# ---- modifiche ----------------------------------------------------------------------------------

func _snapshot() -> void:
	_undo.append(JSON.stringify(corr.to_dict()))
	if _undo.size() > 100:
		_undo.pop_front()
	_redo.clear()


func _restore(from: Array, to: Array) -> void:
	if from.is_empty():
		return
	to.append(JSON.stringify(corr.to_dict()))
	corr.from_dict(JSON.parse_string(from.pop_back()))
	_changed()


func undo() -> void:
	_restore(_undo, _redo)


func redo() -> void:
	_restore(_redo, _undo)


func _changed() -> void:
	if clip != null:
		shown = corr.apply(clip, baked)
	frame = clampi(frame, 0, total_frames() - 1)
	_refresh()


func add_key() -> void:
	_snapshot()
	corr.add_key(frame)
	_changed()


func delete_key() -> void:
	var i := corr.key_at(frame)
	if i < 0:
		say("Il cursore non è su una posa chiave.")
		return
	_snapshot()
	if not corr.delete_key(i):
		say("La prima e l'ultima posa restano.")
	_changed()


func _jump_key(dir: int) -> void:
	var outs: Array = corr.keys.map(func(k: Array) -> int: return k[1])
	if dir < 0:
		outs.reverse()
	for out: int in outs:
		if (out - frame) * dir > 0:
			set_frame(out)
			return


func _on_key_drag(index: int, to: int, marker_only: bool) -> void:
	frame = corr.move_marker(index, to) if marker_only else corr.retime(index, to)
	_changed()


func toggle_contact(limb: String) -> void:
	_snapshot()
	var from := frame if loop_in < 0 and loop_out < 0 else range_start()
	var to := frame if loop_in < 0 and loop_out < 0 else range_end()
	var value := not contact_at(limb, corr.source_of(frame))
	corr.mark(corr.contacts, "limb", limb, int(round(corr.source_of(from))), int(round(corr.source_of(to))), value)
	_changed()


func mark_hidden(value: bool) -> void:
	_snapshot()
	var from := frame if loop_in < 0 and loop_out < 0 else range_start()
	var to := frame if loop_in < 0 and loop_out < 0 else range_end()
	for bone: String in selected_bones():
		corr.mark(corr.hidden, "bone", _glb_name(bone), int(round(corr.source_of(from))), int(round(corr.source_of(to))), value)
	_changed()


func _on_slider(_v: float) -> void:
	for axis: String in ["x", "y", "z"]:
		_ui[axis + "_value"].text = str(_ui[axis].value)
	if _refreshing or clip == null:
		return
	var bones := selected_bones()
	if bones.is_empty():
		say("Scegli prima un osso.")
		return
	if corr.key_at(frame) < 0:
		corr.add_key(frame)
	var src := _pose_source()
	var q := Quaternion.from_euler(Vector3(deg_to_rad(_ui.x.value), deg_to_rad(_ui.y.value), deg_to_rad(_ui.z.value)))
	for bone: String in bones:
		corr.set_offset(_glb_name(bone), src, q, int(_ui.falloff.value), _parent_rest(bone))
	_changed()


# ---- salvataggio --------------------------------------------------------------------------------

func in_assets(path: String) -> bool:
	var p := path.replace("\\", "/").simplify_path().to_lower() + "/"
	return p.begins_with(_repo.path_join("assets").to_lower() + "/") or p.begins_with("res://../../../assets/")


func _set_out_dir(dir: String) -> void:
	if in_assets(dir):
		say("Non scrivo dentro assets/ del gioco: scegli un'altra cartella.")
		return
	out_dir = dir
	say("Cartella di uscita: %s" % out_dir)


func corrections_path() -> String:
	return out_dir.path_join("%s.%s.corrections.json" % [corr.source_file.get_basename(), corr.clip_name])


func save_corrections() -> bool:
	if clip == null or in_assets(out_dir):
		say("Niente da salvare o cartella non ammessa.")
		return false
	DirAccess.make_dir_recursive_absolute(out_dir)
	var f := FileAccess.open(corrections_path(), FileAccess.WRITE)
	if f == null:
		say("Impossibile scrivere %s" % corrections_path())
		return false
	f.store_string(JSON.stringify(corr.to_dict(), "\t"))
	f.close()
	say("Salvato: %s" % corrections_path())
	return true


func export_glb() -> void:
	if not save_corrections():
		return
	var target := out_dir.path_join(corr.source_file.get_basename() + "_corretta.glb")
	if target.simplify_path() == String(clip.path).simplify_path():
		say("Il file di uscita coincide con la clip aperta: scegli un'altra cartella.")
		return
	var error: String = clip.save_with(target, _anim, corr.apply(clip, baked))
	say(error if error != "" else "Esportato: %s" % target)


# ---- camera -------------------------------------------------------------------------------------

func _cam() -> Dictionary:
	if _ui.view.selected == 1:
		if corr.view.is_empty():
			_auto_view()
		return corr.view
	return _cam_free


## Vista di partenza "come il video": di lato (camera a -X), tutta la corsa in campo.
func _auto_view() -> void:
	if not corr.view.is_empty() or clip == null:
		return
	var low := Vector2(INF, INF)
	var high := Vector2(-INF, -INF)
	if not _chars.is_empty():
		for f in range(0, int(baked.frames), 5):
			_pose(0, clip, baked, f)
			var sk: Skeleton3D = _chars[0].skeleton
			var hips := sk.find_bone("DEF-hips")
			if hips < 0:
				hips = 0
			var p: Vector3 = sk.global_transform * sk.get_bone_global_pose(hips).origin
			low = low.min(Vector2(p.x, p.z))
			high = high.max(Vector2(p.x, p.z))
	var mid := (low + high) * 0.5 if low.x < INF else Vector2.ZERO
	var travel := (high.y - low.y) if low.x < INF else 0.0
	corr.view = {"azimuth": -90.0, "elevation": 4.0, "fov": 30.0,
			"distance": maxf(4.5, (travel + 2.0) / (2.0 * tan(deg_to_rad(15.0)) * 16.0 / 9.0)),
			"target": [mid.x, 1.1, mid.y]}


func _on_view(i: int) -> void:
	var presets := {2: -90.0, 3: 0.0, 4: 180.0, 5: -90.0}
	if presets.has(i):
		_cam_free.azimuth = presets[i]
		_cam_free.elevation = 88.0 if i == 5 else 5.0
		_ui.view.select(i)
	_refresh()


func _place_camera() -> void:
	var v := _cam()
	var az := deg_to_rad(v.azimuth)
	var el := deg_to_rad(v.elevation)
	var target := Vector3(v.target[0], v.target[1], v.target[2])
	if _ui.view.selected != 1 and not _chars.is_empty():  # le viste libere seguono il bacino
		var sk: Skeleton3D = _chars[0].skeleton
		var hips := sk.find_bone("DEF-hips")
		if hips >= 0:
			var p: Vector3 = sk.global_transform * sk.get_bone_global_pose(hips).origin
			target += Vector3(p.x, 0, p.z)
	var dir := Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el))
	_camera.fov = v.fov
	_camera.look_at_from_position(target + dir * v.distance, target)


func _on_view_input(event: InputEvent) -> void:
	var v := _cam()
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			v.distance = maxf(0.5, v.distance * 0.92)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			v.distance = minf(30.0, v.distance / 0.92)
		elif event.button_index == MOUSE_BUTTON_LEFT:
			_pick(event.position, event.ctrl_pressed)
	elif event is InputEventMouseMotion:
		if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			v.azimuth = v.azimuth - event.relative.x * 0.4
			v.elevation = clampf(v.elevation + event.relative.y * 0.3, -20.0, 88.0)
		elif event.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE):
			var move: Vector3 = (-_camera.global_basis.x * event.relative.x + _camera.global_basis.y * event.relative.y) \
					* v.distance * 0.0015
			v.target = [v.target[0] + move.x, v.target[1] + move.y, v.target[2] + move.z]
		else:
			return
	else:
		return
	_refresh()


func _joint(sk: Skeleton3D, i: int) -> Vector3:
	return sk.global_transform * sk.get_bone_global_pose(i).origin


func _pick(at: Vector2, add: bool) -> void:
	if _chars.is_empty():
		return
	var sk: Skeleton3D = _chars[0].skeleton
	var best := 14.0
	var found := ""
	for i in sk.get_bone_count():
		var d := _camera.unproject_position(_joint(sk, i)).distance_to(at)
		if d < best:
			best = d
			found = _bones[i]
	if found != "":
		_select_bone(found, add)


func _draw_skeleton() -> void:
	_lines.clear_surfaces()
	if not _ui.skeleton.button_pressed or _chars.is_empty() or not _chars[0].root.visible:
		return
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.no_depth_test = true
	material.render_priority = 10
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var sk: Skeleton3D = _chars[0].skeleton
	var src: float = corr.source_of(frame)
	var chosen := selected_bones()
	var right := _camera.global_basis.x
	var up := _camera.global_basis.y
	_lines.surface_begin(Mesh.PRIMITIVE_TRIANGLES, material)
	for i in sk.get_bone_count():
		if _bones[i] == "root":
			continue
		var color := Color(0.92, 0.94, 0.96, 0.85)
		if hidden_at(_glb_name(_bones[i]), src):
			color = Color(1.0, 0.5, 0.05)
		if _bones[i] in chosen:
			color = Color(0.2, 0.9, 1.0)
		var finger := _bones[i].contains("f_") or _bones[i].contains("thumb")
		var a := _joint(sk, i)
		var dot := 0.006 if finger else 0.017
		_lines.surface_set_color(color)
		for p: Vector3 in [a - right * dot, a + up * dot, a + right * dot, a - right * dot, a + right * dot, a - up * dot]:
			_lines.surface_add_vertex(p)
		var parent := sk.get_bone_parent(i)
		if parent >= 0 and _bones[parent] != "root":
			var b := _joint(sk, parent)
			var side := (b - a).cross(_camera.global_basis.z).normalized() * (0.002 if finger else 0.007)
			for p: Vector3 in [a - side, a + side, b + side, a - side, b + side, b - side]:
				_lines.surface_add_vertex(p)
	_lines.surface_end()


# ---- aggiornamento ------------------------------------------------------------------------------

func _video_texture() -> Texture2D:
	if _video.is_empty():
		return null
	var i := video_index(frame)
	if not _video_cache.has(i):
		var image := Image.load_from_file(_video[i])
		if image == null:
			return null
		if _video_cache.size() > 200:
			_video_cache.clear()
		_video_cache[i] = ImageTexture.create_from_image(image)
	return _video_cache[i]


func _refresh() -> void:
	if _timeline == null or _camera == null or _refreshing:
		return
	_refreshing = true
	frame = clampi(frame, 0, total_frames() - 1)
	_video_tex = _video_texture()
	_video_rect.texture = _video_tex
	_overlay_rect.texture = _video_tex
	_overlay_rect.visible = _ui.overlay.button_pressed
	_overlay_rect.modulate.a = _ui.alpha.value
	# nella vista "come il video" il riquadro 3D ha le stesse proporzioni del video
	var matched: bool = (_ui.view.selected == 1 or _ui.overlay.button_pressed) and _video_tex != null
	var box := _view_box.size
	_view_box.ratio = float(_video_tex.get_width()) / _video_tex.get_height() if matched else box.x / maxf(box.y, 1.0)
	var mode: int = _ui.ab.selected
	if _chars.size() == 2:
		_chars[0].root.visible = mode != 1
		_chars[1].root.visible = mode != 0 and not baked_b.is_empty()
		_chars[1].root.position.x = 1.2 if mode == 3 else 0.0
		_pose(0, clip, shown, frame)
		_pose(1, clip_b, baked_b, frame)
		for m: MeshInstance3D in _chars[1].root.find_children("*", "MeshInstance3D", true, false):
			m.material_override = null if mode == 1 else _ghost  # "solo B" si vede a colori pieni
	_place_camera()
	_draw_skeleton()
	var bone := selected_bone()
	var offset := {} if bone == "" else corr.offset_at(_glb_name(bone), _pose_source())
	var euler := Vector3.ZERO
	if not offset.is_empty():
		euler = Quaternion(offset.quat[0], offset.quat[1], offset.quat[2], offset.quat[3]).normalized().get_euler()
		_ui.falloff.value = offset.falloff
	for i in 3:
		var axis: String = ["x", "y", "z"][i]
		_ui[axis].set_value_no_signal(snappedf(rad_to_deg(euler[i]), 0.5))
		_ui[axis + "_value"].text = str(_ui[axis].value)
	for limb: String in Corrections.LIMBS:
		_ui[limb].set_pressed_no_signal(contact_at(limb, corr.source_of(frame)))
	_info.text = "  fotogramma %d/%d  (%.2f s)   sorgente %.1f   video %d/%d" % [
			frame, total_frames() - 1, frame / 30.0, corr.source_of(frame), video_index(frame), maxi(_video.size() - 1, 0)]
	_timeline.queue_redraw()
	_refreshing = false


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _timeline != null:
		_refresh.call_deferred()


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.pressed:
		return
	match event.keycode:
		KEY_SPACE: toggle_play()
		KEY_LEFT: set_frame(frame - 1)
		KEY_RIGHT: set_frame(frame + 1)
		KEY_HOME: set_frame(range_start())
		KEY_END: set_frame(range_end())
		KEY_K: add_key()
		KEY_DELETE: delete_key()
		KEY_I: _set_range(true)
		KEY_O: _set_range(false)
		KEY_TAB: _ui.ab.select(1 if _ui.ab.selected == 0 else 0); _refresh()
		KEY_Z when event.ctrl_pressed: undo()
		KEY_Y when event.ctrl_pressed: redo()
		KEY_S when event.ctrl_pressed: save_corrections()
