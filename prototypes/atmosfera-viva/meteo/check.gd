# PROTOTYPE - NOT FOR PRODUCTION
## Smoke check of the simulation and the director API, plus relative GPU times of the compute
## passes. Run: xvfb-run -a godot --path . --rendering-method forward_plus -s res://meteo/check.gd
extends SceneTree

const Field := preload("res://meteo/weather_field.gd")

var _field: Field
var _failures := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	_field = Field.new()
	_field.auto_run = false
	root.add_child(_field)
	await process_frame
	await _advance(30.0)
	var here := Vector3.ZERO
	_field.force_storm(Vector2.ZERO, 700.0, 120.0)
	_field.wind = Vector2.ZERO
	await _advance(50.0)
	_expect("forced storm rains", _field.rain_at(here) > 0.6)
	_expect("forced storm soaks the ground", _field.wetness_at(here) > 0.8)
	_expect("storm charge builds", _field.storm_at(here) > 0.5)
	var wet := _field.wetness_at(here)
	_field.release()
	_field.clear_sky(600.0)
	await _advance(120.0)
	_expect("clear sky stops the rain", _field.rain_at(here) < 0.05)
	_expect("clear sky removes the cloud", _field.cloud_at(here) < 0.05)
	_expect("ground is still wet after the rain", _field.wetness_at(here) > 0.3)
	await _advance(240.0)
	_expect("ground dries", _field.wetness_at(here) < wet - 0.5)
	await _free_climate()
	await _time_compute()
	print("failures: ", _failures)
	quit(_failures)


func _advance(seconds: float) -> void:
	while seconds > 0.0:
		_field.advance(minf(seconds, 20.0))
		seconds -= 20.0
		await process_frame
	for i in 4:
		await process_frame


func _expect(what: String, ok: bool) -> void:
	print("PASS  " if ok else "FAIL  ", what)
	_failures += 0 if ok else 1


## How much of the map is cloudy and rainy with no director, over weather time.
func _free_climate() -> void:
	_field.wind = Vector2(14.0, 0.0)
	_field.restart()
	for minute in 4:
		await _advance(150.0)
		var cloudy := 0
		var rainy := 0
		for x in 32:
			for z in 32:
				var point := Vector3(x, 0.0, z) * _field.map_size / 32.0
				cloudy += 1 if _field.cloud_at(point) > 0.35 else 0
				rainy += 1 if _field.rain_at(point) > 0.1 else 0
		print(
			(
				"free climate t=%d s: cloudy %d%%, rainy %d%%"
				% [(minute + 1) * 150, cloudy * 100 / 1024, rainy * 100 / 1024]
			)
		)


func _time_compute() -> void:
	var rd := RenderingServer.get_rendering_device()
	var sums := [0.0, 0.0]
	for i in 10:
		rd.capture_timestamp("weather_a")
		_field._dispatch(0.25, false)
		rd.capture_timestamp("weather_b")
		_field._bake()
		rd.capture_timestamp("weather_c")
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var stamps := {}
		for index in rd.get_captured_timestamps_count():
			stamps[rd.get_captured_timestamp_name(index)] = rd.get_captured_timestamp_gpu_time(
				index
			)
		if stamps.has("weather_c"):
			sums[0] += (stamps["weather_b"] - stamps["weather_a"]) / 1000000.0
			sums[1] += (stamps["weather_c"] - stamps["weather_b"]) / 1000000.0
	print("llvmpipe ms per update: simulation %.2f, cloud bake %.2f" % [sums[0] / 10, sums[1] / 10])
