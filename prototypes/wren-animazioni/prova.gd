extends "res://regia.gd"
## Prove brevi: legge prova.json, un elenco di scene, e salva i fotogrammi in PNG.
## Ogni scena: nome, mossa, inq, da, a, [vecchio_sole], [file].
## Le pose ferme si danno con "pose": [numeri].
## Una sequenza: "seq": [[mossa, secondo iniziale, secondo finale], ...], "fps", "lento" (0.4 = rallentato);
## salva JPEG numerati e muove anche palpebre e occhi, se c'e' <mossa>_volto.json.

var _volto: VoltoVivo


func _ready() -> void:
	super()
	_volto = VoltoVivo.new(_testa, _sk)
	_scritta.visible = false
	Engine.max_fps = 30  # la scheda resta libera per chi usa il PC
	_gira_tutto()


func _process(_d: float) -> void:
	pass


func _gira_tutto() -> void:
	var elenco: Array = JSON.parse_string(FileAccess.get_file_as_string("res://prova.json"))
	var dove := ""
	for x in OS.get_cmdline_user_args():
		if x.begins_with("dove="):
			dove = x.trim_prefix("dove=")
	var sole: DirectionalLight3D = find_children("*", "DirectionalLight3D", true, false)[0]
	for s: Dictionary in elenco:
		if s.has("seq"):
			await _sequenza(s, "%s/%s" % [dove, s["nome"]])
			continue
		var mossa: String = s["mossa"]
		if s.has("file"):
			_mosse.erase(mossa)
			DirAccess.copy_absolute("res://anim/" + s["file"], "res://anim/%s.glb" % mossa)
		if mossa not in _mosse:
			_carica(mossa)
		sole.light_angular_distance = 0.5 if s.get("vecchio_sole", false) else 0.0
		sole.shadow_blur = 0.6 if s.get("vecchio_sole", false) else 1.2
		var cartella := "%s/%s" % [dove, s["nome"]]
		DirAccess.make_dir_recursive_absolute(cartella)
		var numeri: Array = s.get("pose", range(int(s.get("da", 0)), int(s.get("a", 0))))
		var prima := true
		for f in numeri:
			_lista = [[mossa, s["inq"], int(f) / 60.0, 1.0]]
			_mostra(0)
			if s.has("pose"):
				_ferma(mossa, s["inq"], int(f))
			for i in 4 if prima or s.has("pose") else 1:
				await RenderingServer.frame_post_draw
			prima = false
			get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [cartella, int(f)])
		print("SCENA FATTA ", s["nome"], " ", numeri.size())
	print("TUTTO FATTO")
	get_tree().quit()


## Una posa sola: la telecamera guarda il bacino di quella posa, non la media dei fotogrammi vicini.
func _ferma(mossa: String, inq: String, f: int) -> void:
	var c: Vector3 = _mosse[mossa]["anca"][f]
	var q: Array = INQ[inq]
	var ang := deg_to_rad(q[0])
	var dist: float = q[1] * 1.12
	var fuoco := Vector3(c.x, 0.0, c.z)
	_camera.position = fuoco + Vector3(sin(ang) * dist, q[2], cos(ang) * dist)
	_camera.look_at(fuoco + Vector3(0, q[3] + 0.08, 0))


func _sequenza(s: Dictionary, cartella: String) -> void:
	DirAccess.make_dir_recursive_absolute(cartella)
	var passo: float = s.get("lento", 1.0) / s.get("fps", 60.0)
	var n := 0
	for pezzo: Array in s["seq"]:
		var mossa: String = pezzo[0]
		if mossa not in _mosse:
			_carica(mossa)
		var volto := VoltoVivo.leggi("res://anim/%s_volto.json" % mossa)
		var t: float = pezzo[1]
		while t < pezzo[2] - 1e-6:
			_lista = [[mossa, s["inq"], t, 1.0]]
			_mostra(0)
			_volto.applica(volto, t)
			_materiali.segui(INQ[s["inq"]][1] - 0.4)
			for i in 6 if n == 0 else 1:
				await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.save_jpg("%s/%05d.jpg" % [cartella, n], 0.95)
			t += passo
			n += 1
	print("SCENA FATTA ", s["nome"], " ", n)
