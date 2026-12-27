# PROTOTYPE - NOT FOR PRODUCTION
## Numeric checks of the local air, on the real GLSL. Exits 1 on failure.
## ./scatto.sh vapore/prova.gd
extends SceneTree

const Air := preload("res://vapore/local_air.gd")
const HERE := "res://vapore/"
const WIND := Vector3(1.4, 0.0, 0.6)
const SUN := Vector3(0.9, 0.35, -0.2)
const EYE := Vector3(-8, 4, 12)

var _rd: RenderingDevice
var _failed := 0


func _initialize() -> void:
	_rd = RenderingServer.create_local_rendering_device()
	_mass()
	_crowd()
	_steps()
	var air := _scene()
	_ray(air)
	_grid(air, "steam, smoke, landing and room together")
	_grid(_scene(true), "steam and landing alone, outdoors")
	_screen(air)
	_march(_scene(true))
	_bad(air)
	_bad(Air.new())
	print("FAILED %d" % _failed if _failed > 0 else "ALL PASSED")
	air = null
	_rd.free()
	quit(1 if _failed > 0 else 0)


## Mass of single puffs, measured on a lattice while they grow and curl.
func _mass() -> void:
	for kind: String in ["pool_steam", "low_smoke", "landing_dust"]:
		var air := Air.new(3)
		air.burst(kind, Vector3.ZERO)
		var worst := 0.0
		for i in 3:
			air.advance(0.45 if i < 2 else 1.1, EYE, WIND, SUN)
			var one := air.snapshot()[0]
			var sum := 0.0
			for part in _run(air, 0, 144 * 144, 1):
				sum += part
			worst = maxf(worst, absf(sum / one.mass - 1.0))
		_check("mass of a curled %s at three ages, worst relative" % kind, worst, 2e-3)
	var full := Air.new(3)
	full.add_room(AABB(Vector3(-4, 0, -3), Vector3(8, 4, 6)))
	full.advance(1.0, EYE, WIND, SUN)
	full.advance(1.0, EYE, WIND, SUN)
	var got := 0.0
	for part in _run(full, 0, 144 * 144, 1):
		got += part
	_check("mass of a dusty room, relative", absf(got / full.snapshot()[0].mass - 1.0), 0.06)


## Far too many puffs: never over 64, no jump when they swap seats.
func _crowd() -> void:
	var air := Air.new(5)
	for i in 14:
		air.add_source("pool_steam", Vector3(i * 6.0 - 40.0, 0, 0))
	var most := 0
	var living := 0
	var jump := 0.0
	var born_late := 0
	var before := {}
	var spent := 1 << 30
	for i in 700:
		var began := Time.get_ticks_usec()
		air.advance(1.0 / 60.0, Vector3(i * 0.12 - 40.0, 3, 10), WIND, SUN)
		if air.living() > 90:
			spent = mini(spent, Time.get_ticks_usec() - began)
		most = maxi(most, air.drawn())
		living = maxi(living, air.living())
		var now := {}
		for one in air.snapshot():
			now[one.id] = one.part
			if before.has(one.id):
				jump = maxf(jump, absf(now[one.id] - before[one.id]))
			elif one.part > 0.05:
				born_late += 1
		for id: int in before:
			if not now.has(id):
				jump = maxf(jump, before[id])
		before = now
	print("    alive at most %d, drawn at most %d" % [living, most])
	print("    advance() with more than 90 alive, best frame here: %d us" % spent)
	_check("puffs on the card", most, 64)
	_check("the crowd really was a crowd (1 = no)", float(living < 90), 0)
	_check("largest change of the visible part of a puff in one frame at 60 fps", jump, 0.1)
	_check("puffs that appear already visible", born_late, 0)


## The same two seconds in 1 step, 20 and 240.
func _steps() -> void:
	var ends: Array[Vector3] = []
	for steps: int in [1, 20, 240]:
		var air := Air.new(9)
		air.burst("pool_steam", Vector3(0, 0, 0))
		air.burst("fall_steam", Vector3(0, 0, 0))
		for i in steps:
			air.advance(2.0 / steps, EYE, WIND, SUN)
		for one in air.snapshot():
			ends.append(one.place)
	var worst := 0.0
	for i in 2:
		worst = maxf(
			worst, maxf(ends[i].distance_to(ends[i + 2]), ends[i].distance_to(ends[i + 4]))
		)
	_check("same place whatever the time step, worst (m)", worst, 1e-3)


func _scene(outdoors := false) -> Air:
	var air := Air.new(2)
	air.add_source("pool_steam", Vector3(0, 0, 0))
	if not outdoors:
		air.add_source("low_smoke", Vector3(-9, 0, 4))
		air.add_room(AABB(Vector3(9, 0, -4), Vector3(8, 4, 7)))
	for i in 160:
		air.advance(0.05, EYE, WIND, SUN)
	air.burst("landing_dust", Vector3(-4, 0, 6))
	for i in 10:
		air.advance(0.05, EYE, WIND, SUN)
	print("    scene: %d puffs drawn" % air.drawn())
	return air


func _ray(air: Air) -> void:
	var v := _run(air, 1, 4096, 2)
	var worst := 0.0
	var room := 0.0
	var kinds := air.snapshot()
	for i in 4096:
		var off := absf(v[i * 2] - v[i * 2 + 1])
		if kinds[i % kinds.size()].radii == Vector3(4, 2, 3.5):
			room = maxf(room, off)
		else:
			worst = maxf(worst, off)
	_check("ray integral of a puff against 4000 steps, worst", worst, 1e-5)
	_check("same for the room (a sharp box: step of the sum), worst", room, 1.2e-3)


func _grid(air: Air, name: String) -> void:
	var count := 200000
	var v := _run(air, 2, count, 4)
	var wrong := 0.0
	var inside := 0
	var reads := Vector2.ZERO
	var reads_all := 0.0
	for i in count:
		wrong += v[i * 4]
		if i % 2 == 1:
			reads_all += v[i * 4 + 2] / (count / 2.0)
		if v[i * 4 + 1] > 0.0:
			inside += 1
			reads += Vector2(v[i * 4 + 2], v[i * 4 + 3])
	reads /= maxi(inside, 1)
	print("--- grid, %s: %d of %d points in the air" % [name, inside, count])
	_check("points where the grid differs from all the puffs", wrong, 0)
	_check("points really inside (1 = too few)", float(inside < count / 20), 0)
	print("    puffs read per point: %.2f anywhere in the grid" % reads_all)
	print("    inside the air: %.1f for density, %.1f with their shadows" % [reads.x, reads.y])


func _screen(air: Air) -> void:
	var count := 8000
	var v := _run(air, 3, count, 4)
	var missed := 0
	var part := 0.0
	var tile := 0.0
	var ray := 0.0
	for i in count:
		missed += int(v[i * 4] > 0.0)
		part += v[i * 4 + 1] / count
		tile += v[i * 4 + 2] / count
		ray += v[i * 4 + 3] / count
	_check("rays with air outside their tile or their span", missed, 0)
	print("    puffs per tile %.1f, per ray %.1f; walked part of the ray %.2f" % [tile, ray, part])


func _march(air: Air) -> void:
	for steps: int in [8, 16, 32]:
		var v := _run(air, 4, 512, 4, steps)
		var one := 0.0
		var mean := 0.0
		for i in 512:
			one += (v[i * 4 + 2] - v[i * 4 + 1]) ** 2 / 512.0
			mean += absf(v[i * 4 + 3] - v[i * 4 + 1]) / 512.0
		print("    %d steps, transmittance, one frame rms %.4f" % [steps, sqrt(one)])
		if steps == 16:
			_check("16 steps in the span, mean of 16 jitters, mean error", mean, 0.01)


func _bad(air: Air) -> void:
	air.advance(0.0, EYE, Vector3.ZERO, Vector3.UP)
	air.advance(-1.0, EYE, WIND, Vector3.UP)
	if air.drawn() > 0:
		air.advance(0.01, air.snapshot()[0].place, WIND, Vector3.UP)
	var sum := 0.0
	for one in _run(air, 5, 4096, 1):
		sum += one
	_check("NaN, infinite or negative values, %d puffs" % air.drawn(), sum, 0)


func _check(what: String, value: float, limit: float) -> void:
	var ok := value <= limit and not is_nan(value)
	if not ok:
		_failed += 1
	print("%s  %s: %.7f (limit %.7f)" % ["ok  " if ok else "FAIL", what, value, limit])


func _run(air: Air, mode: int, count: int, stride: int, steps := 16) -> PackedFloat32Array:
	air.update(_rd)
	var source := RDShaderSource.new()
	source.source_compute = (
		("#version 450\n#define MODE %d\n#define STEPS %d\n#define LOCAL_SET 0\n" % [mode, steps])
		+ "#define LOCAL_SUN_SEEN(p, t) step(0.0, sin(p.x * 1.3 + p.y))\n"
		+ Air.code()
		+ FileAccess.get_file_as_string(HERE + "prova.glslinc")
	)
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
		_failed += 1
		return PackedFloat32Array([NAN])
	var shader := _rd.shader_create_from_spirv(spirv)
	var pipe := _rd.compute_pipeline_create(shader)
	# Room for the last, incomplete group of 8.
	var buffer := _rd.storage_buffer_create((count + 8) * stride * 4)
	var out := RDUniform.new()
	out.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	out.binding = 0
	out.add_id(buffer)
	var all := air.uniforms()
	all.append(out)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, pipe)
	_rd.compute_list_bind_uniform_set(list, _rd.uniform_set_create(all, shader, 0), 0)
	_rd.compute_list_dispatch(list, ceili(count / 8.0), 1, 1)
	_rd.compute_list_end()
	_rd.submit()
	_rd.sync()
	var v := _rd.buffer_get_data(buffer, 0, count * stride * 4).to_float32_array()
	_rd.free_rid(buffer)
	_rd.free_rid(shader)
	return v
