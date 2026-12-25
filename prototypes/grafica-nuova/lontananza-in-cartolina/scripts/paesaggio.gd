# PROTOTYPE - NOT FOR PRODUCTION
## Paesaggio di prova procedurale: valle con colline e monti, alberi e case come
## MeshInstance3D separati, bosco fitto in MultiMesh a celle.
##
## Uso: [codeblock]add_child(Paesaggio.new())[/codeblock] Il seme e' fisso (deterministico).
class_name Paesaggio
extends Node3D

const MEZZO := 700.0
const CELLA := 50.0
const PASSO := 3.125

## Conteggi effettivi, per il rapporto.
var conta_separati := 0
var conta_multimesh := 0

var _colline := FastNoiseLite.new()
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_colline.seed = 7
	_colline.frequency = 0.006
	_colline.fractal_octaves = 4
	_rng.seed = 1234
	_cielo_e_luce()
	_terreno()
	_oggetti()
	_bosco()


## Quota del terreno in (x, z).
func quota(x: float, z: float) -> float:
	var r := Vector2(x * 1.3, z).length()
	var monti := smoothstep(380.0, 680.0, r) * (60.0 + 70.0 * absf(_colline.get_noise_2d(x * 0.7 + 900.0, z * 0.7)))
	return _colline.get_noise_2d(x, z) * 16.0 + monti


func _materiale(c: Color, scala := 0.08, forza := 0.45) -> StandardMaterial3D:
	var n := FastNoiseLite.new()
	n.seed = int(c.r * 1000.0) + int(c.g * 333.0)
	n.frequency = 0.05
	var t := NoiseTexture2D.new()
	t.width = 256
	t.height = 256
	t.seamless = true
	t.noise = n
	var g := Gradient.new()
	g.set_color(0, Color(1.0 - forza, 1.0 - forza, 1.0 - forza))
	g.set_color(1, Color.WHITE)
	t.color_ramp = g
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.albedo_texture = t
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * scala
	m.roughness = 0.95
	return m


func _cielo_e_luce() -> void:
	var cielo := ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("5b7fb8")
	cielo.sky_horizon_color = Color("e8d3b4")
	cielo.ground_horizon_color = Color("e8d3b4")
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = cielo
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("7d78b0")
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 60.0
	env.fog_depth_end = 900.0
	env.fog_depth_curve = 1.0
	env.fog_density = 0.55
	env.fog_light_color = Color("cdbfc4")
	var w := WorldEnvironment.new()
	w.environment = env
	add_child(w)
	var sole := DirectionalLight3D.new()
	sole.rotation_degrees = Vector3(-34, 52, 0)
	sole.light_color = Color("ffe0b0")
	sole.light_energy = 1.5
	sole.shadow_enabled = true
	sole.directional_shadow_max_distance = 90.0
	add_child(sole)


func _terreno() -> void:
	var mat := _materiale(Color("8d9c54"), 0.05, 0.5)
	var n := int(CELLA / PASSO)
	var celle := int(MEZZO * 2.0 / CELLA)
	for cz in celle:
		for cx in celle:
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var base := Vector2(-MEZZO + cx * CELLA, -MEZZO + cz * CELLA)
			for j in n + 1:
				for i in n + 1:
					var x := base.x + i * PASSO
					var z := base.y + j * PASSO
					var nx := quota(x - 1.0, z) - quota(x + 1.0, z)
					var nz := quota(x, z - 1.0) - quota(x, z + 1.0)
					st.set_normal(Vector3(nx, 2.0, nz).normalized())
					st.add_vertex(Vector3(x, quota(x, z), z))
			for j in n:
				for i in n:
					var a := j * (n + 1) + i
					for v: int in [a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1]:
						st.add_index(v)
			var mi := MeshInstance3D.new()
			mi.mesh = st.commit()
			mi.material_override = mat
			add_child(mi)


func _posto() -> Vector3:
	while true:
		var p := Vector2(_rng.randf_range(-600, 600), _rng.randf_range(-600, 600))
		if absf(p.x - sin(p.y * 0.01) * 30.0) > 9.0:
			return Vector3(p.x, quota(p.x, p.y), p.y)
	return Vector3.ZERO


func _metti(mesh: Mesh, mat: Material, t: Transform3D) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.transform = t
	add_child(mi)
	conta_separati += 1


func _cono(r: float, h: float, lati: int) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = 0.0
	c.bottom_radius = r
	c.height = h
	c.radial_segments = lati
	c.rings = 2
	return c


func _oggetti() -> void:
	var tronco := CylinderMesh.new()
	tronco.top_radius = 0.18
	tronco.bottom_radius = 0.3
	tronco.height = 2.0
	tronco.radial_segments = 6
	tronco.rings = 0
	var chioma := SphereMesh.new()
	chioma.radius = 1.7
	chioma.height = 3.6
	chioma.radial_segments = 10
	chioma.rings = 6
	var legno := _materiale(Color("6b4a35"), 0.5)
	var verdi: Array[StandardMaterial3D] = [
		_materiale(Color("5f7f3a"), 0.3), _materiale(Color("8a8f3c"), 0.3), _materiale(Color("b27a35"), 0.3)
	]
	for i in 3500:
		var p := _posto()
		var s := _rng.randf_range(0.8, 1.4)
		var b := Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * s)
		_metti(tronco, legno, Transform3D(b, p + Vector3.UP * s))
		_metti(chioma, verdi[i % 3], Transform3D(b, p + Vector3.UP * 3.2 * s))
	var sasso := SphereMesh.new()
	sasso.radial_segments = 7
	sasso.rings = 4
	var pietra := _materiale(Color("8d8794"), 0.4)
	for i in 3000:
		var p := _posto()
		var s := Vector3(_rng.randf_range(0.6, 3), _rng.randf_range(0.5, 2), _rng.randf_range(0.6, 3))
		_metti(sasso, pietra, Transform3D(Basis(Vector3.UP, _rng.randf() * TAU) * Basis.from_scale(s), p))
	var muro := BoxMesh.new()
	muro.size = Vector3(5, 3.4, 4)
	var tetto := PrismMesh.new()
	tetto.size = Vector3(5.8, 2.4, 4.6)
	var intonaco := _materiale(Color("e6d3ae"), 0.25, 0.25)
	var coppi := _materiale(Color("a8503a"), 0.8, 0.55)
	for i in 500:
		var p := _posto()
		var b := Basis(Vector3.UP, _rng.randf() * TAU)
		_metti(muro, intonaco, Transform3D(b, p + Vector3.UP * 1.5))
		_metti(tetto, coppi, Transform3D(b, p + Vector3.UP * 4.4))
	# Pali sottili: il caso peggiore per sagome e disocclusioni.
	var palo := BoxMesh.new()
	palo.size = Vector3(0.35, 9, 0.35)
	for i in 400:
		_metti(palo, legno, Transform3D(Basis(), _posto() + Vector3.UP * 4.0))


func _bosco() -> void:
	var albero := _cono(1.5, 5.0, 9)
	var mat := _materiale(Color("3f6650"), 0.4)
	var celle := {}
	for i in 30000:
		var p := _posto()
		if _colline.get_noise_2d(p.x * 2.5 + 300.0, p.z * 2.5) < -0.02:
			continue
		var k := Vector2i(floori(p.x / 100.0), floori(p.z / 100.0))
		if not celle.has(k):
			celle[k] = []
		var s := _rng.randf_range(0.7, 1.5)
		celle[k].append(Transform3D(Basis.from_scale(Vector3.ONE * s), p + Vector3.UP * 2.3 * s))
	for k: Vector2i in celle:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = albero
		mm.instance_count = celle[k].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, celle[k][i])
		conta_multimesh += mm.instance_count
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = mat
		add_child(mmi)
