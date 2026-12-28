extends Node3D
## Prova isolata dei materiali del volto di Wren: quattro versioni, quattro luci, tre distanze.
##   -- foto            salva foto/<luce>_<distanza>_<versione>.png
##   -- misura          scrive misure.json con millisecondi della scheda video e memoria
##   -- video           testa e luce che si muovono, versione dopo versione (con --write-movie)
##   -- foto=mezzogiorno,primo   solo le combinazioni che contengono queste parole

const VERSIONI := ["normale", "pelle_godot", "human_shaders", "nostra"]
const LUCI := ["mezzogiorno", "tramonto", "lanterna", "controluce"]
## distanza dal volto, angolo di vista verticale, altezza della mira
const DISTANZE := {
	"primo": [0.62, 26.0, 1.585],
	"dialogo": [1.5, 32.0, 1.52],
	"gioco": [3.2, 60.0, 1.35],
	"lontano": [14.0, 60.0, 1.2]
}

## Altezza del modello rispetto a 1,70 m: le inquadrature restano le stesse.
var _scala := 1.0
var _testa: Node3D
var _camera := Camera3D.new()
var _sole := DirectionalLight3D.new()
var _riempi := DirectionalLight3D.new()
var _lanterna := OmniLight3D.new()
var _ambiente := Environment.new()
var _cielo := ProceduralSkyMaterial.new()
var _mat := {}


func _tex(nome: String) -> Texture2D:
	return load("res://" + nome)


func _ready() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_testa = (load("res://testa/wren_testa.glb") as PackedScene).instantiate()
	add_child(_testa)
	_scena()
	_materiali()
	var arg := OS.get_cmdline_user_args()
	var modo: String = arg[0] if arg.size() else "foto"
	if modo.begins_with("foto"):
		await _foto(modo.get_slice("=", 1).split(",") if "=" in modo else PackedStringArray())
	elif modo == "misura":
		await _misura()
	elif modo == "video":
		await _video()
	get_tree().quit()


## Camera, luci e cielo, uguali per tutte le prove.
func _scena() -> void:
	add_child(_camera)
	for l: DirectionalLight3D in [_sole, _riempi]:
		add_child(l)
	_sole.shadow_enabled = true
	_sole.directional_shadow_max_distance = 8.0
	_sole.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sole.shadow_bias = 0.02
	_sole.shadow_normal_bias = 0.6
	_sole.light_angular_distance = 0.5
	_riempi.shadow_enabled = false
	add_child(_lanterna)
	_lanterna.shadow_enabled = true
	_lanterna.omni_range = 6.0
	_lanterna.light_size = 0.04
	_lanterna.shadow_bias = 0.03
	var we := WorldEnvironment.new()
	we.environment = _ambiente
	add_child(we)
	var sky := Sky.new()
	sky.sky_material = _cielo
	_ambiente.background_mode = Environment.BG_SKY
	_ambiente.sky = sky
	_ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_ambiente.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_ambiente.tonemap_mode = Environment.TONE_MAPPER_AGX


func _std(colore: Color, ruv: float, spec := 0.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = colore
	m.roughness = ruv
	m.metallic_specular = spec
	return m


func _sh(via: String, par: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://" + via)
	for k: String in par:
		m.set_shader_parameter(k, par[k])
	return m


func _materiali() -> void:
	var c := _tex("testa/pelle_colore.jpg")
	var n := _tex("testa/pelle_normale.jpg")
	var r := _tex("testa/pelle_rugosita.jpg")
	var mp := _tex("testa/wren_mappe.png")
	var a := StandardMaterial3D.new()
	a.albedo_texture = c
	a.normal_enabled = true
	a.normal_texture = n
	a.roughness_texture = r
	a.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	a.metallic_specular = 0.45
	a.ao_enabled = true
	a.ao_texture = mp
	a.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	var b: StandardMaterial3D = a.duplicate()
	b.subsurf_scatter_enabled = true
	b.subsurf_scatter_skin_mode = true
	b.subsurf_scatter_strength = 0.4
	b.subsurf_scatter_transmittance_enabled = true
	b.subsurf_scatter_transmittance_color = Color(0.9, 0.25, 0.12)
	b.subsurf_scatter_transmittance_depth = 0.02
	b.subsurf_scatter_transmittance_boost = 0.0
	var hs := "HumanShaders/Resources/"
	var o := _sh(
		"HumanShaders/skin_shader.gdshader",
		{
			"albedo": Color.WHITE,
			"texture_albedo": c,
			"roughness": 1.0,
			"specular": 0.6,
			"double_specularity": true,
			"texture_roughness": r,
			"metallic": 0.0,
			"metallic_texture_channel": Vector4(0, 1, 0, 0),
			"texture_normal": n,
			"normal_strength": 1.0,
			"use_micro_detail": true,
			"micro_detail_scale": 60.0,
			"micro_normal_strength": 0.25,
			"micro_ao_strength": 0.15,
			"texture_micro_detail": _tex(hs + "MicroDetail/skin_micro_nrm_ao.png"),
			"use_ambient_occlusion": true,
			"ambient_occlusion_texture": mp,
			"ao_strength": 0.5,
			"ao_block_light": 0.3,
			"use_subsurface_scattering": true,
			"use_noise": true,
			"subsurface_scattering_strength": 0.25,
			"skin_smoothness": 4.0,
			"skin_fallof_smoothness": 1.0,
			"lightwarp": _tex(hs + "lightwarp_skin1.tres"),
			"texture_sss_noise": _tex(hs + "InterleavedGradientNoise.png"),
			"translucency": true,
			"translucency_strength": 0.25,
			"texture_translucency": mp,
			"texture_translucency_color": _tex(hs + "translucency_gradient.tres"),
			"uv1_scale": Vector3.ONE,
			"uv2_scale": Vector3.ONE
		}
	)
	var d := _sh(
		"nostri/wren_pelle_viva.gdshader",
		{
			"colore": c,
			"normale": n,
			"rugosita": r,
			"mappe": mp,
			"pori": _tex(hs + "MicroDetail/skin_micro_nrm_ao.png")
		}
	)
	var occ := _tex("testa/occhio_colore.jpg")
	var ea := _std(Color.WHITE, 0.3, 0.35)
	ea.albedo_texture = occ
	var ec := _sh(
		"HumanShaders/eye_shader.gdshader",
		{
			"sclera_albedo": Color.WHITE,
			"iris_albedo": Color.WHITE,
			"sclera_albedo_texture": _tex("testa/occhio_sclera.png"),
			"iris_albedo_texture": _tex("testa/occhio_iride.png"),
			"sclera_normal_texture": _tex(hs + "Eye/eye_sclera_nrm.png"),
			"iris_normal_texture": _tex(hs + "Eye/eye_iris_nrm.png"),
			"normal_strength": 1.0,
			"iris_scale": 1.83,
			"roughness": 0.1,
			"specular": 0.6,
			"metallic": 0.0,
			"use_heightmap": true,
			"texture_heightmap": _tex(hs + "Eye/eye_iris_parallax.png"),
			"heightmap_scale": 16.0,
			"heightmap_flip": Vector2(1, 1),
			"subsurface_scattering": true,
			"subsurface_scattering_strength": 0.2,
			"uv1_scale": Vector3.ONE
		}
	)
	var ed := _sh("nostri/wren_occhio_vivo.gdshader", {"colore": occ})
	var cor := _std(Color.BLACK, 0.05)
	cor.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var cornea := _sh("nostri/wren_cornea.gdshader", {})
	_mat = {
		"normale": [a, ea, cor],
		"pelle_godot": [b, ea, cor],
		"human_shaders": [o, ec, null],
		"nostra": [d, ed, cornea]
	}
	# parti uguali in tutte le versioni
	var cap := _sh(
		"nostri/wren_capelli.gdshader",
		{"colore": _tex("testa/capelli_colore.png"), "dati": _tex("testa/capelli_dati.jpg")}
	)
	var ab := StandardMaterial3D.new()
	ab.albedo_texture = _tex("testa/abiti_colore.jpg")
	ab.normal_enabled = true
	ab.normal_texture = _tex("testa/abiti_normale.jpg")
	ab.roughness_texture = _tex("testa/abiti_orm.jpg")
	ab.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	ab.cull_mode = BaseMaterial3D.CULL_DISABLED
	var denti := _std(Color(0.62, 0.52, 0.38).linear_to_srgb(), 0.18)
	var carne := _std(Color(0.38, 0.11, 0.095).linear_to_srgb(), 0.3)
	var car := _std(Color(0.66, 0.34, 0.28).linear_to_srgb(), 0.3)
	var cig := _std(Color(0.012, 0.008, 0.006).linear_to_srgb(), 0.6, 0.2)
	cig.cull_mode = BaseMaterial3D.CULL_DISABLED
	for m in _pezzi():
		var x := String(m.name)
		if x.begins_with("wren_capelli"):
			m.material_override = cap
		elif x.begins_with("w_"):
			m.material_override = ab
		elif x.begins_with("wren_ciglia"):
			m.material_override = cig
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif x.begins_with("wren_caruncola"):
			m.material_override = car
		elif x.begins_with("wren_bocca"):
			for i in m.mesh.get_surface_count():
				m.set_surface_override_material(i, denti if i == 0 else carne)


func _pezzi() -> Array[MeshInstance3D]:
	var l: Array[MeshInstance3D] = []
	for m in _testa.find_children("*", "MeshInstance3D", true, false):
		l.append(m)
	return l


func _versione(v: String) -> void:
	for m in _pezzi():
		var x := String(m.name)
		if x == "wren_testa" or x == "wren_collo":
			m.material_override = _mat[v][0]
		elif x.begins_with("wren_occhio"):
			m.material_override = _mat[v][1]
		elif x.begins_with("wren_cornea"):
			m.visible = _mat[v][2] != null
			m.material_override = _mat[v][2]
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _luce(l: String) -> void:
	_lanterna.visible = l == "lanterna"
	_riempi.visible = l == "lanterna"
	_sole.visible = l != "lanterna"
	_ambiente.tonemap_exposure = 1.0
	match l:
		"mezzogiorno":
			_sole.light_color = Color(1.0, 0.955, 0.88)
			_sole.light_energy = 1.45
			_sole.rotation_degrees = Vector3(-52, 38, 0)
			_cielo_di(
				Color(0.25, 0.45, 0.80), Color(0.72, 0.80, 0.88), Color(0.34, 0.31, 0.27), 0.95
			)
		"tramonto":
			_sole.light_color = Color(1.0, 0.60, 0.30)
			_sole.light_energy = 1.6
			_sole.rotation_degrees = Vector3(-10, 62, 0)
			_cielo_di(
				Color(0.26, 0.33, 0.55), Color(0.95, 0.62, 0.42), Color(0.24, 0.19, 0.17), 0.62
			)
		"lanterna":
			_lanterna.light_color = Color(1.0, 0.62, 0.30)
			_lanterna.light_energy = 1.1
			_lanterna.position = Vector3(0.42, 1.38, 0.55)
			_riempi.light_color = Color(0.45, 0.58, 0.95)
			_riempi.light_energy = 0.10
			_riempi.rotation_degrees = Vector3(-40, -120, 0)
			_cielo_di(
				Color(0.03, 0.05, 0.12), Color(0.07, 0.09, 0.16), Color(0.02, 0.02, 0.03), 0.5
			)
			_ambiente.tonemap_exposure = 1.15
		"controluce":
			_sole.light_color = Color(1.0, 0.86, 0.66)
			_sole.light_energy = 2.6
			_sole.rotation_degrees = Vector3(-24, 158, 0)
			_cielo_di(
				Color(0.30, 0.44, 0.70), Color(0.88, 0.82, 0.74), Color(0.36, 0.32, 0.27), 0.85
			)


func _cielo_di(alto: Color, orizzonte: Color, terra: Color, forza: float) -> void:
	_cielo.sky_top_color = alto
	_cielo.sky_horizon_color = orizzonte
	_cielo.ground_horizon_color = orizzonte.lerp(terra, 0.5)
	_cielo.ground_bottom_color = terra
	_cielo.sun_angle_max = 3.0
	_ambiente.background_energy_multiplier = forza


func _distanza(d: String, giro := 14.0) -> void:
	var p: Array = DISTANZE[d]
	var a := deg_to_rad(giro)
	var mira := Vector3(0, p[2], 0.02) * _scala
	_camera.fov = p[1]
	_camera.near = 0.05
	_camera.position = (
		mira + Vector3(sin(a), 0.0 if d != "gioco" else 0.18, cos(a)) * float(p[0]) * _scala
	)
	_camera.look_at(mira)
	_sole.directional_shadow_max_distance = float(p[0]) + 1.0


func _aspetta(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func _foto(filtro: PackedStringArray) -> void:
	DirAccess.make_dir_recursive_absolute("res://foto")
	for l: String in LUCI:
		_luce(l)
		var cielo_pronto := false
		for d: String in DISTANZE:
			_distanza(d)
			for v: String in VERSIONI:
				var nome := "%s_%s_%s" % [l, d, v]
				if Array(filtro).any(func(f: String) -> bool: return f not in nome):
					continue
				_versione(v)
				# il cielo si ricalcola in piu' fotogrammi: senza attesa la prima foto di ogni luce resta al buio
				# l'attesa si disegna a un quarto di risoluzione, gli ultimi fotogrammi a piena
				get_viewport().scaling_3d_scale = 0.25
				await _aspetta(0 if cielo_pronto else 54)
				get_viewport().scaling_3d_scale = 1.0
				await _aspetta(6)
				cielo_pronto = true
				get_viewport().get_texture().get_image().save_png("res://foto/%s.png" % nome)
				print("foto ", nome)


## Mediana di 240 fotogrammi, tre giri alternati: cosi' il calore della scheda non premia chi viene prima.
func _misura() -> void:
	var esito := {
		"scheda": RenderingServer.get_video_adapter_name(),
		"schermo": str(get_viewport().size),
		"driver": str(OS.get_video_adapter_driver_info()),
		"prove": []
	}
	var vp := get_viewport().get_viewport_rid()
	_luce("mezzogiorno")
	var valori := {}
	for giro in 3:
		for d: String in DISTANZE:
			for l: String in ["mezzogiorno", "lanterna"]:
				_luce(l)
				_distanza(d)
				for v: String in VERSIONI + ["nostra_senza_capelli", "senza"]:
					_testa.visible = v != "senza"
					if v != "senza":
						_versione(v.get_slice("_senza", 0))
						for m in _pezzi():
							if String(m.name).begins_with("wren_capelli"):
								m.visible = "capelli" not in v
					await _aspetta(40)
					var t: Array[float] = []
					for i in 240:
						await RenderingServer.frame_post_draw
						t.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
					t.sort()
					valori.get_or_add("%s|%s|%s" % [d, l, v], []).append(t[t.size() / 2])
	for k: String in valori:
		var x: Array = valori[k]
		x.sort()
		esito.prove.append(
			{
				"distanza": k.get_slice("|", 0),
				"luce": k.get_slice("|", 1),
				"versione": k.get_slice("|", 2),
				"ms_mediana": snappedf(x[1], 0.001),
				"ms_min": snappedf(x[0], 0.001),
				"ms_max": snappedf(x[2], 0.001)
			}
		)
	esito.memoria_mib = snappedf(
		(
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)
			/ 1048576.0
		),
		0.1
	)
	esito.texture_mib = snappedf(
		(
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
			/ 1048576.0
		),
		0.1
	)
	var f := FileAccess.open("res://misure.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(esito, " "))
	print(JSON.stringify(esito))


func _video() -> void:
	var n := 0
	for v: String in VERSIONI:
		_versione(v)
		for i in 96:
			var t := i / 95.0
			_luce("tramonto")
			_sole.rotation_degrees = Vector3(-14, lerpf(-70, 160, t), 0)
			_testa.rotation.y = sin(t * TAU) * 0.55
			_distanza("primo", 0.0)
			await _aspetta(1)
			n += 1
