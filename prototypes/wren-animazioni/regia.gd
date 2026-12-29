extends "res://palco.gd"
## Le sei animazioni in un solo filmato, una inquadratura dopo l'altra.
## Si lancia con --write-movie --fixed-fps 60.
##   -- [salta=N]  un fotogramma ogni N, per provare la scena in poco tempo   [solo=mossa]
const PIANO := [
	["cammina", "gioco", 5, 1.0],
	["cammina", "fianco", 4, 1.0],
	["cammina", "fronte", 4, 1.0],
	["cammina", "busto", 3, 1.0],
	["corre", "gioco", 8, 1.0],
	["corre", "fianco", 7, 1.0],
	["corre", "fronte", 7, 1.0],
	["corre", "busto", 6, 1.0],
	["salta", "gioco", 1, 1.0],
	["salta", "fianco", 1, 1.0],
	["salta", "fronte", 1, 0.4],
	["capriola", "gioco", 1, 1.0],
	["capriola", "fianco", 1, 1.0],
	["capriola", "fianco", 1, 0.4],
	["colpo_leggero", "gioco", 1, 1.0],
	["colpo_leggero", "fronte", 1, 1.0],
	["colpo_leggero", "fianco", 1, 0.4],
	["colpo_pesante", "gioco", 1, 1.0],
	["colpo_pesante", "fronte", 1, 1.0],
	["colpo_pesante", "fianco", 1, 0.4]
]
const NOMI := {
	"cammina": "Camminata",
	"corre": "Corsa, 6 m/s",
	"salta": "Salto",
	"capriola": "Capriola",
	"colpo_leggero": "Colpo leggero",
	"colpo_pesante": "Colpo pesante",
	"fermo": "Fermo sul posto",
	"guarda": "Si guarda intorno",
	"giacca": "Si sistema la giacca",
	"spalle": "Scioglie spalla e collo"
}
const FERMO := 0.3
const AVVIO := 12

var _testa: Node3D
var _materiali: WrenMateriali
var _sk: Skeleton3D
var _spada: Node3D
var _mosse := {}
var _lista: Array = []
var _qui := 0
var _attesa := AVVIO  # si accorcia con avvio=N
var _passo := 1
var _inizio := 0
var _fatti := 0
var _scritta: Label


func _ready() -> void:
	var solo := ""
	var fino := 0
	for x in OS.get_cmdline_user_args():
		if x.begins_with("salta="):
			_passo = int(x.trim_prefix("salta="))
		elif x.begins_with("fino="):
			fino = int(x.trim_prefix("fino="))
		elif x.begins_with("avvio="):
			_attesa = int(x.trim_prefix("avvio="))
		elif x.begins_with("solo="):
			solo = x.trim_prefix("solo=")
	_palco()
	_testa = (load("res://wren/wren_intero.glb") as PackedScene).instantiate()
	add_child(_testa)
	_materiali = WrenMateriali.new("res://wren")
	_materiali.vesti(_testa)
	_sk = _testa.find_children("*", "Skeleton3D", true, false)[0]
	_spada = (load("res://anim/spada.glb") as PackedScene).instantiate()
	_testa.add_child(_spada)
	_scritta = Label.new()
	_scritta.position = Vector2(64, 48)
	_scritta.add_theme_font_size_override("font_size", 45)
	_scritta.add_theme_constant_override("outline_size", 11)
	_scritta.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55))
	var piano2d := CanvasLayer.new()
	add_child(piano2d)
	piano2d.add_child(_scritta)
	for r: Array in PIANO:
		if solo == "" or solo == r[0]:
			_prepara(r)
	print("fotogrammi ", _lista.size(), " avvio ", AVVIO)
	print("fotogrammi in tutto ", _quanti())
	if fino > 0:
		_lista = _lista.slice(0, fino * _passo)
	_mostra(0)


## Quanti fotogrammi ha il film completo, con tutte le mosse.
func _quanti() -> int:
	var tutti := 0
	for r: Array in PIANO:
		if r[0] not in _mosse:
			_carica(r[0])
		tutti += roundi(_durata(r) * 60.0)
	return tutti


func _durata(r: Array) -> float:
	var lunga: float = _mosse[r[0]]["an"].length
	return lunga * r[2] if r[0] in V else lunga / r[3] + 2.0 * FERMO


## Un filmato nero o tutto di un colore vuol dire che il disegno non funziona.
func _guarda() -> void:
	var im := get_viewport().get_texture().get_image()
	print("misura %dx%d" % [im.get_width(), im.get_height()])
	im.resize(32, 18, Image.INTERPOLATE_BILINEAR)
	var chiari: Array[float] = []
	for y in 18:
		for x in 32:
			chiari.append(im.get_pixel(x, y).get_luminance())
	chiari.sort()
	var buona := chiari[-30] > 0.15 and chiari[-30] - chiari[30] > 0.08
	print("immagine buona" if buona else "immagine vuota", " ", chiari[30], " ", chiari[-30])


func _leggi(percorso: String) -> Node:
	var st := GLTFState.new()
	var doc := GLTFDocument.new()
	doc.append_from_file(percorso, st)
	return doc.generate_scene(st, 60.0)


func _carica(mossa: String) -> void:
	var g := _leggi("res://anim/%s.glb" % mossa)
	var ap: AnimationPlayer = g.find_children("*", "AnimationPlayer", true, false)[0]
	var an := ap.get_animation(ap.get_animation_list()[0])
	var m := {"an": an, "spada": null, "anca": []}
	var anca := _sk.find_bone("DEF-hips")
	for f in roundi(an.length * 60.0) + 1:
		_posa(_sk, an, f / 60.0)
		m["anca"].append(_sk.get_bone_global_pose(anca).origin)
	var carta := "res://anim/%s.json" % mossa
	if FileAccess.file_exists(carta):
		var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(carta))
		var r: Array = dati["spada_al_fotogramma_0"]
		var b := Basis(
			Vector3(r[0][0], r[1][0], r[2][0]),
			Vector3(r[0][1], r[1][1], r[2][1]),
			Vector3(r[0][2], r[1][2], r[2][2])
		)
		_posa(_sk, an, 0.0)
		var mano := _sk.get_bone_global_pose(_sk.find_bone("DEF-hand.R"))
		m["spada"] = mano.affine_inverse() * Transform3D(b, Vector3(r[0][3], r[1][3], r[2][3]))
	_mosse[mossa] = m


func _prepara(r: Array) -> void:
	var mossa: String = r[0]
	if mossa not in _mosse:
		_carica(mossa)
	var lunga: float = _mosse[mossa]["an"].length
	var ciclo := mossa in V
	for f in roundi(_durata(r) * 60.0):
		var t := f / 60.0
		if not ciclo:
			t = clampf((t - FERMO) * r[3], 0.0, lunga)
		_lista.append([mossa, r[1], t, r[3]])


func _anca(mossa: String, t: float) -> Vector3:
	var a: Array = _mosse[mossa]["anca"]
	var c := Vector3.ZERO
	var peso := 0.0
	for i in range(-14, 15):
		var w := exp(-0.5 * (i / 6.0) ** 2)
		var x := t * 60.0 + i
		if mossa in V:
			x = fposmod(x, a.size() - 1.0)
		x = clampf(x, 0.0, a.size() - 1.001)
		c += (a[int(x)] as Vector3).lerp(a[int(x) + 1], x - floorf(x)) * w
		peso += w
	return c / peso


func _mostra(i: int) -> void:
	var r: Array = _lista[i]
	var mossa: String = r[0]
	var m: Dictionary = _mosse[mossa]
	var lunga: float = m["an"].length
	_posa(_sk, m["an"], fmod(r[2], lunga) if mossa in V else r[2])
	var avanti: float = V.get(mossa, 0.0) * r[2]
	_testa.position.z = avanti
	_spada.visible = m["spada"] != null
	if _spada.visible:
		var mano := _sk.get_bone_global_pose(_sk.find_bone("DEF-hand.R"))
		_spada.global_transform = _sk.global_transform * mano * (m["spada"] as Transform3D)
	var c := _anca(mossa, r[2])
	var fuoco := Vector3(c.x * 0.6, 0.0, avanti + (0.0 if mossa in V else c.z))
	if mossa == "salta":
		fuoco.y = maxf(0.0, (c.y - 1.0) * 0.6)
	var inq: Array = INQ[r[1]]
	var ang := deg_to_rad(inq[0])
	var dist: float = inq[1] * (1.2 if mossa.begins_with("colpo") else 1.0)
	_camera.fov = inq[4]
	_camera.position = fuoco + Vector3(sin(ang) * dist, inq[2], cos(ang) * dist)
	_camera.look_at(fuoco + Vector3(0, inq[3], 0))
	# la stessa versione del modello per tutta l'inquadratura: niente scambi a meta' mossa
	_materiali.segui(dist - 0.4)
	_scritta.text = NOMI.get(mossa, mossa) + ("  (rallentato)" if r[3] < 1.0 else "")


func _process(_delta: float) -> void:
	if _attesa > 0:
		_attesa -= 1
		return
	if _qui == 0:
		_guarda()
		_inizio = Time.get_ticks_msec()
	_qui += _passo
	_fatti += 1
	if _qui >= _lista.size():
		print("ms per fotogramma ", float(Time.get_ticks_msec() - _inizio) / _fatti)
		print("fine ", Time.get_ticks_msec())
		get_tree().quit()
		return
	_mostra(_qui)
