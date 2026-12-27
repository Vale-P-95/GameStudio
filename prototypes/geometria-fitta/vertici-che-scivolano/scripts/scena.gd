# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
## Scena dimostrativa e banco di prova dei vertici che scivolano.
## Libera: WASD + mouse, 1/2/3/4 = scivola/scatto/LOD automatici di Godot/denso, L = mostra i livelli.
## Prove (argomenti dopo --): prova=foto|carrellata|scambi|crepe|folla|peso oggetto=roccia|trave|makara uscita=<cartella/>
## dati=<cartella/> e distanze=1,2,3 cambiano i dati e le distanze di foto; dettaglio=2 raddoppia le distanze di scambio.
## gira=1 ruota e scala l'oggetto; rotazione=0 ignora la rotazione nel calcolo delle fasce (per vedere che cosa si rompe).
extends Node3D

## SCIVOLA la tecnica, SCATTO i suoi stessi livelli senza scivolamento, GODOT i LOD automatici di oggi, DENSO la verità.
enum Vista { SCIVOLA, SCATTO, GODOT, DENSO }

const DATI := "/home/user/tools/data/vertici-che-scivolano/"
const NOMI: Array[String] = ["scivola", "scatto", "godot", "denso"]
const DISTANZE: Array[float] = [0.5, 1.0, 2.0, 3.0, 4.5, 7.0, 10.0, 14.0, 22.0, 35.0, 60.0]
const DISTANZE_LIVELLI: Array[float] = [1.0, 3.0, 7.0]
const VELOCITA := 3.0
const SENSIBILE := 0.003
const ASSESTAMENTO := 3 ## Fotogrammi prima di leggere l'immagine.
const SCARTO_SCAMBIO := 0.002 ## Di quanto si sposta la scelta del motore nella prova degli scambi.
const COPIE := 60
const BIAS_DENSO := 1.0e6 ## Con questo lod_bias il motore resta sempre al livello più denso.
const GIRATA := Vector3(0.5, 0.9, 0.35) ## Rotazione (rad) di gira=1.
const SCALA_GIRATA := 1.3
## Per oggetto: direzione da cui si guarda, distanza della superficie dal centro in quella direzione, quanto affonda nel terreno.
const PIAZZE := {
	"roccia": [Vector3(0.45, 0.22, 1.0), 2.7, 0.35],
	"trave": [Vector3(-0.75, 0.55, 1.0), 0.3, -0.02],
	"makara": [Vector3(1.0, 0.35, 0.75), 1.1, 0.0],
}

@export var soglia_pixel := 0.5 ## A 1280 px di larghezza vale come 1 px a 2560.

var _arg := {"prova": "", "oggetto": "roccia", "uscita": "/tmp/", "fotogrammi": "40", "gira": "0", "rotazione": "1", "dettaglio": "1"}
var _camera := Camera3D.new()
var _oggetto: OggettoScivolante
var _intero: MeshInstance3D ## Il modello non spezzato con i LOD di Godot; con BIAS_DENSO è la verità.
var _folla: FollaScivolante
var _materiale := ShaderMaterial.new()
var _riquadro := Label.new()
var _centro: Vector3
var _vista := Vista.SCIVOLA


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		_arg[a.get_slice("=", 0)] = a.get_slice("=", 1)
	get_viewport().mesh_lod_threshold = soglia_pixel
	_ambiente()
	var dati := DatiScivolanti.new()
	var folla: bool = _arg.prova == "folla"
	if not dati.carica(String(_arg.get("dati", DATI)) + ("sasso" if folla else String(_arg.oggetto))):
		return
	_materiale.shader = load("res://shaders/scivola.gdshader")
	_vesti(_materiale)
	if folla:
		_folla = FollaScivolante.new()
		add_child(_folla)
		_folla.monta(dati, _materiale, _semina())
		_prova_folla()
		return
	_oggetto = OggettoScivolante.new()
	add_child(_oggetto)
	_oggetto.monta(dati, _materiale)
	if _arg.prova != "crepe":
		_intero = MeshInstance3D.new()
		_intero.mesh = dati.mesh_importatore()
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/normale.gdshader")
		_vesti(m)
		_intero.material_override = m
		add_child(_intero)
	var scatola := _scatola_intera(dati)
	if _arg.gira == "1":
		_oggetto.basis = Basis.from_euler(GIRATA).scaled(Vector3.ONE * SCALA_GIRATA)
	_oggetto.dettaglio = float(_arg.dettaglio)
	_oggetto.tieni_conto_rotazione = _arg.rotazione == "1"
	_oggetto.position.y = -(_oggetto.transform * scatola).position.y - float(PIAZZE[_arg.oggetto][2])
	if _intero:
		_intero.transform = _oggetto.transform
	_centro = _oggetto.transform * scatola.get_center()
	print("K=%.1f scatola=%s allargamento=%.2f lod_bias=%.2f" % [_k(), scatola.size, _oggetto.allargamento(), _oggetto.aggiorna(_k())])
	_camera.position = _centro + Vector3(4, 1.5, 6)
	_camera.look_at(_centro)
	match String(_arg.prova):
		"foto": _prova_foto()
		"carrellata": _prova_carrellata()
		"scambi": _prova_scambi()
		"crepe": _prova_crepe()
		"peso": _prova_peso()
		_: add_child(_riquadro)


func _process(delta: float) -> void:
	if _oggetto == null or _arg.prova != "":
		return
	var v := Vector3(
		float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), 0.0,
		float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	_camera.translate(v * VELOCITA * delta)
	_mostra(_vista)
	_riquadro.text = "%s  %d triangoli visti, %d nelle ombre" % [NOMI[_vista], _triangoli(0), _triangoli(1)]


func _unhandled_input(e: InputEvent) -> void:
	if _oggetto == null:
		return
	if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		var m := e as InputEventMouseMotion
		_camera.rotate_y(-m.relative.x * SENSIBILE)
		_camera.rotate_object_local(Vector3.RIGHT, -m.relative.y * SENSIBILE)
	elif e is InputEventKey and e.is_pressed():
		var tasto := (e as InputEventKey).keycode
		if tasto >= KEY_1 and tasto <= KEY_4:
			_vista = (tasto - KEY_1) as Vista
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


func _mostra(vista: Vista, ritocco := 1.0) -> void:
	var nostro := vista == Vista.SCIVOLA or vista == Vista.SCATTO
	_oggetto.visible = nostro
	_intero.visible = not nostro
	_oggetto.modo = OggettoScivolante.Modo.SCATTO if vista == Vista.SCATTO else OggettoScivolante.Modo.SCIVOLA
	_oggetto.ritocco = ritocco
	_oggetto.aggiorna(_k())
	_intero.lod_bias = (BIAS_DENSO if vista == Vista.DENSO else 1.0) * ritocco


func _disegna(vista: Vista, nome: String, ritocco := 1.0) -> void:
	_mostra(vista, ritocco)
	await _scatto(nome)


## Solo lo sfondo: serve a contare gli errori sui pixel dell'oggetto e della sua ombra.
func _vuoto(nome: String) -> void:
	_oggetto.visible = false
	_intero.visible = false
	await _scatto(nome)


## Mette la camera a [param d] metri dalla superficie, lungo la direzione dell'oggetto.
func _piazza(d: float) -> void:
	var p: Array = PIAZZE[_arg.oggetto]
	var mira := _centro + (Vector3(-1.2, 0, 0) * minf(1.0, 4.0 / (d + 1.0)) if _arg.oggetto == "trave" else Vector3.ZERO)
	_camera.position = mira + (p[0] as Vector3).normalized() * (float(p[1]) + d)
	_camera.look_at(mira)


func _prova_foto() -> void:
	var distanze: Array = Array(String(_arg.distanze).split_floats(",")) if _arg.has("distanze") else DISTANZE
	for d: float in distanze:
		_piazza(d)
		var base := "foto_%s_%05.1f_" % [_arg.oggetto, d]
		for v: int in NOMI.size():
			await _disegna(v as Vista, base + NOMI[v])
			print("FOTO %s d=%.1f %s tri=%d ombre=%d draw=%d" % [_arg.oggetto, d, NOMI[v], _triangoli(0), _triangoli(1),
				get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)])
		await _vuoto(base + "vuoto")
	_materiale.set_shader_parameter(&"mostra_livelli", true)
	for d: float in DISTANZE_LIVELLI:
		_piazza(d)
		await _disegna(Vista.SCIVOLA, "livelli_%s_%05.1f" % [_arg.oggetto, d])
	get_tree().quit()


func _prova_carrellata() -> void:
	var n := int(_arg.fotogrammi)
	var da := float(_arg.get("da", "12"))
	var a := float(_arg.get("a", "3"))
	for i: int in n:
		_piazza(da * pow(a / da, float(i) / (n - 1)))
		var base := "carr_%s_%03d_" % [_arg.oggetto, i]
		for v: int in NOMI.size():
			await _disegna(v as Vista, base + NOMI[v])
			print("CARR %d %s tri=%d" % [i, NOMI[v], _triangoli(0)])
		await _vuoto(base + "vuoto")
	get_tree().quit()


## Stessa camera e stesso shader: si sposta solo la scelta del motore dello 0,2 % attorno allo scambio di un pezzo.
## Con lo scivolamento l'immagine deve restare uguale; senza, la differenza è lo scatto di oggi.
func _prova_scambi() -> void:
	var dati := _oggetto.dati
	var salto := dati.salto()
	for k: int in range(1, (dati.info.chiave as Array).size()):
		var bersaglio: MeshInstance3D = _oggetto.lontano if _oggetto.lontano else _oggetto.pezzi[0]
		_piazza(1.0)
		if k <= salto and _oggetto.lontano:
			bersaglio = _oggetto.pezzi[0]
			for p: MeshInstance3D in _oggetto.pezzi:
				if _distanza(p) < _distanza(bersaglio):
					bersaglio = p
		var mira := bersaglio.global_transform * (bersaglio.mesh as ArrayMesh).custom_aabb.get_center()
		var verso := (_camera.position - mira).normalized()
		var soglia := _k() * dati.chiave(k) * _oggetto.global_basis.get_scale().x * _oggetto.aggiorna(_k())
		var basso := 0.0
		var alto := soglia + 30.0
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
				await _disegna(m as Vista, "scambio_%s_%d_%s_%s" % [_arg.oggetto, k, NOMI[m], "prima" if lato > 0 else "dopo"],
					1.0 + SCARTO_SCAMBIO * lato)
				print("SCAMBIO %s k=%d %s lato=%d tri=%d dist=%.2f" % [_arg.oggetto, k, NOMI[m], lato, _triangoli(0), soglia])
	# passaggio pezzi -> mesh unica: stessa camera, si forza l'uno o l'altra
	_mostra(Vista.SCIVOLA)
	var passa := _oggetto.lontano.visibility_range_begin
	_camera.position = _oggetto.lontano.global_transform * (_oggetto.lontano.mesh as ArrayMesh).custom_aabb.get_center() + Vector3(0.45, 0.22, 1.0).normalized() * passa
	_camera.look_at(_centro)
	for lato: int in [-1, 1]:
		_oggetto.lontano.visibility_range_begin = passa * (1.0 + SCARTO_SCAMBIO * lato)
		await _scatto("scambio_%s_9_scivola_%s" % [_arg.oggetto, "prima" if lato > 0 else "dopo"])
		print("SCAMBIO %s pezzi/unica lato=%d tri=%d draw=%d dist=%.2f" % [_arg.oggetto, lato, _triangoli(0),
			get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), passa])
	get_tree().quit()


func _distanza(p: MeshInstance3D) -> float:
	var b := p.global_transform * OggettoScivolante.scatola(p)
	return _camera.position.clamp(b.position, b.end).distance_to(_camera.position)


## Due conti su un giro di camere: retri in vista (magenta: buchi oppure pieghe) e buchi veri (magenta che resta scoperto
## quando i retri non si disegnano, come nel gioco). Per la tecnica, gli stessi livelli senza scivolamento e il denso.
func _prova_crepe() -> void:
	var facce: Array[Shader] = [load("res://shaders/crepe.gdshader"), load("res://shaders/crepe_buchi.gdshader")]
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var n := int(_arg.fotogrammi)
	var raggio := _scatola_intera(_oggetto.dati).size.length() * 0.4 * _oggetto.global_basis.get_scale().x
	for v: int in 3:
		var retri := 0
		var buchi := 0
		var peggio := 0
		for i: int in n:
			var ang := i * 2.39996
			var d := 0.6 + 14.0 * pow(float(i) / n, 2.0)
			_camera.position = _centro + Vector3(cos(ang), 0.15 + 0.5 * sin(i * 1.3), sin(ang)).normalized() * (d + raggio)
			_camera.look_at(_centro)
			_oggetto.modo = OggettoScivolante.Modo.SCIVOLA if v == 0 else OggettoScivolante.Modo.SCATTO
			_oggetto.ritocco = BIAS_DENSO if v == 2 else 1.0
			var byte: Array[PackedByteArray] = []
			var foto: Array[Image] = []
			for f: Shader in facce:
				_materiale.shader = f
				_oggetto.dati.prepara(_materiale)
				_oggetto.aggiorna(_k())
				if v == 2 and _oggetto.lontano:
					_oggetto.lontano.visibility_range_begin = BIAS_DENSO
				for j: int in ASSESTAMENTO:
					await RenderingServer.frame_post_draw
				var img := get_viewport().get_texture().get_image()
				img.convert(Image.FORMAT_RGB8)
				foto.append(img)
				byte.append(img.get_data())
			var qui := 0
			for j: int in range(0, byte[0].size(), 3):
				if byte[0][j] > 200 and byte[0][j + 1] < 60:
					retri += 1
					qui += int(byte[1][j + 2] > 150) # si vede il cielo
			if qui > peggio:
				peggio = qui
				foto[0].save_png("%screpe_%s_%d.png" % [_arg.uscita, _arg.oggetto, v])
			buchi += qui
		print("CREPE %s gira=%s rotazione=%s %s: buchi veri %d pixel in %d viste (peggiore %d), retri in vista %d" % [
			_arg.oggetto, _arg.gira, _arg.rotazione, ["scivola", "scatto", "denso"][v], buchi, n, peggio, retri])
	get_tree().quit()


## Byte sulla scheda, e verso della binormale confrontato con quello che farebbe Godot (mikktspace).
func _prova_peso() -> void:
	var nostri := 0
	for m: MeshInstance3D in _oggetto.pezzi:
		nostri += DatiScivolanti.peso(m.mesh)
	var unica := DatiScivolanti.peso(_oggetto.lontano.mesh) if _oggetto.lontano else 0
	var t := float((_intero.mesh as ArrayMesh).surface_get_array_index_len(0)) / 3.0
	var godot := DatiScivolanti.peso(_intero.mesh)
	print("PESO %s tri=%d nostri=%.2f MB + unica %.2f MB = %.1f B/tri | Godot con LOD %.2f MB = %.1f B/tri (%d LOD)" % [_arg.oggetto, t,
		nostri / 1.0e6, unica / 1.0e6, (nostri + unica) / t, godot / 1.0e6, godot / t,
		(RenderingServer.mesh_get_surface(_intero.mesh.get_rid(), 0).get("lods", []) as Array).size()])
	for l: Dictionary in RenderingServer.mesh_get_surface(_intero.mesh.get_rid(), 0).get("lods", []):
		var larghi := 2 if (_intero.mesh as ArrayMesh).surface_get_array_len(0) <= 65536 else 4
		print("  LOD Godot: errore %.2f mm, %d triangoli" % [float(l.edge_length) * 1000.0, (l.index_data as PackedByteArray).size() / larghi / 3])
	var a := (_intero.mesh as ArrayMesh).surface_get_arrays(0)
	var st := SurfaceTool.new()
	st.create_from_arrays(a)
	st.generate_tangents()
	var b := st.commit_to_arrays()
	var pa: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ta: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]
	var tb: PackedFloat32Array = b[Mesh.ARRAY_TANGENT]
	if pa.size() == (b[Mesh.ARRAY_VERTEX] as PackedVector3Array).size():
		var concordi := 0
		var coseno := 0.0
		for i: int in pa.size():
			concordi += int(ta[i * 4 + 3] * tb[i * 4 + 3] > 0.0)
			coseno += ta[i * 4] * tb[i * 4] + ta[i * 4 + 1] * tb[i * 4 + 1] + ta[i * 4 + 2] * tb[i * 4 + 2]
		print("TANGENTI %s: segno concorde %.2f%%, coseno medio %.4f" % [_arg.oggetto, 100.0 * concordi / pa.size(), coseno / pa.size()])
	else:
		print("TANGENTI %s: numero di vertici diverso, %d e %d" % [_arg.oggetto, pa.size(), (b[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()])
	get_tree().quit()


func _prova_folla() -> void:
	_camera.position = Vector3(0, 1.7, 9)
	_camera.look_at(Vector3(0, 0.6, 0))
	for i: int in int(_arg.fotogrammi):
		_camera.position.z = 9.0 - 0.12 * i
		for v: Vista in [Vista.SCIVOLA, Vista.SCATTO, Vista.DENSO]:
			_folla.scorre = v == Vista.SCIVOLA
			_folla.denso = v == Vista.DENSO
			var t := _folla.aggiorna(_camera.position, _k())
			await _scatto("folla_%03d_%s" % [i, NOMI[v]])
			print("FOLLA %d %s tri=%d" % [i, NOMI[v], t])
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


## Stesso aspetto per lo shader che scivola e per quello normale: le texture del GLB se ci sono, altrimenti una grana.
func _vesti(m: ShaderMaterial) -> void:
	var trovate := 0
	for canale: String in ["colore", "normale", "orm"]:
		var p := "%s%s_%s.png" % [DATI, _arg.oggetto, canale]
		if FileAccess.file_exists(p) and _arg.prova != "crepe":
			var img := Image.load_from_file(p)
			img.generate_mipmaps(canale == "normale")
			m.set_shader_parameter(canale, ImageTexture.create_from_image(img))
			trovate += 1
	m.set_shader_parameter(&"con_texture", trovate == 3)
	if trovate < 3:
		m.set_shader_parameter(&"grana", _grana())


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
	# nella prova delle crepe i colori devono arrivare intatti: AgX spegne il magenta e il conteggio darebbe sempre 0
	ambiente.tonemap_mode = Environment.TONE_MAPPER_LINEAR if _arg.prova == "crepe" else Environment.TONE_MAPPER_AGX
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
