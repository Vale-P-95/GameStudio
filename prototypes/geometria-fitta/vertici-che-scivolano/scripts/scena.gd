## Scena dimostrativa e banco di prova dei vertici che scivolano.
## Libera: WASD + mouse, 1/2/3 = scivola/scatto/denso, L = mostra i livelli.
## Prove (argomenti dopo --): prova=foto|carrellata|scambi|crepe|folla oggetto=roccia|trave uscita=<cartella>
extends Node3D

const DATI := "/home/user/tools/data/vertici-che-scivolano/"
const NOMI: Array[String] = ["scivola", "scatto", "denso"]
const DISTANZE: Array[float] = [1.0, 2.0, 3.0, 4.5, 7.0, 10.0, 14.0, 22.0, 35.0, 60.0]
const VELOCITA := 3.0
const SENSIBILE := 0.003
const ASSESTAMENTO := 3 ## Fotogrammi prima di leggere l'immagine.
const SCARTO_SCAMBIO := 0.002 ## Di quanto si sposta la scelta del motore nella prova degli scambi.
const COPIE := 60

@export var soglia_pixel := 0.5 ## A 1280 px di larghezza vale come 1 px a 2560.

var _arg := {"prova": "", "oggetto": "roccia", "uscita": "/tmp/", "fotogrammi": "70"}
var _camera := Camera3D.new()
var _oggetto: OggettoScivolante
var _folla: FollaScivolante
var _materiale := ShaderMaterial.new()
var _riquadro := Label.new()
var _centro: Vector3


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		_arg[a.get_slice("=", 0)] = a.get_slice("=", 1)
	get_viewport().mesh_lod_threshold = soglia_pixel
	_ambiente()
	var dati := DatiScivolanti.new()
	var folla: bool = _arg.prova == "folla"
	if not dati.carica(DATI + ("sasso" if folla else String(_arg.oggetto))):
		return
	_materiale.shader = load("res://shaders/scivola.gdshader")
	_materiale.set_shader_parameter(&"grana", _grana())
	if folla:
		_folla = FollaScivolante.new()
		add_child(_folla)
		_folla.monta(dati, _materiale, _semina())
		_prova_folla()
		return
	_oggetto = OggettoScivolante.new()
	add_child(_oggetto)
	_oggetto.monta(dati, _materiale)
	var scatola := _scatola_intera(dati)
	_oggetto.position.y = -scatola.position.y - (0.35 if _arg.oggetto == "roccia" else -0.02)
	_centro = _oggetto.position + scatola.get_center()
	print("K=%.1f scatola=%s" % [_k(), scatola.size])
	_camera.position = _centro + Vector3(4, 1.5, 6)
	_camera.look_at(_centro)
	match String(_arg.prova):
		"foto": _prova_foto()
		"carrellata": _prova_carrellata()
		"scambi": _prova_scambi()
		"crepe": _prova_crepe()
		_: add_child(_riquadro)


func _process(delta: float) -> void:
	if _oggetto == null or _arg.prova != "":
		return
	var v := Vector3(
		float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), 0.0,
		float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	_camera.translate(v * VELOCITA * delta)
	_oggetto.aggiorna(_k())
	_riquadro.text = "%s  %d triangoli visti, %d nelle ombre" % [NOMI[_oggetto.modo], _triangoli(0), _triangoli(1)]


func _unhandled_input(e: InputEvent) -> void:
	if _oggetto == null:
		return
	if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		var m := e as InputEventMouseMotion
		_camera.rotate_y(-m.relative.x * SENSIBILE)
		_camera.rotate_object_local(Vector3.RIGHT, -m.relative.y * SENSIBILE)
	elif e is InputEventKey and e.is_pressed():
		var tasto := (e as InputEventKey).keycode
		if tasto >= KEY_1 and tasto <= KEY_3:
			_oggetto.modo = (tasto - KEY_1) as OggettoScivolante.Modo
		elif tasto == KEY_L:
			_materiale.set_shader_parameter(&"mostra_livelli", not _materiale.get_shader_parameter(&"mostra_livelli"))


func _k() -> float:
	return OggettoScivolante.pixel_metro(get_viewport(), _camera)


func _triangoli(tipo: int) -> int:
	return get_viewport().get_render_info(tipo as Viewport.RenderInfoType, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)


func _scatto(nome: String) -> void:
	for i: int in ASSESTAMENTO:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(String(_arg.uscita) + nome + ".png")


func _disegna(modo: OggettoScivolante.Modo, nome: String, ritocco := 1.0) -> void:
	_oggetto.modo = modo
	_oggetto.ritocco = ritocco
	_oggetto.aggiorna(_k())
	await _scatto(nome)


## Direzione da cui si guarda, e punto della superficie più vicino lungo quella direzione.
func _piazza(d: float) -> void:
	var verso := Vector3(0.45, 0.22, 1.0).normalized() if _arg.oggetto == "roccia" else Vector3(-0.75, 0.55, 1.0).normalized()
	var mira := _centro + (Vector3.ZERO if _arg.oggetto == "roccia" else Vector3(-1.2, 0, 0) * minf(1.0, 4.0 / (d + 1.0)))
	_camera.position = mira + verso * ((2.7 if _arg.oggetto == "roccia" else 0.3) + d)
	_camera.look_at(mira)


func _prova_foto() -> void:
	for d: float in DISTANZE:
		_piazza(d)
		for m: int in 3:
			await _disegna(m as OggettoScivolante.Modo, "foto_%s_%05.1f_%s" % [_arg.oggetto, d, NOMI[m]])
			print("FOTO %s d=%.1f %s tri=%d ombre=%d draw=%d" % [_arg.oggetto, d, NOMI[m], _triangoli(0), _triangoli(1),
				get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	_materiale.set_shader_parameter(&"mostra_livelli", true)
	for d: float in [1.0, 3.0, 7.0]:
		_piazza(d)
		await _disegna(OggettoScivolante.Modo.SCIVOLA, "livelli_%s_%05.1f" % [_arg.oggetto, d])
	get_tree().quit()


func _prova_carrellata() -> void:
	var n := int(_arg.fotogrammi)
	var da := float(_arg.get("da", "12"))
	var a := float(_arg.get("a", "3"))
	for i: int in n:
		_piazza(da * pow(a / da, float(i) / (n - 1)))
		for m: int in 3:
			await _disegna(m as OggettoScivolante.Modo, "carr_%s_%03d_%s" % [_arg.oggetto, i, NOMI[m]])
	get_tree().quit()


## Stessa camera e stesso shader: si sposta solo la scelta del motore dello 0,2 % attorno allo scambio di un pezzo.
## Con lo scivolamento l'immagine deve restare uguale; senza, la differenza è lo scatto di oggi.
func _prova_scambi() -> void:
	var dati := _oggetto.dati
	var salto := dati.salto()
	for k: int in range(1, (dati.info.chiave as Array).size()):
		var bersaglio: MeshInstance3D = _oggetto.lontano
		_piazza(1.0)
		if k <= salto:
			bersaglio = _oggetto.pezzi[0]
			for p: MeshInstance3D in _oggetto.pezzi:
				if _distanza(p) < _distanza(bersaglio):
					bersaglio = p
		var mira := bersaglio.global_transform * (bersaglio.mesh as ArrayMesh).custom_aabb.get_center()
		var verso := (_camera.position - mira).normalized()
		var soglia := _k() * dati.chiave(k)
		var basso := 0.0
		var alto := soglia + 20.0
		for i: int in 60: # bisezione: camera esattamente alla distanza di scambio dalla scatola
			var mezzo := (basso + alto) * 0.5
			_camera.position = mira + verso * mezzo
			if _distanza(bersaglio) < soglia:
				basso = mezzo
			else:
				alto = mezzo
		_camera.look_at(mira)
		for m: int in 2:
			for lato: int in [-1, 1]:
				await _disegna(m as OggettoScivolante.Modo, "scambio_%s_%d_%s_%s" % [_arg.oggetto, k, NOMI[m], "prima" if lato > 0 else "dopo"],
					1.0 + SCARTO_SCAMBIO * lato)
				print("SCAMBIO %s k=%d %s lato=%d tri=%d dist=%.2f" % [_arg.oggetto, k, NOMI[m], lato, _triangoli(0), soglia])
	# passaggio pezzi -> mesh unica: stessa camera, si forza l'uno o l'altra
	_oggetto.modo = OggettoScivolante.Modo.SCIVOLA
	_oggetto.ritocco = 1.0
	_oggetto.aggiorna(_k())
	var passa := _oggetto.lontano.visibility_range_begin
	_camera.position = _oggetto.lontano.global_transform * (_oggetto.lontano.mesh as ArrayMesh).custom_aabb.get_center() + Vector3(0.45, 0.22, 1.0).normalized() * passa
	_camera.look_at(_centro)
	for lato: int in [-1, 1]:
		_oggetto.lontano.visibility_range_begin = passa * (1.0 + SCARTO_SCAMBIO * lato)
		await _scatto("scambio_%s_9_scivola_%s" % [_arg.oggetto, "prima" if lato > 0 else "dopo"])
		print("SCAMBIO %s pezzi/unica lato=%d tri=%d dist=%.2f" % [_arg.oggetto, lato, _triangoli(0), passa])
	get_tree().quit()


func _distanza(p: MeshInstance3D) -> float:
	var b := p.global_transform * (p.mesh as ArrayMesh).custom_aabb
	return _camera.position.clamp(b.position, b.end).distance_to(_camera.position)


## Conta i pixel magenta (retri visti attraverso un buco) su un giro di camere, con e senza scivolamento.
func _prova_crepe() -> void:
	_materiale.shader = load("res://shaders/crepe.gdshader")
	_oggetto.dati.prepara(_materiale)
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var n := int(_arg.fotogrammi)
	for m: int in 2:
		var buchi := 0
		var peggio := 0
		for i: int in n:
			var ang := i * 2.39996
			var d := 0.6 + 14.0 * pow(float(i) / n, 2.0)
			_camera.position = _centro + Vector3(cos(ang), 0.15 + 0.5 * sin(i * 1.3), sin(ang)).normalized() * (d + 3.3)
			_camera.look_at(_centro)
			_oggetto.modo = m as OggettoScivolante.Modo
			_oggetto.aggiorna(_k())
			for j: int in ASSESTAMENTO:
				await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			img.convert(Image.FORMAT_RGB8)
			var b := img.get_data()
			var qui := 0
			for j: int in range(0, b.size(), 3):
				if b[j] > 200 and b[j + 1] < 60:
					qui += 1
			buchi += qui
			peggio = maxi(peggio, qui)
		print("CREPE %s %s: %d pixel magenta in %d viste (peggiore %d)" % [_arg.oggetto, NOMI[m], buchi, n, peggio])
	get_tree().quit()


func _prova_folla() -> void:
	_camera.position = Vector3(0, 1.7, 9)
	_camera.look_at(Vector3(0, 0.6, 0))
	for i: int in int(_arg.fotogrammi):
		_camera.position.z = 9.0 - 0.12 * i
		for m: int in 3:
			_folla.scorre = m == 0
			_folla.denso = m == 2
			var t := _folla.aggiorna(_camera.position, _k())
			await _scatto("folla_%03d_%s" % [i, NOMI[m]])
			print("FOLLA %d %s tri=%d" % [i, NOMI[m], t])
	get_tree().quit()


func _semina() -> Array[Transform3D]:
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var t: Array[Transform3D] = []
	for i: int in COPIE:
		var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * r.randf_range(0.5, 1.3))
		t.append(Transform3D(b, Vector3(r.randf_range(-7, 7), 0.25, 5.0 - 28.0 * i / COPIE)))
	return t


func _scatola_intera(dati: DatiScivolanti) -> AABB:
	var b := dati.scatola(0)
	for i: int in dati.quanti():
		b = b.merge(dati.scatola(i))
	return b


func _grana() -> ImageTexture:
	var n := FastNoiseLite.new()
	n.frequency = 0.02
	n.fractal_octaves = 5
	var img := n.get_seamless_image(512, 512)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


func _ambiente() -> void:
	var sole := DirectionalLight3D.new()
	sole.rotation_degrees = Vector3(-38, 60, 0)
	sole.shadow_enabled = true
	sole.light_energy = 1.4
	sole.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sole.directional_shadow_max_distance = 60.0
	add_child(sole)
	var ambiente := Environment.new()
	ambiente.background_mode = Environment.BG_COLOR
	ambiente.background_color = Color(0.55, 0.66, 0.78)
	ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.ambient_light_color = Color(0.6, 0.7, 0.85)
	ambiente.ambient_light_energy = 0.45
	ambiente.tonemap_mode = Environment.TONE_MAPPER_AGX
	var mondo := WorldEnvironment.new()
	mondo.environment = ambiente
	add_child(mondo)
	var terra := MeshInstance3D.new()
	var piano := PlaneMesh.new()
	piano.size = Vector2(400, 400)
	terra.mesh = piano
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.30, 0.33, 0.24)
	terra.material_override = m
	terra.visible = _arg.prova != "crepe"
	add_child(terra)
	_camera.fov = 60.0
	_camera.near = 0.05
	add_child(_camera)
	_camera.make_current()
