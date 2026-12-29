extends Node3D
## Banchina di prova per i film di Wren: selciato, muro, pali, mezzogiorno dei Narrows.
## Contiene anche le inquadrature e la lettura delle pose dai file delle animazioni.

## Metri al secondo delle mosse che si ripetono.
const V := {"cammina": 1.3293, "corre": 6.023}
## Vista: angolo attorno a Wren (0 = di fronte), distanza, quota camera, quota mira, campo visivo.
const INQ := {
	"gioco": [152.0, 3.3, 1.95, 1.15, 48.0],
	"fianco": [78.0, 3.6, 1.15, 0.95, 36.0],
	"fronte": [32.0, 3.5, 1.35, 1.0, 36.0],
	"busto": [35.0, 1.6, 1.6, 1.48, 32.0],
	"mezzo": [24.0, 2.3, 1.45, 1.22, 34.0],
	"mani": [22.0, 1.5, 1.05, 0.9, 30.0],
	"dietro": [152.0, 2.7, 1.75, 1.1, 46.0]
}
## Fino a dove arrivano le ombre del sole, in metri.
const OMBRE := 14.0

var _camera := Camera3D.new()


## Posa lo scheletro al secondo `t` dell'animazione.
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


## Costruisce scena, luce e telecamera.
func _palco() -> void:
	add_child(_camera)
	_camera.near = 0.05
	_accendi_sole()
	_accendi_cielo()
	var pietra := _suolo("granite_setts", 3.0)
	var muro := _suolo("mortared_fieldstone", 2.0)
	var legno := _suolo("pier_decking", 2.0)
	_pezzo(Vector3(60, 0.4, 120), Vector3(0, -0.2, 20), pietra)
	_pezzo(Vector3(0.6, 2.6, 120), Vector3(-4.5, 1.3, 20), muro)
	_pezzo(Vector3(0.8, 0.14, 120), Vector3(-4.5, 2.67, 20), pietra)
	for i in 30:
		_pezzo(Vector3(0.24, 3.4, 0.24), Vector3(-4.0, 1.7, -20 + i * 3.2), legno)
	RenderingServer.sub_surface_scattering_set_scale(0.010, 0.01)


## Sole di lato, con una fascia di ombre fini per il volto nei primi piani.
func _accendi_sole() -> void:
	var sole := DirectionalLight3D.new()
	add_child(sole)
	sole.light_color = Color("#FFCA88")
	sole.light_energy = 1.75
	# con un angolo le ombre vicine non si sfumano e i capelli tremano sul viso (E-267)
	sole.light_angular_distance = 0.0
	sole.rotation_degrees = Vector3(-42, 66, 0)
	sole.shadow_enabled = true
	sole.shadow_bias = 0.012
	sole.shadow_normal_bias = 0.5
	sole.shadow_blur = 1.2
	sole.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sole.directional_shadow_max_distance = OMBRE
	sole.directional_shadow_split_1 = 2.2 / OMBRE
	sole.directional_shadow_split_2 = 5.0 / OMBRE
	sole.directional_shadow_split_3 = 9.0 / OMBRE
	sole.directional_shadow_blend_splits = true


func _accendi_cielo() -> void:
	var cielo := ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("#0A66BE")
	cielo.sky_horizon_color = Color("#C8E8E4")
	cielo.sky_curve = 0.4
	cielo.ground_bottom_color = Color("#947A64")
	cielo.ground_horizon_color = Color("#C8E8E4")
	cielo.sun_angle_max = 1.0
	var volta := Sky.new()
	volta.sky_material = cielo
	var aria := Environment.new()
	aria.background_mode = Environment.BG_SKY
	aria.sky = volta
	aria.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	aria.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	aria.ambient_light_color = Color("#9290A8")
	aria.ambient_light_sky_contribution = 0.6
	aria.ambient_light_energy = 0.9
	aria.ssao_enabled = true
	aria.ssao_radius = 0.6
	aria.ssao_intensity = 2.2
	aria.ssil_enabled = true
	aria.ssil_radius = 2.0
	aria.tonemap_mode = Environment.TONE_MAPPER_AGX
	aria.tonemap_exposure = 1.12
	aria.fog_enabled = true
	aria.fog_light_color = Color("#8CC4D8")
	aria.fog_density = 0.0007
	var mondo := WorldEnvironment.new()
	mondo.environment = aria
	add_child(mondo)


func _suolo(nome: String, metri: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://terra/%s_c.png" % nome)
	m.normal_enabled = true
	m.normal_texture = load("res://terra/%s_n.png" % nome)
	m.roughness_texture = load("res://terra/%s_a.png" % nome)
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
