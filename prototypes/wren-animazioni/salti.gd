extends "res://prova.gd"
## Salti di Wren su una banchina di prova: un varco da saltare in corsa e un bordo alto tre metri
## da cui scendere.
## Gravita' del gioco: 9,8, che in discesa vale 1,6 volte. Il salto lungo spinge a 3,2 m/s (il salto
## sul posto a 5) e in avanti segue salto_lungo_moto.json: rallenta all'arrivo e poi riprende.
## prova.json: nome, inq, fps, lento, "salto": salto_lungo o discesa,
## "seq": [[mossa, da, a], ...] in secondi.
const VARCO := 3.0
const ALTO := 3.0
const G := 9.8
const G_GIU := 9.8 * 1.6
const CORSIA := 14.0  # dove si scende, lontano dal varco
## stacco nella mossa, spinta verso l'alto, dislivello, velocita' prima, in volo e dopo,
## posto dello stacco
const SALTI := {
	"salto_lungo":
	{"t": 0.185, "su": 3.2, "giu": 0.0, "v": [6.023, 6.023, 6.023], "z": 0.0, "x": 0.0},
	"discesa": {"t": 0.46, "su": 1.2, "giu": ALTO, "v": [0.0, 1.5, 0.0], "z": -0.16, "x": CORSIA}
}
const VISTE := {
	"gioco": [156.0, 3.6, 1.95, 1.05, 50.0],
	"largo": [84.0, 6.4, 1.5, 0.7, 42.0],
	"fianco": [70.0, 5.2, 1.3, 1.05, 40.0],
	"davanti": [28.0, 5.2, 1.3, 1.0, 40.0]
}

var _strada: Array = []  # metri percorsi a ogni fotogramma del salto lungo


func _palco() -> void:
	_strada = (
		JSON
		. parse_string(FileAccess.get_file_as_string("res://anim/salto_lungo_moto.json"))["avanti"]
	)
	add_child(_camera)
	_camera.near = 0.05
	_accendi_sole()
	_accendi_cielo()
	var pietra := _suolo("granite_setts", 3.0)
	var muro := _suolo("mortared_fieldstone", 2.0)
	var legno := _suolo("pier_decking", 2.0)
	_pezzo(Vector3(90, 0.4, 120), Vector3(0, -ALTO - 0.2, 20), pietra)
	_pezzo(Vector3(60, ALTO - 0.2, 40), Vector3(0, -0.2 - (ALTO - 0.2) / 2.0, -20.05), muro)
	_pezzo(Vector3(60, 0.2, 40.05), Vector3(0, -0.1, -20.0), pietra)
	_pezzo(Vector3(12, ALTO - 0.2, 40), Vector3(0, -0.2 - (ALTO - 0.2) / 2.0, VARCO + 20.05), muro)
	_pezzo(Vector3(12, 0.2, 40.05), Vector3(0, -0.1, VARCO + 20.0), pietra)
	for i in 8:
		_pezzo(Vector3(0.26, 1.1, 0.26), Vector3(-3.4, 0.55, -1.0 - i * 3.2), legno)
		_pezzo(Vector3(0.26, 1.1, 0.26), Vector3(-3.4, 0.55, VARCO + 1.0 + i * 3.2), legno)
		_pezzo(Vector3(0.26, 1.1, 0.26), Vector3(CORSIA - 2.6, 0.55, -1.0 - i * 3.2), legno)
	RenderingServer.sub_surface_scattering_set_scale(0.010, 0.01)


func _volo(d: Dictionary) -> float:
	var cima: float = d["su"] ** 2 / (2.0 * G)
	return d["su"] / G + sqrt(2.0 * (cima + d["giu"]) / G_GIU)


## Dove sta Wren `t` secondi dopo lo stacco.
func _dove(d: Dictionary, t: float) -> Vector3:
	var volo := _volo(d)
	var z: float = (
		d["z"]
		+ d["v"][0] * minf(t, 0.0)
		+ d["v"][1] * clampf(t, 0.0, volo)
		+ d["v"][2] * maxf(t - volo, 0.0)
	)
	if d["giu"] == 0.0:
		z = d["z"] + _avanti(t + d["t"]) - _avanti(d["t"])
	var y := 0.0
	if t >= volo:
		y = -d["giu"]
	elif t > 0.0:
		var sale: float = d["su"] / G
		y = d["su"] * t - 0.5 * G * t * t
		if t > sale:
			y = d["su"] ** 2 / (2.0 * G) - 0.5 * G_GIU * (t - sale) ** 2
	return Vector3(d["x"], y, z)


## Metri percorsi `t` secondi dopo l'inizio della mossa; prima e dopo va alla velocita' della corsa.
func _avanti(t: float) -> float:
	var k := t * 60.0
	var ultimo := _strada.size() - 1
	if k <= 0.0:
		return t * SALTI["salto_lungo"]["v"][0]
	if k >= ultimo:
		return _strada[ultimo] + (k - ultimo) / 60.0 * SALTI["salto_lungo"]["v"][2]
	return lerpf(_strada[int(k)], _strada[mini(int(k) + 1, ultimo)], fmod(k, 1.0))


func _sequenza(s: Dictionary, cartella: String) -> void:
	DirAccess.make_dir_recursive_absolute(cartella)
	var d: Dictionary = SALTI[s["salto"]]
	var q: Array = VISTE[s["inq"]]
	var stacco := 0.0
	for pezzo: Array in s["seq"]:
		if pezzo[0] == s["salto"]:
			stacco += d["t"] - pezzo[1]
			break
		stacco += pezzo[2] - pezzo[1]
	print("volo ", _volo(d))
	var passo: float = s.get("lento", 1.0) / s.get("fps", 60.0)
	var n := 0
	var prima := 0.0
	for pezzo: Array in s["seq"]:
		var mossa: String = pezzo[0]
		if mossa not in _mosse:
			_carica(mossa)
		var an: Animation = _mosse[mossa]["an"]
		var volto := VoltoVivo.leggi("res://anim/%s_volto.json" % mossa)
		while n * passo - prima < pezzo[2] - pezzo[1] - 1e-6:
			var t := n * passo
			var tm: float = pezzo[1] + t - prima
			_posa(_sk, an, fmod(tm, an.length))
			_spada.visible = false
			_testa.position = _dove(d, t - stacco)
			_volto.applica(volto, tm)
			# la camera segue con dolcezza, come un operatore: non salta su e giu' con lui
			var fuoco := Vector3.ZERO
			var peso := 0.0
			for i in range(-12, 13):
				var w := exp(-0.5 * (i / 6.0) ** 2)
				var p := _dove(d, t - stacco + i * 0.03)
				p.y = minf(p.y * (0.55 if p.y > 0.0 else 1.0), p.y if p.y < 0.0 else 0.6)
				fuoco += p * w
				peso += w
			fuoco /= peso
			var ang := deg_to_rad(q[0])
			_camera.fov = q[4]
			_camera.position = fuoco + Vector3(sin(ang) * q[1], q[2], cos(ang) * q[1])
			_camera.look_at(fuoco + Vector3(0, q[3], 0))
			_materiali.segui(q[1] - 0.4)
			for i in 6 if n == 0 else 1:
				await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.save_jpg("%s/%05d.jpg" % [cartella, n], 0.95)
			n += 1
		prima += pezzo[2] - pezzo[1]
	print("SCENA FATTA ", s["nome"], " ", n)
