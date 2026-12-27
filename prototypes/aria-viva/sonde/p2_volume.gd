## Sonda 2: il nostro volume dentro quello del motore.
## Modo "storia": scriviamo luce+densita' nella texture della STORIA a PRE_OPAQUE, riproiezione 1.0:
## il motore copia, integra e tutti (opachi, cielo, vetri) leggono la nostra aria.
## Modo "dopo": scriviamo la mappa integrata a POST_OPAQUE: la vedono solo cielo e vetri.
## Uso: run.sh p2_volume.gd -- storia|dopo|spento [msaa] [mossa]
extends SceneTree
const Base := preload("base.gd")
const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rgba16f, set = 0, binding = 0) uniform restrict writeonly image3D volume;
layout(push_constant, std430) uniform P { float sigma; float length_m; float spread; int mode; } p;
void main() {
	ivec3 at = ivec3(gl_GlobalInvocationID); ivec3 size = imageSize(volume);
	if (any(greaterThanEqual(at, size))) return;
	vec3 light = at.x < size.x / 2 ? vec3(1.0, 0.2, 0.05) : vec3(0.05, 0.8, 0.2);
	if (p.mode == 0) { imageStore(volume, at, vec4(light * p.sigma, p.sigma)); return; }
	float z = p.length_m * pow((float(at.z) + 0.5) / float(size.z), p.spread);
	float t = exp(-p.sigma * z);
	imageStore(volume, at, vec4(light * (1.0 - t), t));
}"""
const SIGMA := 0.08
class Head:
	extends CompositorEffect
	var trap: Base.Trap
	var maps := {}
	var mode := ""
	var shader: RID
	var pipe: RID
	func _render_callback(_t: int, _d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		if trap == null:
			shader = Base.compile(rd, CODE)
			pipe = rd.compute_pipeline_create(shader)
			trap = Base.Trap.new(rd)
			trap.open()
		elif mode == "storia":
			fill(rd, maps["storia"], 0)
	func fill(rd: RenderingDevice, map: RID, kind: int) -> void:
		var f := rd.texture_get_format(map)
		var push := PackedFloat32Array([SIGMA, 64.0, 2.0]).to_byte_array()
		push.append_array(PackedInt32Array([kind]).to_byte_array())
		Base.run(rd, shader, pipe, [Base.uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 0, [map])], push, Vector3i(ceili(f.width / 8.0), ceili(f.height / 8.0), f.depth))
class Tail:
	extends CompositorEffect
	var head: Head
	func _render_callback(_t: int, _d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		if head.maps.is_empty():
			for rid in head.trap.close():
				var f := rd.texture_get_format(rid)
				if f.texture_type == RenderingDevice.TEXTURE_TYPE_3D and f.format == RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT:
					head.maps[{136: "luce", 265: "storia", 9: "finale"}[f.usage_bits]] = rid
			print(head.maps)
		if head.mode == "dopo":
			head.fill(rd, head.maps["finale"], 1)
var s: Dictionary
var n := 0
var args: PackedStringArray
func _initialize() -> void:
	args = OS.get_cmdline_user_args()
	s = Base.scene(root, "msaa" in args)
	RenderingServer.environment_set_volumetric_fog_filter_active(false)
	var e: Environment = s.env
	e.volumetric_fog_enabled = args[0] != "spento"
	e.volumetric_fog_density = 0.0
	e.volumetric_fog_length = 64.0
	e.volumetric_fog_temporal_reprojection_amount = 1.0
	if e.volumetric_fog_enabled:
		var a := Head.new()
		a.mode = args[0]
		a.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
		var b := Tail.new()
		b.head = a
		b.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
		s.node.compositor.compositor_effects = [a, b]
func _process(_d: float) -> bool:
	n += 1
	if "mossa" in args:
		s.cam.position.x = n * 0.3 - 4.0
		s.cam.rotation.y = n * 0.03
	if n < 14:
		return false
	var img := root.get_texture().get_image()
	img.save_png("user://p2_%s.png" % "_".join(args))
	for at: Vector2i in [Vector2i(150, 150), Vector2i(320, 300), Vector2i(500, 160), Vector2i(500, 20)]:
		print(at, " ", img.get_pixelv(at).srgb_to_linear())
	return true
