extends SceneTree
## Gira da solo i filmati delle animazioni di Wren. Si lancia con:
##   Godot --headless --path <questa cartella> -s res://gira.gd
## Prima importa, poi gira un secondo di prova: se qualcosa non va si ferma e lo dice.
## Non cancella nulla: ogni giro scrive in una cartella nuova, film/<data e ora>.
## Dopo "--": salta=N un fotogramma ogni N (prove senza scheda video), attesa=N secondi per passo.
const VERSIONE := "4.7.2"
const MOSSE: Array[String] = [
	"cammina", "corre", "salta", "capriola", "colpo_leggero", "colpo_pesante"
]
const FILE: Array[String] = [
	"regia.tscn",
	"regia.gd",
	"palco.gd",
	"wren/wren_materiali.gd",
	"wren/wren_intero.glb",
	"wren/texture/volto_colore.png",
	"wren/texture/stoffe_dettaglio.png.import",
	"wren/texture/stoffe_normali.png.import",
	"wren/shader/wren_pelle_viva.gdshader",
	"anim/spada.glb",
	"terra/granite_setts_c.png"
]
## Spazio libero che serve su disco (byte).
const SPAZIO := 4_000_000_000
## Oltre questi secondi di durata prevista non si parte: il PC serve anche ad altro.
const TROPPO := 2400.0
## La misura del monitor di Valerio (QHD).
const MISURA := "2560x1440"
const GUASTI: Array[String] = [
	"SCRIPT ERROR", "SHADER ERROR", "Failed loading", "Parse Error", "device lost", "DEVICE_LOST"
]

var _qui := ProjectSettings.globalize_path("res://")
var _dove := ""
var _righe: Array[String] = []
var _salta := 1
var _attesa := 1800.0


func _initialize() -> void:
	for x in OS.get_cmdline_user_args():
		if x.begins_with("salta="):
			_salta = maxi(1, int(x.trim_prefix("salta=")))
		elif x.begins_with("attesa="):
			_attesa = float(x.trim_prefix("attesa="))
	var ora := Time.get_datetime_string_from_system().replace(":", "-")
	_dove = _qui.path_join("film").path_join(ora)
	if DirAccess.make_dir_recursive_absolute(_dove) != OK:
		_fine("non posso scrivere in " + _dove)
		return
	_fine(_tutto())


## Fa tutto e restituisce il primo guasto, o una riga vuota.
func _tutto() -> String:
	var guasto := _controlla()
	if guasto != "":
		return guasto
	guasto = _lancia("importa", ["--headless", "--path", _qui, "--import"])
	if guasto != "":
		return guasto
	var fotogrammi := 60 if _salta == 1 else 2
	guasto = _gira("prova", "colpo_leggero", fotogrammi)
	if guasto != "":
		return "la prova di un secondo non e' riuscita: " + guasto
	var guasti: Array[String] = []
	for mossa in MOSSE:
		guasto = _gira(mossa, mossa, 0)
		if guasto != "":
			guasti.append("%s: %s" % [mossa, guasto])
	return "; ".join(guasti)


func _controlla() -> String:
	var v := Engine.get_version_info()
	_scrivi("Godot %s, %s" % [v["string"], OS.get_processor_name()])
	if not String(v["string"]).begins_with(VERSIONE):
		return "serve Godot %s" % VERSIONE
	for f in FILE:
		if not FileAccess.file_exists("res://" + f):
			return "manca il file " + f
	var cartella := DirAccess.open(_dove)
	var libero := cartella.get_space_left()
	_scrivi("spazio libero %.1f GB" % (libero / 1e9))
	if libero < SPAZIO:
		return "servono almeno %.0f GB liberi" % (SPAZIO / 1e9)
	return ""


func _gira(nome: String, mossa: String, fino: int) -> String:
	var film := _dove.path_join(nome + ".ogv")
	var argomenti: Array[String] = [
		"--path",
		_qui,
		"res://regia.tscn",
		"--audio-driver",
		"Dummy",
		"--resolution",
		MISURA,
		"--write-movie",
		film,
		"--fixed-fps",
		"60",
		"--",
		"solo=" + mossa,
		"salta=%d" % _salta
	]
	if _salta > 1:
		argomenti.append("avvio=2")
	if fino > 0:
		argomenti.append("fino=%d" % fino)
	var guasto := _lancia(nome, argomenti)
	if guasto != "":
		return guasto
	var registro := FileAccess.get_file_as_string(_dove.path_join(nome + ".log"))
	guasto = _manca(registro)
	if guasto != "":
		return guasto
	var peso := FileAccess.get_size(film)
	_scrivi("  %s.ogv, %.0f MB" % [nome, peso / 1e6])
	if peso < 100_000:
		return "il filmato e' vuoto"
	if nome == "prova":
		return _prevede(registro)
	return ""


## Quello che il registro di un film riuscito deve dire.
func _manca(registro: String) -> String:
	if "immagine buona" not in registro:
		return "l'immagine e' vuota o quasi nera"
	if "misura " + MISURA not in registro:
		return "il filmato non e' a " + MISURA
	if "\nfine " not in registro:
		return "il filmato non e' arrivato in fondo"
	return ""


## Dal tempo per fotogramma della prova dice quanto dura tutto il resto.
func _prevede(registro: String) -> String:
	var ms := _numero(registro, "ms per fotogramma ")
	var tutti := _numero(registro, "fotogrammi in tutto ")
	if ms <= 0.0 or tutti <= 0.0:
		return "mancano i tempi della prova"
	var durata := ms * tutti / _salta / 1000.0 + 20.0 * MOSSE.size()
	_scrivi(
		"prova riuscita: %.0f ms per fotogramma, restano circa %.1f minuti" % [ms, durata / 60.0]
	)
	if _salta == 1 and durata > TROPPO:
		return "ci vorrebbe troppo, piu' di %.0f minuti" % (TROPPO / 60.0)
	return ""


func _numero(testo: String, prima: String) -> float:
	var i := testo.find(prima)
	return testo.substr(i + prima.length(), 16).to_float() if i >= 0 else 0.0


## Lancia Godot, aspetta, e legge il registro. Restituisce il guasto o una riga vuota.
func _lancia(nome: String, argomenti: Array[String]) -> String:
	var registro := _dove.path_join(nome + ".log")
	var completi: Array[String] = ["--log-file", registro]
	completi.append_array(argomenti)
	var inizio := Time.get_ticks_msec()
	var pid := OS.create_process(OS.get_executable_path(), completi)
	if pid <= 0:
		return "Godot non parte"
	while OS.is_process_running(pid):
		OS.delay_msec(200)
		if Time.get_ticks_msec() - inizio > _attesa * 1000.0:
			OS.kill(pid)
			return "fermato dopo %.0f secondi" % _attesa
	var uscita := OS.get_process_exit_code(pid)
	_scrivi("%s: %.0f s" % [nome, (Time.get_ticks_msec() - inizio) / 1000.0])
	if uscita != 0:
		return "uscita con codice %d, vedi %s.log" % [uscita, nome]
	var testo := FileAccess.get_file_as_string(registro)
	for g in GUASTI:
		if g in testo:
			return "%s, vedi %s.log" % [g, nome]
	return ""


func _scrivi(riga: String) -> void:
	print(riga)
	_righe.append(riga)
	if _dove == "":
		return
	var f := FileAccess.open(_dove.path_join("esito.txt"), FileAccess.WRITE)
	if f != null:
		f.store_string("\n".join(_righe) + "\n")


func _fine(guasto: String) -> void:
	_scrivi("RIUSCITO" if guasto == "" else "FERMO: " + guasto)
	_scrivi("cartella: " + _dove)
	quit(0 if guasto == "" else 1)
