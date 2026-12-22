extends Node3D
## Prova di 5 clip civili di UAL2 sul manichino UAL1 del gioco (copia), con crossfade.
## Misura, a 60 Hz: rotazione massima per tick (dita escluse) e scivolamento dei piedi.

const DT := 1.0 / 60.0
const BLEND := 0.2
## [clip, secondi]
const SEQUENZA := [
	["Idle_FoldArms_Loop", 2.5],
	["Farm_PlantSeed", 2.77],
	["Farm_Harvest", 2.5],
	["Farm_Watering", 3.8],
	["Walk_Carry_Loop", 4.0],
]
const PIEDI := ["DEF-toe.L", "DEF-toe.R", "DEF-foot.L", "DEF-foot.R"]

var corpo: Node3D
var scheletro: Skeleton3D
var player: AnimationPlayer
var camera: Camera3D
var scritta: Label
var ossa: Array[int] = []
var precedenti: Array[Quaternion] = []
var pos_precedenti := {}
var indice := -1
var t_clip := 0.0
var velocita := 0.0
var direzione := Vector3.ZERO
var suolo := {}
var stat := {}
var peggio := [0.0, ""]


func _norm(nome: String) -> String:
	return nome.replace(".", "_").to_lower()


func _mappa() -> Dictionary:
	var m := {"root": "root", "pelvis": "DEF-hips", "neck_01": "DEF-neck", "Head": "DEF-head"}
	for i in [1, 2, 3]:
		m["spine_0%d" % i] = "DEF-spine.00%d" % i
	for lato in [["l", "L"], ["r", "R"]]:
		for c in [["clavicle", "shoulder"], ["upperarm", "upper_arm"], ["lowerarm", "forearm"],
				["hand", "hand"], ["thigh", "thigh"], ["calf", "shin"], ["foot", "foot"], ["ball", "toe"]]:
			m["%s_%s" % [c[0], lato[0]]] = "DEF-%s.%s" % [c[1], lato[1]]
		for dito in ["index", "middle", "ring", "pinky", "thumb"]:
			for i in [1, 2, 3]:
				var pre := "" if dito == "thumb" else "f_"
				m["%s_0%d_%s" % [dito, i, lato[0]]] = "DEF-%s%s.0%d.%s" % [pre, dito, i, lato[1]]
	return m


func _osso(nome: String) -> int:
	for i in scheletro.get_bone_count():
		if _norm(scheletro.get_bone_name(i)) == _norm(nome):
			return i
	return -1


func _ready() -> void:
	corpo = (load("res://manichino.glb") as PackedScene).instantiate()
	add_child(corpo)
	scheletro = corpo.find_children("*", "Skeleton3D", true, false)[0]
	for vecchio in corpo.find_children("*", "AnimationPlayer", true, false):
		vecchio.free()
	var fonte: Node = (load("res://ual2.glb") as PackedScene).instantiate()
	var fonte_player: AnimationPlayer = fonte.find_children("*", "AnimationPlayer", true, false)[0]
	player = AnimationPlayer.new()
	corpo.add_child(player)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var libreria := AnimationLibrary.new()
	var mappa := {}
	for k in _mappa():
		mappa[_norm(k)] = _mappa()[k]
	var percorso := str(corpo.get_path_to(scheletro))
	for voce in SEQUENZA:
		var nome: String = voce[0]
		# l'importatore di Godot toglie il suffisso _Loop e imposta il ciclo
		var trovata := nome if fonte_player.has_animation(nome) else nome.trim_suffix("_Loop")
		var a: Animation = fonte_player.get_animation(trovata).duplicate(true)
		if nome.ends_with("_Loop"):
			a.loop_mode = Animation.LOOP_LINEAR
		var scartate := 0
		for t in range(a.get_track_count() - 1, -1, -1):
			var p := a.track_get_path(t)
			var osso := str(p.get_concatenated_subnames())
			var chiave := _norm(osso)
			var i := _osso(mappa[chiave]) if mappa.has(chiave) else -1
			if i < 0:
				a.remove_track(t)
				scartate += 1
			else:
				a.track_set_path(t, NodePath(percorso + ":" + scheletro.get_bone_name(i)))
		libreria.add_animation(nome, a)
		print("clip %s: %.2f s, tracce %d, scartate %d" % [nome, a.length, a.get_track_count(), scartate])
	player.add_animation_library("", libreria)
	fonte.free()
	for i in scheletro.get_bone_count():
		var n := scheletro.get_bone_name(i)
		if n.begins_with("DEF") and not n.contains("thumb") and not n.contains("f_"):
			ossa.append(i)
	_misura_passo()
	_scena()
	_avanti()
	player.advance(0.0)
	precedenti = _pose()


func _pos(nome: String) -> Vector3:
	return scheletro.global_transform * scheletro.get_bone_global_pose(_osso(nome)).origin


## Velocità naturale di Walk_Carry: media dell'arretramento del piede appoggiato.
func _misura_passo() -> void:
	player.play("Idle_FoldArms_Loop")
	player.advance(0.0)
	for p in PIEDI:
		suolo[p] = _pos(p).y
	player.play("Walk_Carry_Loop")
	var lun: float = player.get_animation("Walk_Carry_Loop").length
	var n := int(lun / DT)
	var prima := {}
	var somma := Vector3.ZERO
	var conta := 0
	for k in n + 1:
		player.seek(k * DT, true)
		var bassa := "DEF-toe.L" if _pos("DEF-toe.L").y < _pos("DEF-toe.R").y else "DEF-toe.R"
		if not prima.is_empty():
			var d: Vector3 = _pos(bassa) - prima[bassa]
			d.y = 0.0
			somma += d / DT
			conta += 1
		prima = {"DEF-toe.L": _pos("DEF-toe.L"), "DEF-toe.R": _pos("DEF-toe.R")}
	var media := somma / conta
	velocita = media.length()
	direzione = -media.normalized()
	print("Walk_Carry: velocita' naturale %.2f m/s, direzione %s" % [velocita, direzione])
	player.stop()


func _materiale(colore: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = colore
	m.roughness = 0.9
	return m


func _scena() -> void:
	var piano := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(30, 30)
	mesh.material = _materiale(Color(0.45, 0.40, 0.32))
	piano.mesh = mesh
	add_child(piano)
	# righe a terra ogni 0,5 m: rendono visibile lo scivolamento dei piedi
	for i in range(-30, 31):
		for asse in 2:
			var riga := MeshInstance3D.new()
			var b := BoxMesh.new()
			b.size = Vector3(0.012, 0.002, 30) if asse == 0 else Vector3(30, 0.002, 0.012)
			b.material = _materiale(Color(0.25, 0.22, 0.18))
			riga.mesh = b
			riga.position = Vector3(i * 0.5, 0.001, 0) if asse == 0 else Vector3(0, 0.001, i * 0.5)
			add_child(riga)
	var sole := DirectionalLight3D.new()
	sole.rotation_degrees = Vector3(-50, 35, 0)
	sole.shadow_enabled = true
	add_child(sole)
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.72, 0.76, 0.78)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.8, 0.8, 0.85)
	e.ambient_light_energy = 0.5
	amb.environment = e
	add_child(amb)
	camera = Camera3D.new()
	camera.fov = 40
	add_child(camera)
	var strato := CanvasLayer.new()
	add_child(strato)
	scritta = Label.new()
	scritta.position = Vector2(24, 16)
	scritta.add_theme_font_size_override("font_size", 30)
	scritta.add_theme_color_override("font_color", Color(0.1, 0.08, 0.05))
	strato.add_child(scritta)


func _inquadra() -> void:
	var c := corpo.global_position + Vector3(0, 0.85, 0)
	camera.position = c + Vector3(2.7, 0.55, 2.3)
	camera.look_at(c)


func _avanti() -> void:
	indice += 1
	if indice >= SEQUENZA.size():
		return
	t_clip = 0.0
	var nome: String = SEQUENZA[indice][0]
	player.play(nome, BLEND if indice > 0 else 0.0)
	scritta.text = nome + ("   (transizione %.2f s)" % BLEND)
	stat[nome] = {"rot": 0.0, "scivolo": [], "scivolo_trans": []}


func _pose() -> Array[Quaternion]:
	var r: Array[Quaternion] = []
	for i in ossa:
		r.append(scheletro.get_bone_global_pose(i).basis.get_rotation_quaternion())
	return r


func _process(_delta: float) -> void:
	if indice >= SEQUENZA.size():
		return
	var nome: String = SEQUENZA[indice][0]
	player.advance(DT)
	t_clip += DT
	if nome == "Walk_Carry_Loop":
		corpo.position += direzione * velocita * minf(t_clip / BLEND, 1.0) * DT
	var ora := _pose()
	for k in ossa.size():
		var a := rad_to_deg(precedenti[k].angle_to(ora[k]))
		stat[nome].rot = maxf(stat[nome].rot, a)
		if a > peggio[0]:
			peggio = [a, "%s in %s a %.2f s" % [scheletro.get_bone_name(ossa[k]), nome, t_clip]]
	precedenti = ora
	for p in ["DEF-toe.L", "DEF-toe.R"]:
		var q := _pos(p)
		if pos_precedenti.has(p) and q.y < suolo[p] + 0.02 and pos_precedenti[p].y < suolo[p] + 0.02:
			var v := Vector2(q.x - pos_precedenti[p].x, q.z - pos_precedenti[p].z).length() / DT
			stat[nome]["scivolo_trans" if t_clip <= BLEND and indice > 0 else "scivolo"].append(v)
		pos_precedenti[p] = q
	_inquadra()
	if t_clip >= SEQUENZA[indice][1]:
		_avanti()
		if indice >= SEQUENZA.size():
			_fine()


func _fine() -> void:
	print("--- MISURE ---")
	for nome in stat:
		var s: Dictionary = stat[nome]
		var riga := "%s: rot max %.1f deg/tick" % [nome, s.rot]
		for chiave in ["scivolo", "scivolo_trans"]:
			var v: Array = s[chiave]
			if v.is_empty():
				riga += " | %s: nessun appoggio" % chiave
				continue
			v.sort()
			var somma := 0.0
			for x in v:
				somma += x
			riga += " | %s: media %.3f, p95 %.3f, max %.3f m/s, percorso %.3f m (%d campioni)" % [
				chiave, somma / v.size(), v[int(v.size() * 0.95)], v[-1], somma * DT, v.size()]
		print(riga)
	print("PEGGIORE: %.1f deg (%s)" % [peggio[0], peggio[1]])
	get_tree().quit()
