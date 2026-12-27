## Sonda 1: trova i RID interni del motore (volume della nebbia, atlante delle ombre del sole).
extends SceneTree
const Base := preload("base.gd")
class Eye:
	extends CompositorEffect
	var tail := false
	var other: Eye
	var trap: Base.Trap
	var done := false
	var n := 0
	func _render_callback(_t: int, _d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		n += 1
		if not tail and trap == null:
			trap = Base.Trap.new(rd)
			trap.open()
			print("aperta al fotogramma ", n)
		elif tail and not done and other.trap != null:
			done = true
			var t0 := Time.get_ticks_usec()
			var found := other.trap.close()
			print("trovate ", found.size(), " in us ", Time.get_ticks_usec() - t0)
			for rid in found:
				var f := rd.texture_get_format(rid)
				print(rid.get_id() >> 32, ":", rid.get_id() & 0xffffffff, " tipo ", f.texture_type, " formato ", f.format, " ", f.width, "x", f.height, "x", f.depth, " uso ", f.usage_bits)
func _initialize() -> void:
	var s := Base.scene(root)
	s.env.volumetric_fog_enabled = true
	var a := Eye.new()
	a.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	var b := Eye.new()
	b.tail = true
	b.other = a
	b.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
	s.node.compositor.compositor_effects = [a, b]
	create_timer(3.0).timeout.connect(quit)
