class_name WrenMateriali
extends RefCounted
## Veste Wren con i materiali definitivi e li tiene al passo con le animazioni.
##
## Uso: `var m := WrenMateriali.new("res://wren"); m.vesti(wren)`, poi `m.segui(distanza)` a ogni fotogramma,
## dopo che ossa ed espressioni sono state aggiornate.

## Oltre questa distanza, in metri, la pelle passa al materiale senza diffusione: da 1,8 a 3 la diffusione sfuma da sola.
const PELLE_LONTANA := 3.0
## Distanze, in metri, da cui si usano le versioni leggere `_l1` e `_l2` del modello.
const LEGGERO := 4.0
const LONTANO := 14.0
## Le otto stoffe stanno in un foglio solo, due per riga: cuoio giacca, bracciale, stivali, lana farsetto, lino, lana calzoni, cordino, filo.
const STOFFE := Vector2i(2, 4)
## Strati di disegno 19 e 20: il corpo intero e la sua ombra leggera.
const STRATO_CORPO := 1 << 18
const STRATO_OMBRA := 1 << 19
const MASCHERA_SOLE := 0xFFFFF & ~STRATO_OMBRA
const MASCHERA_LANTERNE := 0xFFFFF & ~STRATO_CORPO
const CENTRO_TESTA := Vector3(0.0, 1.674, -0.002)
## Il foglio del corpo e' ritagliato a cio' che si vede: i pori ripetono meno volte sulla stessa misura di pelle.
const PORI_CORPO := 41.25
## Capo -> foglio di texture. Le maglie lontane hanno lo stesso nome con `_l2` in fondo.
const CAPI := {
	"wren_camicia": "camicia",
	"wren_calzoni": "calzoni",
	"wren_farsetto": "farsetto",
	"wren_giacca": "giacca",
	"wren_stivale": "stivali",
	"wren_bracciale": "accessori",
	"wren_cintura": "accessori",
}
## Lana e lino hanno una peluria che schiarisce il bordo in controluce; il cuoio no.
const PELURIA := {"camicia": 0.15, "calzoni": 0.45, "farsetto": 0.45}
const SENZA_OMBRA: PackedStringArray = ["wren_ciglia", "wren_cornea", "wren_sopracciglia", "wren_umido", "wren_occhio"]

var _cartella: String
var _comprimi := false
var _pezzi: Array[MeshInstance3D] = []
var _testa: Array[MeshInstance3D] = []
var _pelle: Dictionary = {}  # nome del pezzo -> [vicino, lontano]
var _occhi: Dictionary = {}  # "dx"/"sx" -> [occhio, cornea]
var _capelli: Array[ShaderMaterial] = []
var _scheletro: Skeleton3D
var _osso: int = -1
var _ombra: MeshInstance3D
var _con_l1 := {}  # pezzi che da 4 metri passano alla versione `_l1`; gli altri restano interi fino a 14
var _livello := ""
var _vicino := -1


## `comprimi`: BC7 al caricamento per le texture non importate da Godot. Serve per misurare la memoria, il primo avvio e' lento.
func _init(cartella: String, comprimi := false) -> void:
	_cartella = cartella
	_comprimi = comprimi


## Assegna i materiali a tutti i pezzi di `wren`, la scena nata da wren_intero.glb.
func vesti(wren: Node) -> void:
	_scheletro = wren.find_children("*", "Skeleton3D", true, false)[0]
	_osso = _osso_della_testa(wren)
	var materiali := _prepara()
	for m: MeshInstance3D in wren.find_children("*", "MeshInstance3D", true, false):
		var nome := String(m.name)
		if nome == "OmbraWren":  # serve solo a chi chiama ombra_leggera()
			_ombra = m
			m.visible = false
			continue
		var chiave := ""
		for k: String in materiali:
			if nome.begins_with(k) and k.length() > chiave.length():
				chiave = k
		if chiave == "":
			push_warning("Wren: pezzo senza materiale " + nome)
			continue
		_pezzi.append(m)
		m.set_meta("materiale", chiave)
		if nome.begins_with("wren_testa") and m.get_blend_shape_count() > 0:
			_testa.append(m)
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, materiali[chiave][mini(i, materiali[chiave].size() - 1)])
		for k: String in SENZA_OMBRA:
			if nome.begins_with(k):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if nome.ends_with("_l1"):
			_con_l1[nome.trim_suffix("_l1")] = true
	segui(0.0)


## Ombra leggera per lanterne e fuochi: la proietta `OmbraWren`, un pezzo solo e opaco. L'immagine di Wren non cambia.
## Il sole continua a usare il corpo intero, perche' in primo piano le ombre dei capelli sul viso si vedono.
## Le luci che la vogliono: `luce.shadow_caster_mask = WrenMateriali.MASCHERA_LANTERNE`; il sole: `MASCHERA_SOLE`.
func ombra_leggera() -> void:
	for m in _pezzi:
		m.layers = STRATO_CORPO
	var due_lati := StandardMaterial3D.new()  # colletto e risvolti sono aperti: da un lato solo l'ombra avrebbe dei buchi
	due_lati.cull_mode = BaseMaterial3D.CULL_DISABLED
	_ombra.material_override = due_lati
	_ombra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_ombra.layers = STRATO_OMBRA
	_ombra.visible = true


## Da chiamare a ogni fotogramma con la distanza della telecamera dal volto.
func segui(distanza: float) -> void:
	_scegli_livello("l0" if distanza < LEGGERO else "l1" if distanza < LONTANO else "l2")
	_scegli_pelle(distanza < PELLE_LONTANA)
	var mossa := _scheletro.get_bone_global_pose(_osso) * _scheletro.get_bone_global_rest(_osso).affine_inverse()
	for c in _capelli:
		c.set_shader_parameter("centro_testa", mossa * CENTRO_TESTA)
	for lato: String in _occhi:
		var chiusa := _espressione("eyeBlinkRight" if lato == "dx" else "eyeBlinkLeft")
		for m: ShaderMaterial in _occhi[lato]:
			m.set_shader_parameter("palpebra", chiusa)
		_occhi[lato][0].set_shader_parameter("volto", mossa.basis.orthonormalized())


func _espressione(nome: String) -> float:
	for m in _testa:
		if m.visible:
			var i := m.find_blend_shape_by_name(nome)
			return m.get_blend_shape_value(i) if i >= 0 else 0.0
	return 0.0


func _osso_della_testa(wren: Node) -> int:
	var occhio := wren.find_child("wren_occhio_dx", true, false) as MeshInstance3D
	var ossa: PackedInt32Array = occhio.mesh.surface_get_arrays(0)[Mesh.ARRAY_BONES]
	var pesi: PackedFloat32Array = occhio.mesh.surface_get_arrays(0)[Mesh.ARRAY_WEIGHTS]
	var piu := 0
	for i in 4:
		if pesi[i] > pesi[piu]:
			piu = i
	var legame := ossa[piu]
	var osso := occhio.skin.get_bind_bone(legame)
	if osso < 0:
		osso = _scheletro.find_bone(occhio.skin.get_bind_name(legame))
	while _e_un_occhio(osso):
		osso = _scheletro.get_bone_parent(osso)
	return osso


func _e_un_occhio(osso: int) -> bool:
	if osso < 0:
		return false
	var nome := _scheletro.get_bone_name(osso).to_lower()
	return "occhi" in nome or "eye" in nome


func _scegli_livello(livello: String) -> void:
	if livello == _livello:
		return
	_livello = livello
	for m in _pezzi:
		var nome := String(m.name)
		var suo := nome.right(2) if nome.ends_with("_l1") or nome.ends_with("_l2") else "l0"
		m.visible = suo == livello or livello == "l1" and suo == "l0" and not _con_l1.has(nome)
		# senza copia leggera: Godot sfoltisce i triangoli un po' prima, sugli stessi punti
		m.lod_bias = 0.5 if livello == "l1" and suo == "l0" else 1.0


func _scegli_pelle(vicino: bool) -> void:
	if int(vicino) == _vicino:
		return
	_vicino = int(vicino)
	for m in _pezzi:
		var chiave: String = m.get_meta("materiale")
		if _pelle.has(chiave):
			m.set_surface_override_material(0, _pelle[chiave][0 if vicino else 1])


func _prepara() -> Dictionary:
	var t := {}
	var volto := {
		"colore": _tex("volto_colore"), "normale": _tex("volto_normale"), "rugosita": _tex("volto_rugosita"),
		"mappe": _tex("wren_mappe"), "pori": _tex("skin_micro_nrm_ao"), "forza_pori": 0.2,
	}
	_pelle["wren_testa"] = [_sh("wren_pelle_viva", volto), _sh("wren_pelle_lontana", volto)]
	_pelle["wren_collo"] = _pelle["wren_testa"]
	for lato: String in ["dx", "sx"]:
		var mano := {
			"colore": _tex("mano_dx_colore"), "normale": _tex("mano_dx_normale"), "rugosita": _tex("mano_dx_rugosita"),
			"mappe": _tex("mano_dx_mappe"), "pori": _tex("skin_micro_nrm_ao"), "luce_vertici": true,
			"forza_pori": 0.15, "scala_pori": 45.0, "lucido": 1.0,
		}
		_pelle["wren_mano_" + lato] = [_sh("wren_pelle_viva", mano), _sh("wren_pelle_lontana", mano)]
		var occhio := _sh("wren_occhio", {"colore": _tex("occhio_colore"), "luce": _tex("luce_occhio_" + lato)})
		var cornea := _sh("wren_cornea", {})
		cornea.render_priority = -2
		_occhi[lato] = [occhio, cornea]
		t["wren_occhio_" + lato] = [occhio]
		t["wren_cornea_" + lato] = [cornea]
	for k: String in _pelle:
		t[k] = [_pelle[k][0]]
	var ciocche := _sh("wren_capelli", {"colore": _tex("capelli_colore")})
	ciocche.next_pass = _sh("wren_capelli_bordo", {"colore": _tex("capelli_colore")})
	_capelli = [ciocche, ciocche.next_pass]
	t["wren_capelli"] = [ciocche]
	var peli := _sh("wren_peli", {})
	peli.render_priority = -1
	t["wren_ciglia"] = [peli]
	t["wren_sopracciglia"] = [peli]
	var umido := _sh("wren_umido", {})
	umido.render_priority = -2
	t["wren_umido"] = [umido]
	var caruncola := _std(Color(0.21, 0.075, 0.055).linear_to_srgb(), 0.28, 0.45)
	caruncola.ao_enabled = true
	caruncola.ao_texture = _grigio(0.5)
	t["wren_caruncola"] = [caruncola]
	t["wren_bocca"] = [
		_sh("wren_bocca", {"tinta": Color(0.48, 0.44, 0.39), "ruvido": 0.3}), _sh("wren_bocca", {"tinta": Color(0.65, 0.37, 0.34), "ruvido": 0.3})
	]
	var pelle := {
		"colore": _tex("corpo_colore"), "normale": _tex("corpo_normale"), "rugosita": _tex("corpo_rugosita"),
		"mappe": _tex("corpo_mappe"), "pori": _tex("skin_micro_nrm_ao"), "forza_pori": 0.35, "scala_pori": PORI_CORPO,
		"rilievo": 1.0, "lucido": 1.0,
	}
	_pelle["wren_corpo"] = [_sh("wren_pelle_viva", pelle), _sh("wren_pelle_lontana", pelle)]
	t["wren_corpo"] = [_pelle["wren_corpo"][0]]
	var fogli := {}
	for capo: String in CAPI:
		var foglio: String = CAPI[capo]
		if not fogli.has(foglio):
			fogli[foglio] = _sh("wren_abiti", {
				"colore": _tex(foglio + "_colore"), "normale": _tex(foglio + "_normale"), "orm": _tex(foglio + "_orm"),
				"luce": _tex(foglio + "_luce"), "dettaglio": _strati("dettaglio"), "rilievo": _strati("normali"),
				"peluria": PELURIA.get(foglio, 0.0), "forza": 0.7 if foglio in ["stivali", "accessori"] else 1.0,
			})
		t[capo] = [fogli[foglio]]
	# fibbia, ardiglione e anelli: stesso foglio della cintura, ma sono ferro
	var ferro := _std(Color.WHITE, 1.0)
	ferro.albedo_texture = _tex("accessori_colore")
	ferro.normal_enabled = true
	ferro.normal_texture = _tex("accessori_normale")
	ferro.roughness_texture = _tex("accessori_orm")
	ferro.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	ferro.metallic = 1.0
	ferro.metallic_texture = _tex("accessori_orm")
	ferro.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	ferro.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	t["wren_fibbie"] = [ferro]
	return t


## Texture importata da Godot (BC7 e mipmap) se c'e', altrimenti il file cosi' com'e'.
func _tex(nome: String) -> Texture2D:
	var file := "%s/texture/%s.png" % [_cartella, nome]
	if ResourceLoader.exists(file):
		return load(file)
	var i := Image.load_from_file(file)
	i.generate_mipmaps()
	if _comprimi:
		i.compress(Image.COMPRESS_BPTC)
	return ImageTexture.create_from_image(i)


func _strati(fine: String) -> TextureLayered:
	var file := "%s/texture/stoffe_%s.png" % [_cartella, fine]
	if ResourceLoader.exists(file):
		return load(file)
	var foglio := Image.load_from_file(file)
	var lato := foglio.get_size() / STOFFE
	var im: Array[Image] = []
	for n in STOFFE.x * STOFFE.y:
		var i := foglio.get_region(Rect2i(Vector2i(n % STOFFE.x, n / STOFFE.x) * lato, lato))
		i.convert(Image.FORMAT_RGBA8)
		i.generate_mipmaps()
		if _comprimi:
			i.compress(Image.COMPRESS_BPTC)
		im.append(i)
	var t := Texture2DArray.new()
	t.create_from_images(im)
	return t


func _sh(nome: String, valori: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("%s/shader/%s.gdshader" % [_cartella, nome])
	for k: String in valori:
		m.set_shader_parameter(k, valori[k])
	return m


func _std(colore: Color, ruvido: float, riflesso := 0.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = colore
	m.roughness = ruvido
	m.metallic_specular = riflesso
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _grigio(v: float) -> Texture2D:
	var i := Image.create(4, 4, false, Image.FORMAT_L8)
	i.fill(Color(v, v, v))
	return ImageTexture.create_from_image(i)
