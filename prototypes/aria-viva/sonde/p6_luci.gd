## Sonda 6: trova il buffer delle luci direzionali (matrici delle cascate) provando i contatori
## bassi, e confronta le sue matrici con quelle rifatte da p3_raggi.gd.
extends SceneTree
const Base := preload("base.gd")
const Rays := preload("p3_raggi.gd")
const SIZE := 8 * 464 # MAX_DIRECTIONAL_LIGHTS * sizeof(DirectionalLightData)
var s: Dictionary
var n := 0
func _initialize() -> void:
	s = Base.scene(root)
func _process(_d: float) -> bool:
	n += 1
	if n < 5:
		return false
	var rd := RenderingServer.get_rendering_device()
	var t0 := Time.get_ticks_usec()
	Engine.print_error_messages = false
	var hits: Array[RID] = []
	for counter in range(2, 1600):
		for seat in 40:
			var rid := rid_from_int64(counter << 32 | seat)
			if rd.buffer_get_data(rid, SIZE - 4, 4).size() == 4 and rd.buffer_get_data(rid, SIZE, 4).is_empty():
				hits.append(rid)
	Engine.print_error_messages = true
	print("provati in ms ", (Time.get_ticks_usec() - t0) / 1000, " buffer di quella misura: ", hits.size())
	var c: Camera3D = s.cam
	var mine := Rays.cascades(s.sun, c.global_transform, c, 640.0 / 360.0, 4096.0)
	for rid in hits:
		var f := rd.buffer_get_data(rid).slice(0, 464).to_float32_array()
		print(rid, " direzione ", Vector3(f[0], f[1], f[2]), " tagli ", f.slice(40, 44), " attesi ", mine.splits, " z ", f.slice(32, 36), " attesi ", mine.ranges)
		for i in 4:
			var view: Projection = mine.maps[i] * Projection(c.global_transform)
			var worst := 0.0
			for col in 4:
				for row in 4:
					worst = maxf(worst, absf(view[col][row] - f[44 + i * 16 + col * 4 + row]))
			print("cascata ", i, " scarto massimo ", worst)
	return true
