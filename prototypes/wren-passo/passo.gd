## Wren cammina su piano, scalini, salita e discesa; misura quanto lo scarpone entra nel terreno.
##   -- [nudo] [misure] [guardia] [foto=cartella]
extends Node3D
const VEL := 1.36
const RIALZO := 0.165
const PEDATA := 0.32
## Dove finisce ogni tratto del percorso (m).
const TRATTI := {
	2.6: "piano",
	5.4: "scale su",
	6.7: "pianerottolo",
	9.4: "scale giu",
	10.7: "piano 2",
	14.3: "salita",
	15.3: "cima",
	19.0: "discesa",
}
var wren: Node3D
var sk: Skeleton3D
var suola: Dictionary
var z := 0.0
var t := 0
var dati := {}
var peggio := {}
var foto := ""
var cam: Camera3D


func gradino(x: float) -> float:
	var saliti := clampf(floorf((x - 3.0) / PEDATA) + 1, 0, 6)
	var scesi := clampf(floorf((x - 7.0) / PEDATA) + 1, 0, 6)
	var rampa := clampf(x - 11.0, 0.0, 3.0) - clampf(x - 15.5, 0.0, 3.0)
	return RIALZO * (saliti - scesi) + rampa * tan(deg_to_rad(14))


func liscia(x: float) -> float:
	if x > 3.0 - PEDATA and x < 3.0 + 5 * PEDATA:
		return RIALZO * (x - 3.0 + PEDATA) / PEDATA
	if x >= 3.0 + 5 * PEDATA and x < 7.0:
		return RIALZO * 6
	if x >= 7.0 and x < 7.0 + 6 * PEDATA:
		return RIALZO * 6 * (1 - (x - 7.0) / (6 * PEDATA))
	return gradino(x)


func tratto(x: float) -> String:
	for fine: float in TRATTI:
		if x < fine:
			return TRATTI[fine]
	return "fine"


func corpo(f: Callable, strato: int, visibile: bool) -> void:
	var p := PackedVector3Array()
	var xs: Array[float] = []
	var x := -3.0
	while x < 23.0:
		xs.append(x)
		x += 0.04
	for i in 7:
		for s: float in [3.0 + i * PEDATA, 7.0 + i * PEDATA]:
			xs.append(s - 0.0005)
			xs.append(s + 0.0005)
	xs.sort()
	for i in xs.size() - 1:
		var a := Vector3(-1.5, f.call(xs[i]), xs[i])
		var b := Vector3(-1.5, f.call(xs[i + 1]), xs[i + 1])
		var l := Vector3(3, 0, 0)
		p.append_array([a, a + l, b, a + l, b + l, b])
	var c := StaticBody3D.new()
	c.collision_layer = strato
	var sh := CollisionShape3D.new()
	var cp := ConcavePolygonShape3D.new()
	cp.set_faces(p)
	cp.backface_collision = true
	sh.shape = cp
	c.add_child(sh)
	add_child(c)
	if visibile:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for v in p:
			st.add_vertex(v)
		st.generate_normals()
		var m := MeshInstance3D.new()
		m.mesh = st.commit()
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.55, 0.52, 0.47)
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.material_override = mat
		add_child(m)


func _ready() -> void:
	suola = JSON.parse_string(FileAccess.get_file_as_string("res://suola.json"))
	corpo(liscia, 1, false)
	corpo(gradino, 2, true)
	wren = (load("res://cammina.glb") as PackedScene).instantiate()
	add_child(wren)
	sk = wren.find_children("*", "Skeleton3D", true, false)[0]
	var an: AnimationPlayer = wren.find_children("*", "AnimationPlayer", true, false)[0]
	var nome := an.get_animation_list()[0]
	an.get_animation(nome).loop_mode = Animation.LOOP_LINEAR
	print("animazione ", nome, " ", an.get_animation(nome).length)
	an.play(nome)
	var args := OS.get_cmdline_user_args()
	var pl := FootPlanter.new()
	pl.step_mask = 2
	pl.follow_steps = true
	pl.max_raise = 0.6
	pl.max_drop = 0.6
	if "misure" in args:
		pl.sole_ahead = 0.209
		pl.sole_behind = 0.11
	if not "nudo" in args:
		sk.add_child(pl)
	if "guardia" in args:
		var g: SkeletonModifier3D = load("res://boot_guard.gd").new()
		g.ground_mask = 2
		sk.add_child(g)
	sk.skeleton_updated.connect(_misura)
	for a in args:
		if a.begins_with("foto="):
			foto = a.get_slice("=", 1)
			_luci()


func _mat(c: String, n := "", ruv := 0.75) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://testa/" + c)
	if n != "":
		m.normal_enabled = true
		m.normal_texture = load("res://testa/" + n)
	m.roughness = ruv
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _vesti() -> void:
	var abiti := _mat("abiti_colore.jpg", "abiti_normale.jpg", 0.85)
	var pelle := _mat("pelle_colore.jpg", "pelle_normale.jpg", 0.55)
	var cap := _mat("capelli_colore.png")
	cap.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	cap.alpha_scissor_threshold = 0.4
	cap.albedo_color = Color(0.55, 0.5, 0.48)
	var scuro := StandardMaterial3D.new()
	scuro.albedo_color = Color(0.09, 0.06, 0.045)
	for m: MeshInstance3D in wren.find_children("*", "MeshInstance3D", true, false):
		var x := String(m.name)
		var k: Material = abiti
		if x.begins_with("w_borsa") or x.begins_with("w_pendente"):
			k = _mat("accessori_colore.jpg", "accessori_normale.jpg")
		elif x.begins_with("wren_mano_dx"):
			k = _mat("mano_dx_colore.jpg", "mano_dx_normale.jpg", 0.55)
		elif x.begins_with("wren_mano_sx"):
			k = _mat("mano_sx_colore.jpg", "mano_sx_normale.jpg", 0.55)
		elif x.begins_with("wren_capelli"):
			k = cap
		elif x.begins_with("wren_occhio"):
			k = _mat("occhio_colore.jpg", "", 0.2)
		elif x.begins_with("wren_testa") or x.begins_with("wren_collo"):
			k = pelle
		elif x.begins_with("wren_cornea"):
			m.visible = false
		elif x.begins_with("wren_"):
			k = scuro
		m.material_override = k


func _luci() -> void:
	_vesti()
	DirAccess.make_dir_recursive_absolute(foto)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-48, 60, 0)
	s.shadow_enabled = true
	s.light_energy = 1.3
	s.light_color = Color(1, 0.94, 0.84)
	add_child(s)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color(0.62, 0.68, 0.76)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(0.75, 0.8, 0.9)
	e.environment.ambient_light_energy = 0.5
	e.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	add_child(e)
	cam = Camera3D.new()
	cam.fov = 26
	add_child(cam)


func _process(delta: float) -> void:
	z += VEL * delta
	t += 1
	wren.position = Vector3(0, liscia(z), z)
	if cam:
		cam.position = wren.position + Vector3(4.6, 1.0, 1.5)
		cam.look_at(wren.position + Vector3(0, 0.82, 0.35))
		if t % 2 == 0:
			_scatta()
	if z > 19.5:
		_fine()
		get_tree().quit()


func _scatta() -> void:
	var n := t
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%04d.jpg" % [foto, n], 0.92)


func _misura() -> void:
	if t < 20:
		return
	for q: String in ["L", "R"]:
		for b: String in ["foot", "toe"]:
			var i := sk.find_bone("DEF-%s.%s" % [b, q])
			var m := (
				sk.global_transform
				* sk.get_bone_global_pose(i)
				* sk.get_bone_global_rest(i).affine_inverse()
			)
			var giu := 0.0
			for p: Array in suola[q][b]:
				var w := m * Vector3(p[0], p[1], p[2])
				var d := gradino(w.z) - w.y
				# di lato contro l'alzata non e' affondare: conta solo se e' sotto anche accanto
				var accanto := gradino(w.z - 0.025)
				if gradino(w.z + 0.025) < gradino(w.z):
					accanto = maxf(accanto, gradino(w.z + 0.025))
				d = minf(d, accanto - w.y)
				giu = maxf(giu, d)
			var k := tratto(z) + "|" + b
			dati.get_or_add(k, []).append(giu * 1000)
			if giu * 1000 > float(peggio.get(k, [0, 0])[0]):
				peggio[k] = [snappedf(giu * 1000, 0.1), t]


func _fine() -> void:
	for k: String in dati:
		var a: Array = dati[k]
		a.sort()
		var sopra := 0
		for x: float in a:
			if x > 5:
				sopra += 1
		var riga := "%-20s max %5.1f mm (fot %d)  95%% %5.1f  sopra 5 mm %3d%%"
		var quota := int(100.0 * sopra / a.size())
		print(riga % [k, a[-1], peggio.get(k, [0, 0])[1], a[int(a.size() * .95)], quota])
