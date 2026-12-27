## Sonda 4: strada pulita per l'ombra del sole. Un SubViewport ortografico nel verso del sole,
## stesso mondo; un CompositorEffect copia la sua profondita' in una nostra R32F.
## Prova anche: "ritrova" (l'atlante e la nebbia ricreati a gioco avviato vengono ritrovati).
extends SceneTree
const Base := preload("base.gd")
const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2D depth;
layout(r32f, set = 0, binding = 1) uniform restrict writeonly image2D sheet;
void main() { ivec2 at = ivec2(gl_GlobalInvocationID.xy); imageStore(sheet, at, texelFetch(depth, at, 0)); }"""
class Copy:
	extends CompositorEffect
	var shader: RID
	var pipe: RID
	var soft: RID
	var sheet: RID
	var frames := 0
	func _render_callback(_t: int, d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		var b := d.get_render_scene_buffers() as RenderSceneBuffersRD
		var size := b.get_internal_size()
		if not sheet.is_valid():
			shader = Base.compile(rd, CODE)
			pipe = rd.compute_pipeline_create(shader)
			soft = rd.sampler_create(RDSamplerState.new())
			var f := RDTextureFormat.new()
			f.format = RenderingDevice.DATA_FORMAT_R32_SFLOAT
			f.width = size.x
			f.height = size.y
			f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
			sheet = rd.texture_create(f, RDTextureView.new())
		Base.run(rd, shader, pipe, [
			Base.uniform(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 0, [soft, b.get_depth_layer(0)]),
			Base.uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 1, [sheet])
		], PackedByteArray(), Vector3i(ceili(size.x / 8.0), ceili(size.y / 8.0), 1))
		frames += 1
class Watch:
	extends CompositorEffect
	var trap: Base.Trap
	var opening := true
	var want := false
	func _render_callback(_t: int, _d: RenderData) -> void:
		if not want:
			return
		if opening:
			trap = Base.Trap.new(RenderingServer.get_rendering_device())
			trap.open()
			opening = false
var s: Dictionary
var copy := Copy.new()
var head := Watch.new()
var tail: Closer
var n := 0
class Closer:
	extends CompositorEffect
	var head: Watch
	func _render_callback(_t: int, _d: RenderData) -> void:
		if head.want and head.trap != null:
			var rd := RenderingServer.get_rendering_device()
			for rid in head.trap.close():
				var f := rd.texture_get_format(rid)
				print("ritrovata: formato ", f.format, " ", f.width, "x", f.height, "x", f.depth, " uso ", f.usage_bits)
			head.want = false
func _initialize() -> void:
	s = Base.scene(root)
	var eye := SubViewport.new()
	eye.size = Vector2i(512, 512)
	eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	eye.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	root.add_child(eye)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 40.0
	cam.near = 0.1
	cam.far = 100.0
	eye.add_child(cam)
	# Il sole sta su uno strato che questa camera non vede: cosi' non rifa' (e non sporca) le cascate.
	s.sun.layers = 1 << 19
	cam.cull_mask = 1
	cam.environment = Environment.new()
	cam.transform = Transform3D(s.sun.basis, s.sun.basis.z * 50.0)
	copy.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	cam.compositor = Compositor.new()
	cam.compositor.compositor_effects = [copy]
	head.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	tail = Closer.new()
	tail.head = head
	tail.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
	s.node.compositor.compositor_effects = [head, tail]
	s.env.volumetric_fog_enabled = true
func _process(_d: float) -> bool:
	n += 1
	# Ombre e nebbia esistono gia'. Si fanno buttare al motore, poi la trappola prende i posti
	# appena liberati e il motore, rifacendole, ci ricade.
	if n == 6:
		s.env.volumetric_fog_enabled = false
	if n == 8:
		RenderingServer.directional_shadow_atlas_set_size(2048, true)
		s.env.volumetric_fog_enabled = true
		head.want = true
	if n < 14:
		return false
	var rd := RenderingServer.get_rendering_device()
	var f := rd.texture_get_data(copy.sheet, 0).to_float32_array()
	var low := 9.0
	var high := -9.0
	for v in f:
		low = minf(low, v)
		high = maxf(high, v)
	# Prova di senso: la cima del pilastro in (-3, 6, -4) vista dal sole.
	var to: Transform3D = Transform3D(s.sun.basis, s.sun.basis.z * 50.0).affine_inverse()
	var p := to * Vector3(-3, 6, -4)
	var at := Vector2i(int((p.x / 40.0 + 0.5) * 512), int((0.5 - p.y / 40.0) * 512))
	print("copie ", copy.frames, " min ", low, " max ", high, " letta ", f[at.y * 512 + at.x], " attesa ", 1.0 - (-p.z - 0.1) / 99.9)
	return true
