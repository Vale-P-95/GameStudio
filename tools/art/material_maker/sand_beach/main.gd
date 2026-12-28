extends Node3D
const NAMES := ["asciutta", "compatta", "increspata", "conchiglie", "smossa"]
# sun colour, energy and ambient are the harbour's own (narrows_porto: porto_luci.json); the photo sky only reflects
const LIGHTS := {
	"mattino": ["small_harbour_morning", Vector3(-38, -62, 0), Color("#FFEFD6"), 1.6, Color("#C8C4C0"), 0.66],
	"tramonto": ["venice_sunset", Vector3(-14, 118, 0), Color("#FFB678"), 1.8, Color("#A294BC"), 0.75],
	"coperto": ["ouchy_pier", Vector3(-55, -20, 0), Color("#D8DCE4"), 0.3, Color("#B4B8C0"), 0.85],
}
var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var sand: ShaderMaterial
var water: ShaderMaterial
var beach: MeshInstance3D
var sea: MeshInstance3D

func tex(path: String) -> ImageTexture:
	var img := Image.load_from_file(ProjectSettings.globalize_path("res://" + path))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func plane(w: float, d: float, step: float, centre: Vector3, mat: Material) -> MeshInstance3D:
	var m := PlaneMesh.new()
	m.size = Vector2(w, d)
	m.subdivide_width = int(w / step)
	m.subdivide_depth = int(d / step)
	var n := MeshInstance3D.new()
	n.mesh = m
	n.position = centre
	n.material_override = mat
	n.custom_aabb = AABB(Vector3(-w, -2, -d), Vector3(2 * w, 4, 2 * d))
	add_child(n)
	return n

func light(name: String) -> void:
	var l: Array = LIGHTS[name]
	var sky := Sky.new()
	var pan := PanoramaSkyMaterial.new()
	pan.panorama = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://sky/%s.hdr" % l[0])))
	sky.sky_material = pan
	env.sky = sky
	env.ambient_light_color = l[4]
	env.ambient_light_energy = l[5]
	sun.rotation_degrees = l[1]
	sun.light_color = l[2]
	sun.light_energy = l[3]

func shot(path: String, from: Vector3, to: Vector3, fov := 45.0, frames := 6) -> void:
	cam.fov = fov
	cam.look_at_from_position(from, to)
	for i in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://out/" + path), 0.93)

# two walkers: along the dry top, and from the damp down into the water
var trail: Array = []
func make_trail() -> void:
	var paths := [[Vector2(-2.3, 0.7), Vector2(1.2, 2.2)], [Vector2(-0.2, 2.3), Vector2(-1.3, 6.4)]]
	for p in paths:
		var a: Vector2 = p[0]
		var dir: Vector2 = (p[1] - a).normalized()
		var side := Vector2(-dir.y, dir.x)
		var n := int(a.distance_to(p[1]) / 0.55)
		for i in n:
			var s := 1.0 if i % 2 == 0 else -1.0
			var at: Vector2 = a + dir * (i * 0.55) + side * s * 0.11
			trail.append([at, atan2(dir.x, dir.y) + s * 0.08, 0.0 if at.y < 3.2 else 1.0])

func lay(gone: Array) -> void:
	var pr := PackedVector4Array()
	var kd := PackedFloat32Array()
	for i in 40:
		if i < trail.size():
			var t: Array = trail[i]
			pr.append(Vector4(t[0].x, t[0].y, t[1], 1.0 - (gone[i] if i < gone.size() else 0.0)))
			kd.append(t[2])
		else:
			pr.append(Vector4.ZERO)
			kd.append(0.0)
	sand.set_shader_parameter("prints", pr)
	sand.set_shader_parameter("kind", kd)
	sand.set_shader_parameter("count", trail.size())

func sea_at(front: float, reach: float, t: float) -> void:
	sand.set_shader_parameter("front", front)
	sand.set_shader_parameter("reach", reach)
	water.set_shader_parameter("front", front)
	water.set_shader_parameter("t", t)

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var mode: String = args[0] if args.size() > 0 else "stills"
	var only: String = args[1] if args.size() > 1 else ""
	cam = Camera3D.new()
	add_child(cam)
	cam.current = true
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.65
	sun.directional_shadow_max_distance = 30.0
	add_child(sun)
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 0.12
	env.ssao_intensity = 2.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	sand = ShaderMaterial.new()
	sand.shader = load("res://sand.gdshader")
	for i in 5:
		sand.set_shader_parameter("c%d" % i, tex("tex/sabbia_%s_colore.png" % NAMES[i]))
		sand.set_shader_parameter("n%d" % i, tex("tex/sabbia_%s_normali.png" % NAMES[i]))
		sand.set_shader_parameter("h%d" % i, tex("tex/sabbia_%s_altezza.png" % NAMES[i]))
	sand.set_shader_parameter("orma_a", tex("tex/orma_asciutta.png"))
	sand.set_shader_parameter("orma_b", tex("tex/orma_bagnata.png"))
	water = ShaderMaterial.new()
	water.shader = load("res://water.gdshader")
	make_trail()
	if mode == "stills" or mode == "samples":
		var swatches := []
		for i in 5:
			var m: ShaderMaterial = sand.duplicate()
			m.set_shader_parameter("only", i)
			m.set_shader_parameter("count", 0)
			swatches.append(plane(1.2, 1.2, 0.006, Vector3((i - 2) * 1.28, 0, 0), m))
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color(0.09, 0.09, 0.095)
		env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
		for name in LIGHTS:
			light(name)
			await shot("campioni_%s.jpg" % name, Vector3(0, 4.3, 3.6), Vector3(0, 0, 0.05), 40.0)
		for s in swatches:
			s.queue_free()
		env.background_mode = Environment.BG_SKY
		if mode == "samples":
			get_tree().quit()
			return
	beach = plane(11.0, 9.0, 0.012, Vector3(0, 0, 3.6), sand)
	for side in [-1.0, 1.0]:
		plane(14.0, 9.0, 0.05, Vector3(side * 12.5, 0, 3.6), sand)
	sea = plane(80.0, 40.0, 0.12, Vector3(0, 0, 22.0), water)
	var bed := StandardMaterial3D.new()
	lay([])
	if mode == "stills" or mode == "beach":
		sea_at(6.0, 5.0, 0.0)
		for name in (["mattino"] if only == "check" else LIGHTS.keys()):
			light(name)
			await shot("riva_%s.jpg" % name, Vector3(2.9, 2.5, -0.6), Vector3(-0.6, -0.25, 3.9), 52.0)
		light("mattino")
		await shot("orme_asciutte.jpg", Vector3(-0.1, 0.95, 0.35), Vector3(-0.95, -0.1, 1.45), 45.0)
		await shot("orme_bagnate.jpg", Vector3(0.45, 0.8, 3.3), Vector3(-0.75, -0.25, 4.5), 45.0)
		await shot("fascia_conchiglie.jpg", Vector3(2.0, 0.85, 2.3), Vector3(1.2, -0.2, 3.3), 45.0)
		await shot("increspata_riva.jpg", Vector3(1.9, 1.0, 4.4), Vector3(0.6, -0.33, 5.9), 45.0)
		light("tramonto")
		await shot("orme_bagnate_tramonto.jpg", Vector3(0.6, 0.8, 3.2), Vector3(-0.75, -0.25, 4.5), 45.0)
	if mode == "video":
		light("mattino")
		var gone := []
		gone.resize(trail.size())
		gone.fill(0.0)
		var reach := 6.0
		# one wave runs up over the lower prints and draws back, leaving the sand wet and smooth
		for f in 90:
			var x := f / 89.0
			var up := sin(clampf((x - 0.08) / 0.62, 0.0, 1.0) * PI)
			var front: float = 6.3 - 3.0 * up
			reach = minf(reach, front)
			for i in trail.size():
				if trail[i][0].y > front + 0.05:
					gone[i] = minf(gone[i] + 0.09, 0.92)
			lay(gone)
			sea_at(front, reach, f / 15.0)
			await shot("v_%03d.jpg" % f, Vector3(1.6, 2.1, 1.3), Vector3(-0.8, -0.25, 4.3), 50.0, 1)
	get_tree().quit()
