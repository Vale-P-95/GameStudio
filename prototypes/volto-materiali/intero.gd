extends "res://prova.gd"
## Personaggio intero di Wren in Godot: costo e memoria, con i capelli a parte.
##   -- foto      salva foto/intero_<distanza>.png
##   -- misura    scrive misure_intero.json

## corpo = senza capelli; taglio = capelli con alfa a taglio netto invece che sfumata; vuota = solo cielo e luci
const PROVE := ["intero", "corpo", "taglio", "vuota"]
const VISTE := ["primo", "gioco"]

var _capelli: Array[MeshInstance3D] = []
var _sfumati: ShaderMaterial
var _netti: ShaderMaterial
var _scheletro: Skeleton3D
var _tempo := 0.0


func _ready() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_scena()
	_luce("mezzogiorno")
	_distanza("gioco")
	await _aspetta(20)
	var memoria := {"vuota": _memoria()}
	_testa = (load("res://wren_intero.glb") as PackedScene).instantiate()
	add_child(_testa)
	_vesti()
	await _aspetta(20)
	memoria["senza_capelli"] = _memoria()
	_pettina()
	await _aspetta(20)
	memoria["intero"] = _memoria()
	_scheletro = _testa.find_children("*", "Skeleton3D", true, false)[0]
	var arg := OS.get_cmdline_user_args()
	if arg.size() and arg[0] == "misura":
		await _misura_intero(memoria)
	else:
		await _foto_intero()
	get_tree().quit()


func _memoria() -> Dictionary:
	return {
		"video":
		snappedf(
			(
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)
				/ 1048576.0
			),
			0.1
		),
		"texture":
		snappedf(
			(
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
				/ 1048576.0
			),
			0.1
		),
		"mesh":
		snappedf(
			(
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)
				/ 1048576.0
			),
			0.1
		),
	}


## La posa cambia a ogni fotogramma: cosi' nel conto entra anche lo scheletro, come in gioco.
func _process(delta: float) -> void:
	if _scheletro == null:
		return
	_tempo += delta
	for i in _scheletro.get_bone_count():
		var riposo := _scheletro.get_bone_rest(i).basis.get_rotation_quaternion()
		_scheletro.set_bone_pose_rotation(
			i, riposo * Quaternion(Vector3.RIGHT, sin(_tempo * 2.0 + i) * 0.004)
		)


func _con_mappe(colore: String, normale: String, ruvido := 0.7) -> StandardMaterial3D:
	var m := _std(Color.WHITE, ruvido)
	m.albedo_texture = _tex(colore)
	m.normal_enabled = true
	m.normal_texture = _tex(normale)
	return m


func _vesti() -> void:
	var pelle := _sh(
		"nostri/wren_pelle_viva.gdshader",
		{
			"colore": _tex("testa/pelle_colore.jpg"),
			"normale": _tex("testa/pelle_normale.jpg"),
			"rugosita": _tex("testa/pelle_rugosita.jpg"),
			"mappe": _tex("testa/wren_mappe.png"),
			"pori": _tex("HumanShaders/Resources/MicroDetail/skin_micro_nrm_ao.png")
		}
	)
	var occhio := _sh(
		"nostri/wren_occhio_vivo.gdshader", {"colore": _tex("testa/occhio_colore.jpg")}
	)
	var cornea := _sh("nostri/wren_cornea.gdshader", {})
	var abiti := _con_mappe("testa/abiti_colore.jpg", "testa/abiti_normale.jpg", 1.0)
	abiti.roughness_texture = _tex("testa/abiti_orm.jpg")
	abiti.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	abiti.cull_mode = BaseMaterial3D.CULL_DISABLED
	var ciglia := _std(Color(0.012, 0.008, 0.006).linear_to_srgb(), 0.6, 0.2)
	ciglia.cull_mode = BaseMaterial3D.CULL_DISABLED
	var ferro := _std(Color(0.30, 0.29, 0.28), 0.45)
	ferro.metallic = 1.0
	# un materiale per ogni superficie del pezzo; se sono meno, vale l'ultimo
	var tabella := {
		"wren_testa": [pelle],
		"wren_collo": [pelle],
		"wren_occhio": [occhio],
		"wren_cornea": [cornea],
		"wren_ciglia": [ciglia],
		"wren_caruncola": [_std(Color(0.66, 0.34, 0.28).linear_to_srgb(), 0.3)],
		"wren_bocca":
		[
			_std(Color(0.62, 0.52, 0.38).linear_to_srgb(), 0.18),
			_std(Color(0.38, 0.11, 0.095).linear_to_srgb(), 0.3)
		],
		"wren_mano_dx": [_con_mappe("testa/mano_dx_colore.jpg", "testa/mano_dx_normale.jpg", 0.55)],
		"wren_mano_sx": [_con_mappe("testa/mano_sx_colore.jpg", "testa/mano_sx_normale.jpg", 0.55)],
		"w_borsa":
		[
			_con_mappe("testa/accessori_colore.jpg", "testa/accessori_normale.jpg"),
			ferro,
			_std(Color(0.35, 0.24, 0.15), 0.6)
		],
		"w_": [abiti],
	}
	tabella["w_pendente"] = tabella["w_borsa"]
	for m in _pezzi():
		var x := String(m.name)
		if x.begins_with("wren_capelli"):
			_capelli.append(m)
			m.visible = false
			continue
		var chiave := ""
		for k: String in tabella:
			if x.begins_with(k) and k.length() > chiave.length():
				chiave = k
		if chiave == "":
			push_error("pezzo senza materiale: " + x)
			continue
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, tabella[chiave][mini(i, tabella[chiave].size() - 1)])
		if chiave in ["wren_ciglia", "wren_cornea"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _pettina() -> void:
	var mappe := {
		"colore": _tex("testa/capelli_colore.png"), "dati": _tex("testa/capelli_dati.jpg")
	}
	_sfumati = _sh("nostri/wren_capelli.gdshader", mappe)
	_netti = _sh("nostri/wren_capelli.gdshader", mappe)
	var taglio := Shader.new()
	taglio.code = _sfumati.shader.code.replace("depth_prepass_alpha", "alpha_to_coverage").replace(
		"0.0, 1.0);\n}\nfloat lobo",
		(
			"0.0, 1.0);\n\tALPHA_SCISSOR_THRESHOLD = 0.42;\n\tALPHA_ANTIALIASING_EDGE = 0.18;\n"
			+ "\tALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(colore, 0));\n}\nfloat lobo"
		)
	)
	assert("ALPHA_SCISSOR" in taglio.code)
	_netti.shader = taglio
	for m in _capelli:
		m.material_override = _sfumati
		m.visible = true


func _prova(v: String) -> void:
	_testa.visible = v != "vuota"
	for m in _capelli:
		m.visible = v != "corpo"
		m.material_override = _netti if v == "taglio" else _sfumati


func _foto_intero() -> void:
	DirAccess.make_dir_recursive_absolute("res://foto")
	for d: String in VISTE:
		_distanza(d)
		get_viewport().scaling_3d_scale = 0.25
		await _aspetta(50)
		get_viewport().scaling_3d_scale = 1.0
		await _aspetta(6)
		get_viewport().get_texture().get_image().save_png("res://foto/intero_%s.png" % d)
		print("foto ", d)


## Mediana di 240 fotogrammi, cinque giri alternati.
func _misura_intero(memoria: Dictionary) -> void:
	var vp := get_viewport().get_viewport_rid()
	var valori := {}
	for giro in 5:
		for d: String in VISTE:
			_distanza(d)
			for v: String in PROVE:
				_prova(v)
				await _aspetta(40)
				var t: Array[float] = []
				for i in 240:
					await RenderingServer.frame_post_draw
					t.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
				t.sort()
				valori.get_or_add(d + "|" + v, []).append(t[t.size() / 2])
	var esito := {
		"scheda": RenderingServer.get_video_adapter_name(),
		"schermo": str(get_viewport().size),
		"memoria_mib": memoria,
		"prove": []
	}
	for k: String in valori:
		var x: Array = valori[k]
		x.sort()
		esito.prove.append(
			{
				"distanza": k.get_slice("|", 0),
				"prova": k.get_slice("|", 1),
				"ms_mediana": snappedf(x[2], 0.001),
				"ms_min": snappedf(x[0], 0.001),
				"ms_max": snappedf(x[4], 0.001)
			}
		)
	var f := FileAccess.open("res://misure_intero.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(esito, " "))
	print(JSON.stringify(esito))
