# PROTOTYPE - NOT FOR PRODUCTION
## Scena di prova: collina con migliaia di ciuffi e alberi a chiome semplici, nebbia leggera.
## Senza argomenti: vista interattiva (spazio accende/spegne). Con `-- --riprese <cartella>`
## salva le immagini e i dati delle misure ed esce.
extends Node

const CIUFFI := 22000
const ALBERI := 1100
const LATO := 320.0

var _vista: SubViewport
var _camera: Camera3D
var _effetto: PennellateEffect
var _ambiente: Environment
var _rumore := FastNoiseLite.new()


func _ready() -> void:
	var misura := Vector2i(1280, 720)
	_vista = SubViewport.new()
	_vista.size = misura
	_vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vista)
	var mostra := TextureRect.new()
	mostra.texture = _vista.get_texture()
	mostra.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mostra.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(mostra)
	_costruisci()
	var argomenti := OS.get_cmdline_user_args()
	if argomenti.size() >= 2 and argomenti[0] == "--riprese":
		_riprese(argomenti[1])


func _unhandled_key_input(evento: InputEvent) -> void:
	if evento.is_pressed() and (evento as InputEventKey).keycode == KEY_SPACE:
		_effetto.enabled = not _effetto.enabled


func _process(delta: float) -> void:
	if OS.get_cmdline_user_args().is_empty():
		_posa(fmod(Time.get_ticks_msec() / 1000.0, 30.0) * 2.0)


## Altezza del terreno: una collina di partenza, una valle e un versante di fronte.
func altezza(x: float, z: float) -> float:
	var h := 16.0 * exp(-pow((z - 70.0) / 35.0, 2.0))
	h += 30.0 * smoothstep(-20.0, -150.0, z)
	return h + _rumore.get_noise_2d(x, z) * 7.0


## Mette la camera dopo `metri` di cammino.
func _posa(metri: float) -> void:
	var z := 92.0 - metri
	var x := 2.0
	_camera.position = Vector3(x, altezza(x, z) + 9.0, z)
	_camera.look_at(Vector3(x - 4.0, altezza(x, z) - 4.0, z - 60.0))


func _materiale(colore: Color, doppia := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = colore
	m.roughness = 1.0
	m.metallic_specular = 0.1
	m.vertex_color_use_as_albedo = true
	if doppia:
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _costruisci() -> void:
	_rumore.seed = 3
	_rumore.frequency = 0.018
	var mondo := WorldEnvironment.new()
	var amb := Environment.new()
	_ambiente = amb
	amb.background_mode = Environment.BG_COLOR
	amb.background_color = Color(0.66, 0.76, 0.86)
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color(0.5, 0.5, 0.82)
	amb.ambient_light_energy = 0.75
	amb.fog_enabled = true
	amb.fog_light_color = Color(0.64, 0.72, 0.85)
	amb.fog_density = 0.004
	amb.fog_sky_affect = 0.0
	mondo.environment = amb
	_vista.add_child(mondo)
	var sole := DirectionalLight3D.new()
	sole.light_color = Color(1.0, 0.89, 0.68)
	sole.light_energy = 1.25
	sole.shadow_enabled = true
	sole.directional_shadow_max_distance = 120.0
	sole.rotation_degrees = Vector3(-38, 52, 0)
	_vista.add_child(sole)
	var verso := Basis.from_euler(sole.rotation).z
	_camera = Camera3D.new()
	_camera.fov = 60.0
	_camera.far = 600.0
	_vista.add_child(_camera)
	_effetto = PennellateEffect.new()
	_effetto.verso_sole = verso
	var compositore := Compositor.new()
	compositore.compositor_effects = [_effetto]
	_camera.compositor = compositore
	_terreno()
	_ciuffi()
	_alberi()
	_posa(0.0)


func _terreno() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 200
	for j in n + 1:
		for i in n + 1:
			var x := (float(i) / n - 0.5) * LATO
			var z := (float(j) / n - 0.5) * LATO
			st.set_color(Color.WHITE)
			st.add_vertex(Vector3(x, altezza(x, z), z))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			for k: int in [a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1]:
				st.add_index(k)
	st.generate_normals()
	var t := MeshInstance3D.new()
	t.mesh = st.commit()
	t.material_override = _materiale(Color(0.36, 0.47, 0.2))
	_vista.add_child(t)


func _sparsi(maglia: Mesh, quanti: int, materiale: Material, seme: int, scala_min: float, scala_max: float, boschi := false) -> void:
	var caso := RandomNumberGenerator.new()
	caso.seed = seme
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = maglia
	mm.instance_count = quanti
	for i in quanti:
		var x := caso.randf_range(-LATO, LATO) * 0.42
		var z := caso.randf_range(-LATO * 0.49, 96.0)
		var s := caso.randf_range(scala_min, scala_max)
		# Gli alberi stanno a macchie e lasciano libera la radura davanti alla camera.
		if boschi:
			while (z > 40.0 and absf(x) < 45.0) or _rumore.get_noise_2d(x * 1.7 + 300.0, z * 1.7) < 0.05:
				x = caso.randf_range(-LATO, LATO) * 0.42
				z = caso.randf_range(-LATO * 0.49, 96.0)
		var t := Transform3D(Basis(Vector3.UP, caso.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, altezza(x, z) - 0.05, z))
		mm.set_instance_transform(i, t)
		var v := caso.randf_range(0.88, 1.1)
		mm.set_instance_color(i, Color(v, v, v))
	var nodo := MultiMeshInstance3D.new()
	nodo.multimesh = mm
	nodo.material_override = materiale
	_vista.add_child(nodo)


func _ciuffi() -> void:
	var caso := RandomNumberGenerator.new()
	caso.seed = 11
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 6:
		var piede := Vector3(caso.randf_range(-0.3, 0.3), 0, caso.randf_range(-0.3, 0.3))
		var lato := Vector3.RIGHT.rotated(Vector3.UP, caso.randf() * TAU)
		var punta := piede + Vector3(piede.x * 0.8, caso.randf_range(0.35, 0.65), piede.z * 0.8)
		var normale := lato.cross(punta - piede).normalized()
		if normale.y < 0.0:
			normale = -normale
		normale = (normale + Vector3.UP * 0.35).normalized()
		for v: Vector3 in [piede - lato * 0.05, punta, piede + lato * 0.05]:
			st.set_normal(normale)
			st.set_color(Color.WHITE)
			st.add_vertex(v)
	_sparsi(st.commit(), CIUFFI, _materiale(Color(0.42, 0.55, 0.22), true), 21, 0.8, 1.5)


func _alberi() -> void:
	var caso := RandomNumberGenerator.new()
	caso.seed = 5
	var sfera := SphereMesh.new()
	sfera.radius = 1.0
	sfera.height = 2.0
	sfera.radial_segments = 12
	sfera.rings = 7
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 6:
		var centro := Vector3(caso.randf_range(-1.1, 1.1), caso.randf_range(2.6, 4.4), caso.randf_range(-1.1, 1.1))
		st.append_from(sfera, 0, Transform3D(Basis().scaled(Vector3.ONE * caso.randf_range(0.9, 1.4)), centro))
	var chioma := st.commit()
	var tronco := CylinderMesh.new()
	tronco.top_radius = 0.18
	tronco.bottom_radius = 0.3
	tronco.height = 3.0
	var st2 := SurfaceTool.new()
	st2.begin(Mesh.PRIMITIVE_TRIANGLES)
	st2.append_from(tronco, 0, Transform3D(Basis(), Vector3(0, 1.5, 0)))
	_sparsi(chioma, ALBERI, _materiale(Color(0.24, 0.40, 0.21)), 31, 0.8, 1.5, true)
	_sparsi(st2.commit(), ALBERI, _materiale(Color(0.36, 0.24, 0.17)), 31, 0.8, 1.5, true)


func _fotogramma(attesa := 3) -> Image:
	for i in attesa:
		await RenderingServer.frame_post_draw
	return _vista.get_texture().get_image()


## Millisecondi fra i due marcatori dell'effetto nell'ultimo fotogramma letto (-1 se mancano).
func _tempo_effetto() -> float:
	var rd := RenderingServer.get_rendering_device()
	var da := -1
	var a := -1
	for i in rd.get_captured_timestamps_count():
		if rd.get_captured_timestamp_name(i) == "pennellate_da":
			da = rd.get_captured_timestamp_gpu_time(i)
		elif rd.get_captured_timestamp_name(i) == "pennellate_a":
			a = rd.get_captured_timestamp_gpu_time(i)
	return (a - da) / 1.0e6 if da >= 0 and a >= 0 else -1.0


func _riprese(cartella: String) -> void:
	DirAccess.make_dir_recursive_absolute(cartella)
	await _fotogramma(5)
	# Prova con MSAA 2x, come la qualità alta del gioco.
	if OS.get_cmdline_user_args().has("--msaa"):
		_vista.msaa_3d = Viewport.MSAA_2X
	if OS.get_cmdline_user_args().has("--solo"):
		for acceso: bool in [false, true]:
			_effetto.enabled = acceso
			(await _fotogramma(2)).save_png("%s/%s_00.png" % [cartella, "dopo" if acceso else "prima"])
		get_tree().quit()
		return
	# Immagini prima e dopo, ferme e in cammino.
	for passo: int in [0, 1, 2, 3, 30]:
		var metri := passo * 0.1 if passo < 30 else 22.0
		_posa(metri)
		for acceso: bool in [false, true]:
			_effetto.enabled = acceso
			var img := await _fotogramma()
			img.save_png("%s/%s_%02d.png" % [cartella, "dopo" if acceso else "prima", passo])
	_effetto.enabled = true
	_posa(0.0)
	_effetto.modo = PennellateEffect.Modo.NORMALI
	(await _fotogramma()).save_png(cartella + "/normali.png")
	# Contatori di disegno e tempi del cloud (solo rapporti).
	_effetto.modo = PennellateEffect.Modo.DIPINTO
	var conti := {}
	RenderingServer.viewport_set_measure_render_time(_vista.get_viewport_rid(), true)
	for giro in 2:
		for acceso: bool in [false, true]:
			_effetto.enabled = acceso
			await _fotogramma(2)
			var inizio := Time.get_ticks_usec()
			for i in 8:
				await RenderingServer.frame_post_draw
			var chiave := "ms_on" if acceso else "ms_off"
			var lista: Array = conti.get(chiave, [])
			lista.append((Time.get_ticks_usec() - inizio) / 8000.0)
			conti[chiave] = lista
			if acceso:
				var effetti: Array = conti.get("ms_effetto", [])
				effetti.append(_tempo_effetto())
				conti["ms_effetto"] = effetti
			var suffisso := "on" if acceso else "off"
			for voce: Array in [["draw", RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME], ["primitive", RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME]]:
				conti["%s_%s" % [voce[0], suffisso]] = RenderingServer.viewport_get_render_info(_vista.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, voce[1])
	# Dati lineari per la stabilità: avanzamento di 0,1 m e lieve rotazione, poi salti lunghi.
	_effetto.enabled = true
	_vista.use_hdr_2d = true
	_effetto.modo = PennellateEffect.Modo.DATI
	# Il cielo si disegna dopo l'effetto: nero, cosi' nei dati ha valore e distanza zero.
	_ambiente.background_color = Color.BLACK
	var camere := []
	var quadri := [0.0, 0.1, 0.2, 0.3, 0.4, 5.0, 5.1, 12.0, 12.1, 22.0, 22.1]
	for variante: String in ["nostre", "schermo"]:
		_effetto.incollate_allo_schermo = variante == "schermo"
		for i in quadri.size():
			_posa(quadri[i])
			# Lieve rotazione dentro ogni gruppo di fotogrammi vicini.
			_camera.rotate_y(deg_to_rad((quadri[i] - [0.0, 5.0, 12.0, 22.0].filter(func(b: float) -> bool: return b <= quadri[i]).back()) * 0.8))
			var img := await _fotogramma()
			img.convert(Image.FORMAT_RGBAF)
			var f := FileAccess.open("%s/%s_%02d.rgbaf" % [cartella, variante, i], FileAccess.WRITE)
			f.store_buffer(img.get_data())
			if variante == "nostre":
				var p := _camera.get_camera_projection()
				var t := _camera.global_transform
				camere.append({
					"metri": quadri[i],
					"origine": [t.origin.x, t.origin.y, t.origin.z],
					"base": [[t.basis.x.x, t.basis.x.y, t.basis.x.z], [t.basis.y.x, t.basis.y.y, t.basis.y.z], [t.basis.z.x, t.basis.z.y, t.basis.z.z]],
					"px": p.x.x, "py": p.y.y,
				})
	conti["camere"] = camere
	conti["misura"] = [_vista.size.x, _vista.size.y]
	FileAccess.open(cartella + "/dati.json", FileAccess.WRITE).store_string(JSON.stringify(conti))
	get_tree().quit()
