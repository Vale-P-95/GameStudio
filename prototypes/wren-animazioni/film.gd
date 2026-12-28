extends "res://intero_mio.gd"
## Film delle animazioni di Wren con i materiali definitivi e la luce di mezzogiorno dei Narrows.
##   -- <mossa> <vista> <cartella> [cicli] [passo_fotogrammi] [da] [a]
const V := {"cammina": 1.3293, "corre": 6.023}
## vista: angolo attorno a Wren (0 = di fronte), distanza, quota camera, quota mira, campo visivo
const INQ := {
	"gioco": [152.0, 3.3, 1.95, 1.15, 48.0],
	"fianco": [78.0, 3.6, 1.15, 0.95, 36.0],
	"fronte": [32.0, 3.5, 1.35, 1.0, 36.0],
	"busto": [40.0, 2.0, 1.45, 1.25, 32.0]
}


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var mossa := a[0]
	var inq: Array = INQ[a[1]]
	var dove := a[2]
	var cicli := int(a[3]) if a.size() > 3 else 1
	var salto := int(a[4]) if a.size() > 4 else 1
	_palco()
	_testa = (load("res://wren_intero.glb") as PackedScene).instantiate()
	add_child(_testa)
	_vesti()
	_pettina()
	_scheletro = null
	var sk: Skeleton3D = _testa.find_children("*", "Skeleton3D", true, false)[0]
	var st := GLTFState.new()
	var doc := GLTFDocument.new()
	doc.append_from_file("res://anim/%s.glb" % mossa, st)
	var g := doc.generate_scene(st, 60.0)
	var ap: AnimationPlayer = g.find_children("*", "AnimationPlayer", true, false)[0]
	var an := ap.get_animation(ap.get_animation_list()[0])
	var n := roundi(an.length * 60.0) if mossa in V else roundi(an.length * 60.0) + 1
	print("mossa ", mossa, " fotogrammi ", n, " tracce ", an.get_track_count())
	var fuochi: Array[Vector3] = []
	var anca := sk.find_bone("DEF-hips")
	var tot := n * cicli
	for f in tot:
		_posa(sk, an, float(f % n) / 60.0)
		var p := (sk.global_transform * sk.get_bone_global_pose(anca)).origin
		fuochi.append(Vector3(p.x, p.y, p.z))
	var da := int(a[5]) if a.size() > 5 else 0
	var fino := int(a[6]) if a.size() > 6 else tot
	DirAccess.make_dir_recursive_absolute(dove)
	_camera.fov = inq[4]
	_camera.near = 0.05
	for f in range(da, fino, salto):
		_posa(sk, an, float(f % n) / 60.0)
		var avanti: float = V.get(mossa, 0.0) * f / 60.0
		_testa.position.z = avanti
		var c := Vector3.ZERO
		var peso := 0.0
		for i in range(-14, 15):
			var w := exp(-0.5 * (i / 6.0) ** 2)
			c += fuochi[clampi(f + i, 0, tot - 1)] * w
			peso += w
		c /= peso
		var fuoco := Vector3(c.x * 0.6, 0.0, avanti + (c.z if mossa not in V else 0.0))
		if mossa == "salta":
			fuoco.y = maxf(0.0, (c.y - 1.0) * 0.6)
		var ang := deg_to_rad(inq[0])
		_camera.position = fuoco + Vector3(sin(ang) * inq[1], inq[2], cos(ang) * inq[1])
		_camera.look_at(fuoco + Vector3(0, inq[3], 0))
		await RenderingServer.frame_post_draw
		if f == da:
			await _aspetta(3)
		get_viewport().get_texture().get_image().save_jpg("%s/%04d.jpg" % [dove, f], 0.95)
		if f == da:
			print("primo ", Time.get_ticks_msec())
	print("fine ", Time.get_ticks_msec())
	get_tree().quit()


func _posa(sk: Skeleton3D, an: Animation, t: float) -> void:
	for i in an.get_track_count():
		var b := sk.find_bone(an.track_get_path(i).get_concatenated_subnames())
		if b < 0:
			continue
		match an.track_get_type(i):
			Animation.TYPE_ROTATION_3D:
				sk.set_bone_pose_rotation(b, an.rotation_track_interpolate(i, t))
			Animation.TYPE_POSITION_3D:
				sk.set_bone_pose_position(b, an.position_track_interpolate(i, t))


func _suolo(nome: String, metri: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = _tex("terra/%s_c.png" % nome)
	m.normal_enabled = true
	m.normal_texture = _tex("terra/%s_n.png" % nome)
	m.roughness_texture = _tex("terra/%s_a.png" % nome)
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE / metri
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _pezzo(misura: Vector3, posto: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = misura
	m.mesh = b
	m.position = posto
	m.material_override = mat
	add_child(m)


## Banchina di prova: selciato, muro di pietra, pali. Luce dal preset delle 13 dei Narrows.
func _palco() -> void:
	_scena()
	_riempi.visible = false
	_lanterna.visible = false
	_sole.light_color = Color("#FFCA88")
	_sole.light_energy = 1.75
	_sole.rotation_degrees = Vector3(-40, 38, 0)
	_sole.directional_shadow_max_distance = 14.0
	_cielo.sky_top_color = Color("#0A66BE")
	_cielo.sky_horizon_color = Color("#C8E8E4")
	_cielo.sky_curve = 0.4
	_cielo.ground_bottom_color = Color("#947A64")
	_cielo.ground_horizon_color = Color("#C8E8E4")
	_cielo.sun_angle_max = 1.0
	_ambiente.ambient_light_color = Color("#9290A8")
	_ambiente.ambient_light_sky_contribution = 0.6
	_ambiente.ambient_light_energy = 0.9
	_ambiente.ssao_enabled = true
	_ambiente.ssao_radius = 0.6
	_ambiente.ssao_intensity = 2.2
	_ambiente.ssil_enabled = true
	_ambiente.ssil_radius = 2.0
	_ambiente.tonemap_exposure = 1.12
	_ambiente.fog_enabled = true
	_ambiente.fog_light_color = Color("#8CC4D8")
	_ambiente.fog_density = 0.0007
	var pietra := _suolo("granite_setts", 3.0)
	var muro := _suolo("mortared_fieldstone", 2.0)
	var legno := _suolo("pier_decking", 2.0)
	_pezzo(Vector3(60, 0.4, 120), Vector3(0, -0.2, 20), pietra)
	_pezzo(Vector3(0.6, 2.6, 120), Vector3(-4.5, 1.3, 20), muro)
	_pezzo(Vector3(0.8, 0.14, 120), Vector3(-4.5, 2.67, 20), pietra)
	for i in 30:
		_pezzo(Vector3(0.24, 3.4, 0.24), Vector3(-4.0, 1.7, -20 + i * 3.2), legno)
	get_viewport().msaa_3d = Viewport.MSAA_4X


func _process(_delta: float) -> void:
	pass
