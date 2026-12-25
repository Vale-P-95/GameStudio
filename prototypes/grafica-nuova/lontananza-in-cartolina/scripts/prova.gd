# PROTOTYPE - NOT FOR PRODUCTION
## Prova automatica: stesse pose con disegno nativo, riferimento a risoluzione doppia e
## cartolina; poi moto continuo. Scrive immagini e `misure.json` in `uscita`.
## Argomenti dopo `--`: `--uscita=/percorso`, `--passi=N`, `--solo-fermo`.
extends Node3D

var uscita := "user://prova"
var passi := 24
var camera: Camera3D
var paese: Paesaggio
var lont: Lontananza
var misure := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--uscita="):
			uscita = a.get_slice("=", 1)
		if a.begins_with("--passi="):
			passi = int(a.get_slice("=", 1))
	DirAccess.make_dir_recursive_absolute(uscita)
	paese = Paesaggio.new()
	add_child(paese)
	camera = Camera3D.new()
	camera.fov = 70.0
	camera.near = 0.2
	camera.far = 2500.0
	add_child(camera)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_esegui.call_deferred()


## Posa del percorso: `avanti` metri verso nord, `giro` gradi.
func posa(avanti: float, giro: float = 0.0) -> void:
	var p := Vector3(0, 0, 230.0 - avanti)
	p.y = paese.quota(p.x, 230.0) + 24.0
	camera.position = p
	camera.rotation_degrees = Vector3(-9, giro, 0)


func _fotogramma() -> void:
	await RenderingServer.frame_post_draw


func _immagine(nome: String) -> void:
	get_viewport().get_texture().get_image().save_png(uscita.path_join(nome + ".png"))


func _conta(vista: Viewport) -> Dictionary:
	var rid := vista.get_viewport_rid()
	var d := {}
	for t: Array in [["", RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE], ["_ombre", RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]]:
		d["draw" + t[0]] = RenderingServer.viewport_get_render_info(rid, t[1], RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
		d["prim" + t[0]] = RenderingServer.viewport_get_render_info(rid, t[1], RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		d["ogg" + t[0]] = RenderingServer.viewport_get_render_info(rid, t[1], RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME)
	return d


func _vram() -> int:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)


## Secondi medi di orologio per fotogramma (solo per rapporti nel cloud).
func _cronometra(n: int) -> float:
	var t := Time.get_ticks_usec()
	for i in n:
		await _fotogramma()
	return (Time.get_ticks_usec() - t) / 1e6 / n


func _accendi(raggio: float, ss := 1.5) -> void:
	lont = Lontananza.new()
	lont.sovracampionamento = ss
	lont.camera = camera
	lont.raggio = raggio
	lont.fascia = raggio * 0.1
	add_child(lont)
	while not lont.pronta():
		lont.aggiorna()
		await _fotogramma()
	await _fotogramma()


func _spegni() -> void:
	lont.queue_free()
	lont = null
	await _fotogramma()
	await _fotogramma()


func _esegui() -> void:
	var vp := get_viewport()
	for i in 4:
		posa(0)
		await _fotogramma()
	misure["separati"] = paese.conta_separati
	misure["multimesh"] = paese.conta_multimesh
	misure["vram_nativo"] = _vram()
	var pose := {"a": [0.0, 0.0], "b": [20.0, 35.0], "c": [60.0, -70.0]}
	# Nativo e riferimento (2x) sulle pose ferme.
	for nome: String in pose:
		posa(pose[nome][0], pose[nome][1])
		await _fotogramma()
		await _fotogramma()
		_immagine("nativo_" + nome)
		misure["nativo_" + nome] = _conta(vp)
		vp.scaling_3d_scale = 2.0
		await _fotogramma()
		await _fotogramma()
		_immagine("rif_" + nome)
		vp.scaling_3d_scale = 1.0
	posa(0)
	await _fotogramma()
	misure["sec_nativo"] = await _cronometra(6)

	# Cartolina ferma, a tre raggi.
	for raggio: float in [150.0, 90.0, 250.0]:
		posa(0)
		await _accendi(raggio)
		var suff := "" if raggio == 150.0 else "_r%d" % int(raggio)
		for nome: String in (pose if raggio == 150.0 else {"a": 0}):
			posa(pose[nome][0], pose[nome][1])
			lont.invalida()
			while not lont.pronta():
				lont.aggiorna()
				await _fotogramma()
			await _fotogramma()
			_immagine("cart%s_%s" % [suff, nome])
			misure["cart%s_%s" % [suff, nome]] = _conta(vp)
		if raggio == 150.0:
			posa(0)
			lont.invalida()
			while not lont.pronta():
				lont.aggiorna()
				await _fotogramma()
			misure["vram_cartolina"] = _vram()
			misure["byte_cache"] = lont.cattura.byte_cache
			misure["dim_settore"] = [lont.vista.size.x, lont.vista.size.y]
			misure["sec_cartolina_ferma"] = await _cronometra(6)
			# Costo di ogni settore ridisegnato (camera invariata, settore forzato).
			var settori: Array = []
			var t0 := Time.get_ticks_usec()
			for k in lont.settori:
				lont._presi[k] = 0
				lont.aggiorna()
				await _fotogramma()
				settori.append(_conta(lont.vista))
			misure["sec_cartolina_aggiorna"] = (Time.get_ticks_usec() - t0) / 1e6 / lont.settori
			misure["settori"] = settori
			lont._mat.set_shader_parameter(&"mostra_settori", true)
			await _fotogramma()
			await _fotogramma()
			_immagine("settori_a")
			lont._mat.set_shader_parameter(&"mostra_settori", false)
			# Disocclusione forzata: cache ferma, camera avanti.
			lont.soglia_pixel = 1e9
			for m: float in [2.0, 8.0, 25.0]:
				posa(m)
				lont.aggiorna()
				await _fotogramma()
				await _fotogramma()
				_immagine("vecchia_%d" % int(m))
		await _spegni()
	# Densita' della cache: nitidezza contro memoria.
	for ss: float in [1.0, 2.0]:
		posa(0)
		await _accendi(150.0, ss)
		_immagine("ss%d_a" % int(ss * 10))
		misure["byte_cache_ss%d" % int(ss * 10)] = lont.cattura.byte_cache
		# Fermo e in sola rotazione non si ridisegna nulla.
		var prima_r := lont.ridisegni
		for i in 6:
			posa(0, i * 9.0)
			lont.aggiorna()
			await _fotogramma()
		misure["ridisegni_in_rotazione"] = lont.ridisegni - prima_r
		await _spegni()
	for m: float in [2.0, 8.0, 25.0]:
		posa(m)
		await _fotogramma()
		await _fotogramma()
		_immagine("nativo_m%d" % int(m))

	# Moto continuo: 0,1 m a fotogramma (6 m/s a 60 fps) e 0,5 m (30 m/s), con un po' di giro.
	for moto: Array in [["passo", 0.1], ["volo", 0.5]]:
		var nome: String = moto[0]
		posa(0)
		await _accendi(150.0)
		var serie: Array = []
		var prima := lont.ridisegni
		for i in passi:
			posa(i * moto[1], i * 0.25)
			var t0 := Time.get_ticks_usec()
			lont.aggiorna()
			await _fotogramma()
			var sec := (Time.get_ticks_usec() - t0) / 1e6
			_immagine("%s_cart_%02d" % [nome, i])
			var d := _conta(vp)
			d["sec"] = sec
			if lont.ultimo_settore >= 0:
				var s := _conta(lont.vista)
				for k: String in s:
					d["cache_" + k] = s[k]
			serie.append(d)
		misure[nome + "_cart"] = serie
		misure[nome + "_ridisegni"] = lont.ridisegni - prima
		await _spegni()
		serie = []
		for i in passi:
			posa(i * moto[1], i * 0.25)
			var t0 := Time.get_ticks_usec()
			await _fotogramma()
			var d := _conta(vp)
			d["sec"] = (Time.get_ticks_usec() - t0) / 1e6
			_immagine("%s_nativo_%02d" % [nome, i])
			serie.append(d)
		misure[nome + "_nativo"] = serie
	var f := FileAccess.open(uscita.path_join("misure.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(misure, "  "))
	f.close()
	print("fatto")
	get_tree().quit()
