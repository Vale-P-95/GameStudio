extends "res://prova.gd"
## Passaggio Farm_Watering -> Walk_Carry con partenza dedicata e piedi agganciati (IK a due ossa).
## Argomenti dopo "--": "prima" = il vecchio crossfade da 0,2 s; senza = la versione nuova.
## La misura è la stessa nei due casi.

const AVVICINA := 0.22      # s: convergenza del piede prima dell'appoggio
const P0 := 0.12            # fase di Walk_Carry da cui parte il passo
const T_POSA := 0.6         # s: sfumatura di busto e braccia
const T_RITMO := 0.8        # s: avvio graduale di passo e traslazione
const APPOGGIO := {"L": [1.975, 1.23], "R": [0.975, 0.23]}   # fasi (s) con la punta a terra

var prima_versione := false
var cammina := false
var posa_a: Array = []      # posa finale di Watering (locale, per osso)
var anim: Animation
var fase := P0
var x_radice := 0.0
var piede := {}
var atterra := {}           # punta di Walk_Carry (relativa al corpo) nell'istante di appoggio
var abbasso := 0.0
var abbasso_max := 0.0
var tempo_walk := 0.0
var prec := {}
var cartella := ""           # "salva=<cartella>": scrive i fotogrammi anche se la finestra non viene ridisegnata
var numero := 0
var m := {"punta": [], "punta02": [], "punta_avvio": [], "tallone": [], "rot_gamba": 0.0, "acc_gamba": 0.0}
var rot_prec := {}
var vel_prec := {}


func _ready() -> void:
	prima_versione = "prima" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("salva="):
			cartella = a.trim_prefix("salva=")
	super()
	anim = player.get_animation("Walk_Carry_Loop")
	for l in ["L", "R"]:
		_posa_walk(APPOGGIO[l][0])
		atterra[l] = _pos("DEF-toe." + l) - corpo.global_position
	scritta.position.x = 184
	indice = 2
	_avanti()
	player.advance(0.0)
	precedenti = _pose()


func _ss(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * x * (x * (6.0 * x - 15.0) + 10.0)


func _leggi_posa() -> Array:
	var r := []
	for i in scheletro.get_bone_count():
		r.append([scheletro.get_bone_pose_position(i), scheletro.get_bone_pose_rotation(i)])
	return r


func _posa_walk(t: float) -> void:
	for tr in anim.get_track_count():
		var i := scheletro.find_bone(str(anim.track_get_path(tr).get_concatenated_subnames()))
		if anim.track_get_type(tr) == Animation.TYPE_ROTATION_3D:
			scheletro.set_bone_pose_rotation(i, anim.rotation_track_interpolate(tr, t))
		elif anim.track_get_type(tr) == Animation.TYPE_POSITION_3D:
			scheletro.set_bone_pose_position(i, anim.position_track_interpolate(tr, t))


func _g(nome: String) -> Transform3D:
	return scheletro.global_transform * scheletro.get_bone_global_pose(_osso(nome))


func _rot(nome: String) -> Quaternion:
	return _g(nome).basis.get_rotation_quaternion()


func _imposta_rot(nome: String, q: Quaternion) -> void:
	var i := _osso(nome)
	var g := scheletro.global_transform * scheletro.get_bone_global_pose(scheletro.get_bone_parent(i))
	scheletro.set_bone_pose_rotation(i, g.basis.get_rotation_quaternion().inverse() * q)


func _in_appoggio(l: String) -> bool:
	var a: float = APPOGGIO[l][0]
	var b: float = APPOGGIO[l][1]
	var f := fmod(fase, anim.length)
	return f >= a and f < b if a < b else f >= a or f < b


func _inizia_cammino() -> void:
	cammina = true
	posa_a = _leggi_posa()
	for l in ["L", "R"]:
		piede[l] = {"a_terra": true, "blocco": _g("DEF-toe." + l).origin, "rot": _rot("DEF-foot." + l),
			"d_pos": Vector3.ZERO, "d_rot": Quaternion.IDENTITY, "da": fase, "dur": 0.0, "primo": true}


func _passo() -> void:
	tempo_walk += DT
	var ritmo := _ss(tempo_walk / T_RITMO)
	fase += DT * ritmo
	corpo.position += direzione * velocita * ritmo * DT
	# il peso si sposta sul piede d'appoggio (sinistro) prima che il destro si stacchi
	corpo.position.x = 0.09 * _ss(tempo_walk / 0.9)
	var ft := fmod(fase, anim.length)

	# 1. dove vuole stare il piede secondo il solo Walk_Carry
	_posa_walk(ft)
	var clip := {}
	for l in ["L", "R"]:
		clip[l] = [_g("DEF-toe." + l).origin, _rot("DEF-foot." + l)]

	# 2. busto e braccia: sfumatura dalla posa finale di Watering
	var w := _ss(tempo_walk / T_POSA)
	var posa_b := _leggi_posa()
	for i in scheletro.get_bone_count():
		scheletro.set_bone_pose_position(i, (posa_a[i][0] as Vector3).lerp(posa_b[i][0], w))
		scheletro.set_bone_pose_rotation(i, (posa_a[i][1] as Quaternion).slerp(posa_b[i][1], w))

	# 3. bersagli dei piedi
	var bersaglio := {}
	for l in ["L", "R"]:
		var p: Dictionary = piede[l]
		var giu := _in_appoggio(l)
		var k := _ss((fase - p.da) / p.dur) if p.dur > 0.0 else 0.0
		var punta: Vector3 = p.blocco if p.a_terra else (clip[l][0] as Vector3) + (p.d_pos as Vector3) * (1.0 - k)
		var manca := fposmod(APPOGGIO[l][0] - fase, anim.length)
		if not p.a_terra and manca < AVVICINA:
			# negli ultimi istanti il piede punta dritto al punto d'appoggio, senza strisciarci sopra
			var meta: Vector3 = corpo.global_position + direzione * velocita * manca + atterra[l]
			var h := _ss(1.0 - manca / AVVICINA)
			punta.x = lerpf(punta.x, meta.x, h)
			punta.z = lerpf(punta.z, meta.z, h)
		var rot: Quaternion
		if p.a_terra:
			# piede sinistro in partenza: ruota attorno alla punta verso il passo; il destro resta fermo
			if p.primo:
				rot = (p.rot as Quaternion).slerp(clip[l][1], _ss(tempo_walk / 0.5)) if l == "L" else p.rot
			else:
				rot = (p.d_rot as Quaternion).slerp(Quaternion.IDENTITY, _ss((fase - p.da) / 0.15)) * clip[l][1]
		else:
			rot = (p.d_rot as Quaternion).slerp(Quaternion.IDENTITY, k) * clip[l][1]
		if p.a_terra and not giu:       # stacco
			p.a_terra = false
			p.d_pos = punta - (clip[l][0] as Vector3)
			p.d_rot = rot * (clip[l][1] as Quaternion).inverse()
			p.da = fase
			p.dur = 0.65 if p.primo else 0.35
			p.primo = false
		elif not p.a_terra and giu:     # appoggio
			p.a_terra = true
			p.blocco = Vector3(punta.x, clampf(punta.y, suolo["DEF-toe." + l] - 0.008, suolo["DEF-toe." + l] + 0.005), punta.z)
			p.d_rot = rot * (clip[l][1] as Quaternion).inverse()
			p.da = fase
			punta = p.blocco
		var off: Vector3 = scheletro.get_bone_pose_position(_osso("DEF-toe." + l))
		bersaglio[l] = [punta - Basis(rot) * off, rot]

	# 4. se una gamba non arriva, abbassa appena il bacino (mai gambe tese di scatto)
	var serve := 0.0
	for l in ["L", "R"]:
		var h := _g("DEF-thigh." + l).origin
		var lun := (_g("DEF-shin." + l).origin - h).length() + (_g("DEF-foot." + l).origin - _g("DEF-shin." + l).origin).length()
		var d: Vector3 = bersaglio[l][0] - h
		var orizz := Vector2(d.x, d.z).length()
		var alt := sqrt(maxf(pow(lun * 0.995, 2) - orizz * orizz, 0.0))
		serve = maxf(serve, -d.y - alt)
	abbasso = lerpf(abbasso, serve, 0.35 if serve > abbasso else 0.08)
	abbasso_max = maxf(abbasso_max, abbasso)
	if abbasso > 0.0:
		var i := _osso("DEF-hips")
		var g := scheletro.global_transform * scheletro.get_bone_global_pose(scheletro.get_bone_parent(i))
		scheletro.set_bone_pose_position(i, scheletro.get_bone_pose_position(i) + g.basis.inverse() * Vector3(0, -abbasso, 0))

	# 5. IK a due ossa, con il ginocchio piegato nella direzione della posa animata
	for l in ["L", "R"]:
		var t: Vector3 = bersaglio[l][0]
		var h := _g("DEF-thigh." + l).origin
		var k0 := _g("DEF-shin." + l).origin
		var a0 := _g("DEF-foot." + l).origin
		var l1 := (k0 - h).length()
		var l2 := (a0 - k0).length()
		var d := clampf((t - h).length(), absf(l1 - l2) + 0.01, (l1 + l2) * 0.998)
		var u := (t - h).normalized()
		var polo := (k0 - h) - (a0 - h).normalized() * (k0 - h).dot((a0 - h).normalized())
		polo = (polo.normalized() + Vector3(0, 0, 0.6)).normalized()
		polo = (polo - u * polo.dot(u)).normalized()
		var x := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
		var k1 := h + u * x + polo * sqrt(maxf(l1 * l1 - x * x, 0.0))
		_imposta_rot("DEF-thigh." + l, Quaternion((k0 - h).normalized(), (k1 - h).normalized()) * _rot("DEF-thigh." + l))
		var a1 := _g("DEF-foot." + l).origin
		var k2 := _g("DEF-shin." + l).origin
		_imposta_rot("DEF-shin." + l, Quaternion((a1 - k2).normalized(), (h + u * d - k2).normalized()) * _rot("DEF-shin." + l))
		_imposta_rot("DEF-foot." + l, bersaglio[l][1])


func _inquadra() -> void:
	var c := Vector3(corpo.global_position.x * 0.5, 0.86, corpo.global_position.z)
	camera.fov = 38
	camera.position = c + Vector3(3.1, 0.75, 1.25)
	camera.look_at(c)


func _process(_delta: float) -> void:
	if indice >= SEQUENZA.size():
		return
	if cartella != "":
		RenderingServer.force_draw()
		get_viewport().get_texture().get_image().save_png("%s/f%08d.png" % [cartella, numero])
		numero += 1
	var nome: String = SEQUENZA[indice][0]
	var walk := nome == "Walk_Carry_Loop"
	t_clip += DT
	if walk and not prima_versione:
		if not cammina:
			_inizia_cammino()
		_passo()
	else:
		player.advance(DT)
		if walk:
			corpo.position += direzione * velocita * minf(t_clip / BLEND, 1.0) * DT
	scritta.text = ("PRIMA: crossfade 0,2 s" if prima_versione else "DOPO: partenza con piedi agganciati") + "\n" + nome
	_misura(walk)
	_inquadra()
	if t_clip >= (SEQUENZA[indice][1] if not walk else 4.5):
		if walk:
			_fine()
			indice = SEQUENZA.size()
		else:
			_avanti()
			scritta.text = ""


func _misura(walk: bool) -> void:
	for p in ["DEF-toe.L", "DEF-toe.R", "DEF-foot.L", "DEF-foot.R"]:
		var q := _pos(p)
		# stessa soglia di prima: a terra in due tick di fila (entro 2 cm dall'altezza di riposo)
		if walk and prec.has(p) and q.y < suolo[p] + 0.02 and prec[p].y < suolo[p] + 0.02:
			var v := Vector2(q.x - prec[p].x, q.z - prec[p].z).length() / DT
			if p.contains("toe"):
				if v > 0.3 and "dbg" in OS.get_cmdline_user_args():
					print("%s t=%.2f fase=%.2f v=%.3f y=%.3f aterra=%s" % [p, t_clip, fmod(fase, 2.0), v, q.y - suolo[p], piede[p.right(1)].a_terra if cammina else "-"])
				m.punta.append(v)
				if t_clip <= BLEND:
					m.punta02.append(v)
				if t_clip <= 1.5:
					m.punta_avvio.append(v)
			else:
				if v > 0.3 and "dbg" in OS.get_cmdline_user_args():
					print("%s t=%.2f fase=%.2f v=%.3f y=%.3f" % [p, t_clip, fmod(fase, 2.0), v, q.y - suolo[p]])
				m.tallone.append(v)
		prec[p] = q
	for p in ["DEF-thigh.L", "DEF-thigh.R", "DEF-shin.L", "DEF-shin.R"]:
		var r := scheletro.get_bone_global_pose(_osso(p)).basis.get_rotation_quaternion()
		if rot_prec.has(p):
			var a := rad_to_deg((rot_prec[p] as Quaternion).angle_to(r))
			if walk:
				m.rot_gamba = maxf(m.rot_gamba, a)
				m.acc_gamba = maxf(m.acc_gamba, absf(a - vel_prec.get(p, a)))
			vel_prec[p] = a
		rot_prec[p] = r


func _fine() -> void:
	print("--- MISURE ", "PRIMA" if prima_versione else "DOPO", " (Walk_Carry, 4,5 s) ---")
	for chiave in ["punta02", "punta_avvio", "punta", "tallone"]:
		var v: Array = m[chiave]
		v.sort()
		var somma := 0.0
		for x in v:
			somma += x
		if v.is_empty():
			print(chiave, ": nessun appoggio")
		else:
			print("%s: media %.3f, p95 %.3f, max %.3f m/s, percorso %.3f m (%d campioni)" % [
				chiave, somma / v.size(), v[int(v.size() * 0.95)], v[-1], somma * DT, v.size()])
	print("cosce e stinchi: max %.1f deg/tick, max variazione %.1f deg/tick2; abbassamento bacino max %.3f m" % [
		m.rot_gamba, m.acc_gamba, abbasso_max])
	get_tree().quit()
