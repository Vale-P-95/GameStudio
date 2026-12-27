## Sonda 5: shader_type fog che legge una nostra Texture3DRD, da materiale e da globale.
extends SceneTree
const Base := preload("base.gd")
const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 8) in;
layout(rgba16f, set = 0, binding = 0) uniform restrict writeonly image3D volume;
void main() { ivec3 at = ivec3(gl_GlobalInvocationID); imageStore(volume, at, vec4(at.x < 16 ? vec3(1, 0, 0) : vec3(0, 1, 0), 1.0)); }"""
class Fill:
	extends CompositorEffect
	var tex := Texture3DRD.new()
	var map: RID
	func _render_callback(_t: int, _d: RenderData) -> void:
		if map.is_valid():
			return
		var rd := RenderingServer.get_rendering_device()
		var shader := Base.compile(rd, CODE)
		var f := RDTextureFormat.new()
		f.texture_type = RenderingDevice.TEXTURE_TYPE_3D
		f.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
		f.width = 32
		f.height = 32
		f.depth = 32
		f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		map = rd.texture_create(f, RDTextureView.new())
		Base.run(rd, shader, rd.compute_pipeline_create(shader), [Base.uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 0, [map])], PackedByteArray(), Vector3i(4, 4, 4))
		tex.texture_rd_rid = map
		RenderingServer.global_shader_parameter_set(&"aria", tex.get_rid())
var n := 0
func _initialize() -> void:
	RenderingServer.global_shader_parameter_add(&"aria", RenderingServer.GLOBAL_VAR_TYPE_SAMPLER3D, RID())
	var s := Base.scene(root)
	s.env.volumetric_fog_enabled = true
	s.env.volumetric_fog_density = 0.0
	s.env.volumetric_fog_temporal_reprojection_enabled = false
	var fill := Fill.new()
	fill.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	s.node.compositor.compositor_effects = [fill]
	for kind: String in ["uniform", "global uniform"]:
		var code := Shader.new()
		code.code = "shader_type fog;\n%s sampler3D aria;\nvoid fog() { DENSITY = 0.4; ALBEDO = vec3(0.0); EMISSION = texture(aria, UVW).rgb; }" % kind
		var skin := ShaderMaterial.new()
		skin.shader = code
		if kind == "uniform":
			skin.set_shader_parameter("aria", fill.tex)
		var fog := FogVolume.new()
		fog.size = Vector3(4, 4, 4)
		fog.position = Vector3(-4 if kind == "uniform" else 4, 2, -2)
		fog.material = skin
		root.add_child(fog)
func _process(_d: float) -> bool:
	n += 1
	if n < 12:
		return false
	root.get_texture().get_image().save_png("user://p5.png")
	return true
