extends SceneTree
## Monta la cartella dei film dai file del repository, senza scaricare altro. Si lancia con:
##   Godot --headless --path <repo>/prototypes/wren-animazioni
##         -s res://prepara.gd -- dove=<cartella nuova>
## Non tocca il repository e non scrive in una cartella che contiene gia' qualcosa.
const WREN := "assets/art/3d/characters/wren/definitivo"
const SUOLI := "assets/art/environments/library3d"
const COPIE: Array[String] = ["project.godot", "regia.tscn", "regia.gd", "palco.gd", "gira.gd"]
## Superfici del palco; il legno dei pali ha la vena in verticale.
const GIRATI := {"granite_setts": false, "mortared_fieldstone": false, "pier_decking": true}

var _qui := ProjectSettings.globalize_path("res://").trim_suffix("/")
var _repo := _qui.get_base_dir().get_base_dir()
var _dove := ""
var _guasti: Array[String] = []
var _fatti := 0


func _initialize() -> void:
	for x in OS.get_cmdline_user_args():
		if x.begins_with("dove="):
			_dove = x.trim_prefix("dove=").replace("\\", "/").trim_suffix("/")
	if _dove == "" or not _dove.is_absolute_path():
		_guasti.append("serve dove=<percorso completo di una cartella nuova>")
	elif _piena(_dove):
		_guasti.append("la cartella non e' vuota: " + _dove)
	else:
		_monta()
	for g in _guasti:
		print("GUASTO: ", g)
	print("PRONTA: %s, %d file" % [_dove, _fatti] if _guasti.is_empty() else "FERMO")
	quit(0 if _guasti.is_empty() else 1)


func _monta() -> void:
	for f in COPIE:
		_copia(_qui.path_join(f), _dove.path_join(f))
	_cartella(_qui.path_join("anim"), _dove.path_join("anim"))
	var wren := _repo.path_join(WREN)
	_cartella(wren, _dove.path_join("wren"))
	_cartella(wren.path_join("shader"), _dove.path_join("wren/shader"))
	_cartella(wren.path_join("texture"), _dove.path_join("wren/texture"))
	for nome: String in GIRATI:
		_suolo(nome, GIRATI[nome])


func _piena(cartella: String) -> bool:
	var d := DirAccess.open(cartella)
	if d == null:
		return false
	d.include_hidden = true
	return not (d.get_files().is_empty() and d.get_directories().is_empty())


func _cartella(da: String, a: String) -> void:
	var nomi := DirAccess.get_files_at(da)
	if nomi.is_empty():
		_guasti.append("manca la cartella " + da)
	for n in nomi:
		if n.ends_with(".import"):
			_importa(da.path_join(n), a.path_join(n))
		else:
			_copia(da.path_join(n), a.path_join(n))


func _copia(da: String, a: String) -> void:
	if not _vero(da):
		return
	DirAccess.make_dir_recursive_absolute(a.get_base_dir())
	if DirAccess.copy_absolute(da, a) != OK:
		_guasti.append("copia non riuscita: " + a)
		return
	_fatti += 1


## Un file LFS non scaricato e' un testo di poche righe al posto del contenuto.
func _vero(percorso: String) -> bool:
	var f := FileAccess.open(percorso, FileAccess.READ)
	if f == null:
		_guasti.append("manca " + percorso)
		return false
	if f.get_buffer(24).get_string_from_ascii().begins_with("version https://git-lfs"):
		_guasti.append("da scaricare con git lfs pull: " + percorso)
		return false
	return true


## Tiene solo tipo e impostazioni di importazione: percorsi e codici sono quelli del gioco.
func _importa(da: String, a: String) -> void:
	var prima := ConfigFile.new()
	if prima.load(da) != OK:
		_guasti.append("non si legge " + da)
		return
	var dopo := ConfigFile.new()
	dopo.set_value("remap", "importer", prima.get_value("remap", "importer"))
	dopo.set_value("remap", "type", prima.get_value("remap", "type"))
	for k in prima.get_section_keys("params"):
		dopo.set_value("params", k, prima.get_value("params", k))
	DirAccess.make_dir_recursive_absolute(a.get_base_dir())
	if dopo.save(a) != OK:
		_guasti.append("non si scrive " + a)
		return
	_fatti += 1


## Dai due fogli della libreria (colore e altezza, normale e ruvidita') alle tre immagini del palco.
func _suolo(nome: String, girato: bool) -> void:
	var base := _repo.path_join(SUOLI).path_join(nome)
	var fogli: Array[Image] = []
	for fine: String in ["_albedo_height.webp", "_normal_rough.webp"]:
		if not _vero(base + fine):
			return
		var i := Image.load_from_file(base + fine)
		if i == null or i.is_empty():
			_guasti.append("non si legge " + base + fine)
			return
		i.convert(Image.FORMAT_RGBA8)
		if girato:
			i.rotate_90(COUNTERCLOCKWISE)
		fogli.append(i)
	var lati := fogli[0].get_size()
	var punti := fogli[1].get_data()
	var normale := PackedByteArray()
	var ruvido := PackedByteArray()
	normale.resize(lati.x * lati.y * 3)
	ruvido.resize(lati.x * lati.y)
	for k in lati.x * lati.y:
		var x := punti[k * 4]
		var y := punti[k * 4 + 1]
		# girando l'immagine girano anche le direzioni che contiene
		var u := 255 - y if girato else x
		var v := x if girato else y
		var n := Vector2(u, v) / 127.5 - Vector2.ONE
		normale[k * 3] = u
		normale[k * 3 + 1] = v
		normale[k * 3 + 2] = roundi((sqrt(maxf(0.0, 1.0 - n.length_squared())) + 1.0) * 127.5)
		ruvido[k] = punti[k * 4 + 3]
	fogli[0].convert(Image.FORMAT_RGB8)
	var colore := fogli[0]
	var rilievo := Image.create_from_data(lati.x, lati.y, false, Image.FORMAT_RGB8, normale)
	var opaco := Image.create_from_data(lati.x, lati.y, false, Image.FORMAT_L8, ruvido)
	var terra := _dove.path_join("terra")
	DirAccess.make_dir_recursive_absolute(terra)
	for c: Array in [[colore, "c"], [rilievo, "n"], [opaco, "a"]]:
		if (c[0] as Image).save_png("%s/%s_%s.png" % [terra, nome, c[1]]) != OK:
			_guasti.append("non si scrive il suolo " + nome)
			return
		_fatti += 1
