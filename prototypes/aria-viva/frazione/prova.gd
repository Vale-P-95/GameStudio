# PROTOTYPE - NOT FOR PRODUCTION
## Numeric checks of the real GLSL of AirFraction, on the CPU Vulkan device. Exits 1 on failure.
## ./scatto.sh frazione/prova.gd
extends SceneTree

const FOLDER := "res://frazione/"

var _rd: RenderingDevice
var _failed := 0


func _initialize() -> void:
	_rd = RenderingServer.create_local_rendering_device()
	_closed_form()
	_small_x()
	_phase()
	_fraction(0.0, "uniform noise off")
	_fraction(1.0, "noise 0.85 and heavy air")
	print("FAILED %d" % _failed if _failed > 0 else "ALL PASSED")
	quit(1 if _failed > 0 else 0)


func _closed_form() -> void:
	var v := _run(0, 512, 4, 0.0)
	var worst := 0.0
	var inverse := 0.0
	for i in 512:
		var closed := v[i * 4]
		var sum := v[i * 4 + 1]
		worst = maxf(worst, absf(closed - sum) / maxf(sum, 1e-3))
		inverse = maxf(inverse, absf(v[i * 4 + 3] - v[i * 4 + 2]) / maxf(v[i * 4 + 2], 1e-3))
	_check("closed form against 4096 steps, worst relative", worst, 1e-3)
	_check("inverse: tau(distance(x)) = x, worst relative", inverse, 2e-3)


func _small_x() -> void:
	var v := _run(1, 281, 2, 0.0)
	var worst := 0.0
	for i in 281:
		var x: float = v[i * 2]
		# 64-bit series up to the sixth term: exact to far below float32 for |x| < 1e-2.
		var real := 1.0 - x / 2.0 + x * x / 6.0 - x ** 3 / 24.0 + x ** 4 / 120.0 - x ** 5 / 720.0
		if absf(x) > 0.5:
			real = (1.0 - exp(-x)) / x
		worst = maxf(worst, absf(v[i * 2 + 1] - real) / absf(real))
	_check("(1-exp(-x))/x for |x| from 1e-8 to 1e6, worst relative", worst, 2e-5)


func _phase() -> void:
	var v := _run(2, 1, 4, 0.0)
	_check("phase integral over the sphere, error", absf(v[0] - 1.0), 1e-3)
	_check("phase sign: side / toward the sun", v[2] / v[1], 0.2)
	_check("phase sign: away / toward the sun", v[3] / v[1], 0.2)


func _fraction(rough: float, name: String) -> void:
	var count := 256
	var v := _run(3, count, 7, rough)
	var fine := 0.0
	var fine_t := 0.0
	var bias := 0.0
	var spread := 0.0
	var naive := 0.0
	var mean_light := 0.0
	for i in count:
		var at := i * 7
		fine = maxf(fine, absf(v[at + 2] - v[at]))
		fine_t = maxf(fine_t, absf(v[at + 3] - v[at + 1]))
		bias += absf(v[at + 4] - v[at]) / count
		spread += v[at + 5] ** 2 / count
		naive += v[at + 6] ** 2 / count
		mean_light += v[at] / count
	print("--- %s: %d rays, mean in-scatter %.3f (0..1)" % [name, count, mean_light])
	_check("march with 512 lookups against truth, worst", fine, 0.03)
	_check("its 1-T against truth, worst", fine_t, 0.02)
	_check("12 lookups, mean of 64 jitters (what history gives), mean error", bias, 0.012)
	_check("12 lookups, one frame, rms", sqrt(spread), 0.08)
	print("    same 12 lookups at equal distances, one frame, rms: %.4f" % sqrt(naive))


func _check(what: String, value: float, limit: float) -> void:
	var ok := value <= limit and not is_nan(value)
	if not ok:
		_failed += 1
	print("%s  %s: %.6f (limit %.6f)" % ["ok  " if ok else "FAIL", what, value, limit])


func _run(mode: int, count: int, stride: int, rough: float) -> PackedFloat32Array:
	var body := _text("prova.glslinc").replace("#include_march", _text("air_march.glslinc"))
	body = _text("air_math.glslinc") + body
	var head := "#version 450\n#define MODE %d\n#define STRIDE %d\n#define ROUGH %.2f\n"
	var source := RDShaderSource.new()
	source.source_compute = head % [mode, stride, rough] + body
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
		quit(1)
	var shader := _rd.shader_create_from_spirv(spirv)
	var pipe := _rd.compute_pipeline_create(shader)
	var zero := PackedByteArray()
	zero.resize(count * stride * 4)
	var buffer := _rd.storage_buffer_create(zero.size(), zero)
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	one.binding = 0
	one.add_id(buffer)
	var uniforms := _rd.uniform_set_create([one], shader, 0)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, pipe)
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	_rd.compute_list_dispatch(list, count, 1, 1)
	_rd.compute_list_end()
	_rd.submit()
	_rd.sync()
	var out := _rd.buffer_get_data(buffer).to_float32_array()
	_rd.free_rid(buffer)
	_rd.free_rid(shader)
	return out


func _text(file: String) -> String:
	return FileAccess.get_file_as_string(FOLDER + file) + "\n"
