## PROTOTYPE - NOT FOR PRODUCTION
## One run of the race: ./scatto.sh controlli/confronto/gara.gd -- metodo=rif|celle|formula|nuda
## vista=bosco,casa aria=piena|semplice prova=foto|moto|fermi|vetri [passi=512] [portata=160]
## [scala=2] [msaa=1] [copia=1] [fotogrammi=16] [da=0]
## Same air, sun, sky, phase and tint for all. `foto`: light and transmittance are read from the
## picture itself, drawn twice with every surface black and then at BRIGHT.
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Reference := preload("res://riferimento/riferimento.gd")
const Fraction := preload("res://frazione/air_fraction.gd")
const Inputs := preload("res://volume/air_inputs.gd")
const HERE := "res://controlli/confronto/"
const OUT := "res://out/confronto/"
const LOBES := Vector3(0.75, -0.2, 0.35)
const REACH := 400.0
const BRIGHT := 64.0
const SETTLE := 24

var said := {
	"metodo": "nuda",
	"vista": "bosco",
	"aria": "piena",
	"prova": "foto",
	"passi": "512",
	"portata": "160",
	"scala": "2",
	"msaa": "0",
	"copia": "0",
	"fotogrammi": "16",
	"da": "0",
	"nome": "",
}
var land: Dictionary
var truth: Reference
var air: CompositorEffect
var eyes: Capture
var plank: MeshInstance3D
var home: Transform3D
var props: Array[MeshInstance3D] = []


## Reads the finished light, before the film curve, through a copy: the engine's cannot be read.
class Capture:
	extends CompositorEffect
	const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D from;
layout(set = 0, binding = 1, rgba32f) uniform restrict writeonly image2D to;
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (all(lessThan(at, imageSize(to)))) imageStore(to, at, texelFetch(from, at, 0));
}"""
	var wanted := false
	var bytes := PackedByteArray()
	var _pipe := RID()
	var _shader := RID()
	var _picture := RID()
	var _sampler := RID()

	func _init() -> void:
		effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
		access_resolved_color = true

	func _render_callback(_type: int, data: RenderData) -> void:
		if not wanted:
			return
		var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
		var size := buffers.get_internal_size()
		var rd := RenderingServer.get_rendering_device()
		if not _pipe.is_valid():
			var source := RDShaderSource.new()
			source.source_compute = CODE
			_shader = rd.shader_create_from_spirv(rd.shader_compile_spirv_from_source(source))
			_pipe = rd.compute_pipeline_create(_shader)
			_sampler = rd.sampler_create(RDSamplerState.new())
			var form := RDTextureFormat.new()
			form.format = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
			form.width = size.x
			form.height = size.y
			form.usage_bits = (
				RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
				| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
			)
			_picture = rd.texture_create(form, RDTextureView.new())
		var from := RDUniform.new()
		from.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		from.binding = 0
		from.add_id(_sampler)
		from.add_id(buffers.get_color_layer(0))
		var to := RDUniform.new()
		to.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		to.binding = 1
		to.add_id(_picture)
		var list := rd.compute_list_begin()
		rd.compute_list_bind_compute_pipeline(list, _pipe)
		rd.compute_list_bind_uniform_set(
			list, UniformSetCacheRD.get_cache(_shader, 0, [from, to]), 0
		)
		rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
		rd.compute_list_end()
		bytes = rd.texture_get_data(_picture, 0)
		wanted = false


func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair.size() != 2 or not said.has(pair[0]):
			push_error("unknown word: " + arg)
			quit(1)
			return
		said[pair[0]] = pair[1]
	var views: PackedStringArray = said.vista.split(",")
	land = Valle.build(root, views[0])
	if said.msaa == "1":
		root.msaa_3d = Viewport.MSAA_4X
	var name: String = said.nome if said.nome != "" else said.metodo
	_begin()
	if air != null:
		_hang_capture()
	for view in views:
		Valle.look(land, view)
		home = (land.camera as Camera3D).transform
		if air != null and air is Fraction:
			(air as Fraction).cut()
		var began := Time.get_ticks_msec()
		match said.prova:
			"foto":
				await _still("%s%s_%s_%s" % [OUT, view, said.aria, name])
			"vetri":
				await _glass("%s%s_vetri_%s" % [OUT, view, name])
			"moto", "fermi":
				await _film(view, "%s%s/%s_%s/" % [OUT, said.prova, view, name])
		print(view, " ", name, " ", (Time.get_ticks_msec() - began) / 1000.0, " s")
		if air != null and air.has_method("counts"):
			print(air.call("counts"))
	quit()


func _begin() -> void:
	var text := FileAccess.get_file_as_string(HERE + "aria.glslinc")
	if said.aria == "piena":
		text = "#define FULL\n" + text
	var whole := "float heavy_sigma(vec3 p) { return layers_sigma(p) + extra_sigma(p); }\n"
	var none := "vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }\n"
	var env: Environment = land.environment
	var sky := env.ambient_light_color.srgb_to_linear() * env.ambient_light_energy
	match said.metodo:
		"rif":
			truth = Reference.new()
			truth.attach(land)
			truth.steps = int(said.passi)
			truth.reach = REACH
			truth.lobes = LOBES
			truth.air = text + whole + none
		"nuda":
			air = CompositorEffect.new()
		"formula":
			var one := Fraction.new()
			one.scale = int(said.scala)
			one.low_density = 0.0080
			one.low_height = 22.0
			one.haze_density = 0.0008
			one.haze_height = 130.0
			one.y_ref = -4.0
			one.start = 0.0
			one.sky_distance = REACH
			one.noise_strength = 0.0
			one.phase_front = LOBES.x
			one.phase_back = LOBES.y
			one.phase_back_weight = LOBES.z
			one.sun_fade = 0.0
			one.lit_tint = sky
			one.shade_tint = sky
			one.heavy_code = (
				"#define SUNWARD (u.sunward.xyz)\n"
				+ text
				+ "float heavy_sigma(vec3 p) { return extra_sigma(p); }\n"
			)
			one.attach((land.world as WorldEnvironment).compositor, land.sun)
			air = one
		"celle":
			var folder := HERE + "volume_copia/" if said.copia == "1" else "res://volume/"
			var one: CompositorEffect = load(folder + "air_volume.gd").new()
			var inputs: RefCounted = load(folder + "air_inputs.gd").new()
			inputs.heavy = "#define SUNWARD (f.sunward.xyz)\n" + text + whole
			inputs.local = none
			one.set("sun", land.sun)
			one.set("inputs", inputs)
			one.set("fixed_delta", 1.0 / 60.0)
			one.set("length_m", float(said.portata))
			one.set("sun_gain", 1.0)
			one.set("sky_radiance", Vector3(sky.r, sky.g, sky.b))
			one.set("lobes", LOBES)
			one.set("octaves", 1)
			one.set("self_steps", 0)
			one.call("attach", land.world)
			air = one


func _hang_capture() -> void:
	eyes = Capture.new()
	var compositor := (land.world as WorldEnvironment).compositor
	var effects := compositor.compositor_effects
	effects.append(eyes)
	compositor.compositor_effects = effects


func _wait(frames: int) -> void:
	for i in frames:
		await RenderingServer.frame_post_draw


func _take(path: String) -> void:
	eyes.wanted = true
	await _wait(2)
	FileAccess.open(path, FileAccess.WRITE).store_buffer(eyes.bytes)


func _reference(path: String) -> void:
	truth.restart()
	while not truth.finished:
		await RenderingServer.frame_post_draw
	truth.save(path)


func _still(path: String) -> void:
	if truth != null:
		await _reference(path)
		await Valle.shoot(root, path + ".png", 2)
		return
	await Valle.shoot(root, path + ".png", SETTLE)
	await _take(path + "_finale.bin")
	if said.metodo == "nuda" or said.msaa == "1":
		return
	# The air's own history knows nothing of the skins: no need to settle again.
	_paint(0.0)
	await _wait(3)
	await _take(path + "_nero.bin")
	_paint(BRIGHT)
	await _wait(3)
	await _take(path + "_bianco.bin")
	_paint(-1.0)


## Every surface and the sky at one flat light; -1 gives the scene its own skins back.
func _paint(light: float) -> void:
	var env: Environment = land.environment
	if not has_meta("sky"):
		set_meta("sky", env.sky)
	if light < 0.0:
		env.sky = get_meta("sky")
	else:
		var code := Shader.new()
		code.code = "shader_type sky;\nvoid sky() { COLOR = vec3(%f); }\n" % light
		var skin := ShaderMaterial.new()
		skin.shader = code
		var sky := Sky.new()
		sky.sky_material = skin
		env.sky = sky
	for node in root.find_children("*", "GeometryInstance3D", true, false):
		var one := node as GeometryInstance3D
		if not one.has_meta("skin"):
			one.set_meta("skin", one.material_override)
		var own: StandardMaterial3D = one.get_meta("skin")
		if light < 0.0:
			one.material_override = own
			continue
		var flat := own.duplicate() as StandardMaterial3D
		flat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		flat.albedo_color = Color(light, light, light).linear_to_srgb()
		one.material_override = flat


## Sideways and turning, 7 m/s at 60 frames a second; in the house a plank crosses the sun too.
func _pose(i: int, view: String) -> void:
	var camera: Camera3D = land.camera
	camera.transform = home.translated_local(Vector3(i * 0.12, 0, -i * 0.05))
	camera.rotate_y(deg_to_rad(i * -0.5))
	if view == "casa":
		if plank == null:
			plank = MeshInstance3D.new()
			var mesh := BoxMesh.new()
			mesh.size = Vector3(0.15, 2.4, 0.7)
			plank.mesh = mesh
			root.add_child(plank)
		plank.position = Vector3(4.9, Valle.height(0.0, 0.0) + 2.1, lerpf(0.2, 2.9, i / 15.0))


func _film(view: String, folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	var first := int(said.da)
	_pose(first, view)
	if truth == null:
		await _wait(SETTLE)
	for i in range(first, int(said.fotogrammi)):
		_pose(i, view)
		if truth != null:
			truth.restart()
			while not truth.finished:
				await RenderingServer.frame_post_draw
			await _wait(1)
		else:
			await _wait(1 if said.prova == "moto" else 24)
		root.get_texture().get_image().save_png("%s%02d.png" % [folder, i])


## Glass pane, water sheet and an additive flame against the far ridges. The reference is walked
## with them hidden and then solid: foglio.py puts the true picture together from the two.
func _glass(path: String) -> void:
	var camera: Camera3D = land.camera
	var pane := QuadMesh.new()
	pane.size = Vector2(5.0, 5.5)
	_prop(pane, camera.transform * Vector3(5.0, 2.0, -15.0), Color(0.5, 0.7, 0.8, 0.35), false)
	var flame := QuadMesh.new()
	flame.size = Vector2(1.4, 2.0)
	_prop(flame, camera.transform * Vector3(-1.0, 3.3, -12.0), Color(1.0, 0.45, 0.1, 1.0), true)
	var water := PlaneMesh.new()
	water.size = Vector2(26.0, 40.0)
	_prop(water, Vector3(-15.0, -2.2, 5.0), Color(0.05, 0.12, 0.15, 0.6), false)
	if truth == null:
		await Valle.shoot(root, path + ".png", SETTLE)
		await _take(path + "_finale.bin")
		return
	for one in props:
		one.visible = false
	await _reference(path)
	for one in props:
		one.visible = true
		(one.material_override as StandardMaterial3D).transparency = (
			BaseMaterial3D.TRANSPARENCY_DISABLED
		)
		(one.material_override as StandardMaterial3D).blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	await _wait(4)
	await _reference(path + "_solidi")


func _prop(mesh: Mesh, at: Vector3, colour: Color, glow: bool) -> void:
	var one := MeshInstance3D.new()
	one.mesh = mesh
	one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skin.albedo_color = colour.linear_to_srgb()
	if glow:
		skin.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	one.material_override = skin
	if mesh is QuadMesh:
		one.basis = (land.camera as Camera3D).basis
	one.position = at
	root.add_child(one)
	props.append(one)
