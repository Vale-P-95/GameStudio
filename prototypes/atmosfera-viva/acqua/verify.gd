# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Numeric checks of the simulation, read back from the GPU. Run with --fixed-fps 60.
## Prints one line per check with the measured values.

const LivingWaterScript := preload("res://acqua/living_water.gd")
const SIDE := 256
const TEXEL := 0.08
# A wall (dry bed) for world x greater than this.
const WALL_X := 4.0

var _failed := 0


func _ready() -> void:
	await _check_ring_and_wall()
	await _check_still_body()
	await _check_window_follow()
	await _check_foam_fades()
	print("failed checks: %d" % _failed)
	get_tree().quit(1 if _failed > 0 else 0)


func _make(wall: bool, focus: Node3D = null) -> LivingWaterScript:
	var water := LivingWaterScript.new()
	water.resolution = SIDE
	water.texel_size = TEXEL
	water.bed_resolution = SIDE
	water.bed_rect = Rect2(-10.24, -10.24, 20.48, 20.48)
	water.wind = Vector2.ZERO
	water.wind_chop = 0.0
	water.focus = focus
	add_child(water)
	var depths := PackedFloat32Array()
	depths.resize(SIDE * SIDE)
	for z in SIDE:
		for x in SIDE:
			var world_x := -10.24 + (x + 0.5) * TEXEL
			depths[z * SIDE + x] = -1.0 if wall and world_x > WALL_X else 3.0
	water.setup(depths)
	return water


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _read(water: LivingWaterScript) -> Image:
	return Image.create_from_data(SIDE, SIDE, false, Image.FORMAT_RGBAH, water.debug_read_surface())


# Root mean square height in a square of `half` metres around a world point.
func _energy(water: LivingWaterScript, image: Image, at: Vector2, half: float) -> float:
	var centre := Vector2i(((at - water.window_position()) / TEXEL).floor())
	var reach := int(half / TEXEL)
	var total := 0.0
	var count := 0
	for y in range(centre.y - reach, centre.y + reach + 1):
		for x in range(centre.x - reach, centre.x + reach + 1):
			var h := image.get_pixel(x, y).r
			total += h * h
			count += 1
	return sqrt(total / count)


func _report(label: String, ok: bool, values: String) -> void:
	print("%s %s: %s" % ["PASS" if ok else "FAIL", label, values])
	if not ok:
		_failed += 1


# A ring from one stone: with a wall nearby, the echo must be stronger than in open water.
func _check_ring_and_wall() -> void:
	var walled := _make(true)
	var open := _make(false)
	await _frames(2)
	for water: LivingWaterScript in [walled, open]:
		water.splash(Vector3(2.0, 0.0, 0.0), 0.4, 0.15)
	await _frames(180)
	var probe := Vector2(0.0, 0.0)
	var a := _read(walled)
	var b := _read(open)
	var echo := Image.create(SIDE, SIDE, false, Image.FORMAT_RGBAH)
	for y in SIDE:
		for x in SIDE:
			echo.set_pixel(x, y, Color(a.get_pixel(x, y).r - b.get_pixel(x, y).r, 0.0, 0.0))
	var returned := _energy(walled, echo, probe, 1.0)
	var direct := _energy(open, b, probe, 1.0)
	_report(
		"wave echoes off the wall",
		returned > direct * 0.2,
		"echo rms %.5f m against %.5f m of open water" % [returned, direct]
	)
	var dry := _energy(walled, _read(walled), Vector2(5.5, 0.0), 0.8)
	_report("dry cells stay flat", dry == 0.0, "rms %.6f m" % dry)
	walled.queue_free()
	open.queue_free()


func _check_still_body() -> void:
	var water := _make(false)
	var body := Node3D.new()
	add_child(body)
	water.add_body(body, 0.5, 0.15)
	await _frames(60)
	var still := _energy(water, _read(water), Vector2.ZERO, 2.0)
	for i in 60:
		body.position.x += 1.2 / 60.0
		await get_tree().process_frame
	var moving := _energy(water, _read(water), Vector2(1.0, 0.0), 2.0)
	_report(
		"only a moving body makes waves",
		still < 0.0001 and moving > 0.001,
		"rms %.6f m still, %.5f m moving" % [still, moving]
	)
	water.queue_free()
	body.queue_free()


# The same splash with a window that stays and one that moves: the wave must stay in place.
func _check_window_follow() -> void:
	var anchor := Node3D.new()
	add_child(anchor)
	var moving := _make(false, anchor)
	var fixed := _make(false)
	await _frames(2)
	for water: LivingWaterScript in [moving, fixed]:
		water.splash(Vector3.ZERO, 0.4, 0.15)
	for i in 60:
		anchor.position.x += 2.0 / 60.0
		await get_tree().process_frame
	var a := _read(moving)
	var b := _read(fixed)
	var difference := 0.0
	var reference := 0.0
	for y in range(-20, 21):
		for x in range(-20, 21):
			var world := Vector2(x, y) * TEXEL * 2.0
			var at_a := Vector2i(((world - moving.window_position()) / TEXEL).round())
			var at_b := Vector2i(((world - fixed.window_position()) / TEXEL).round())
			var ha := a.get_pixelv(at_a).r
			var hb := b.get_pixelv(at_b).r
			difference += (ha - hb) * (ha - hb)
			reference += hb * hb
	var error := sqrt(difference / maxf(reference, 1e-12))
	var moved := fixed.window_position().distance_to(moving.window_position())
	_report(
		"window scroll keeps the wave in place",
		moved > 1.5 and error < 0.1,
		"window moved %.2f m, relative error %.4f" % [moved, error]
	)
	moving.queue_free()
	fixed.queue_free()
	anchor.queue_free()


func _foam_sum(water: LivingWaterScript) -> float:
	var image := _read(water)
	var total := 0.0
	for y in range(0, SIDE, 2):
		for x in range(0, SIDE, 2):
			total += image.get_pixel(x, y).a
	return total


func _check_foam_fades() -> void:
	var water := _make(false)
	await _frames(2)
	water.splash(Vector3.ZERO, 0.8, 0.0, 1.0)
	await _frames(20)
	var born := _foam_sum(water)
	await _frames(360)
	var later := _foam_sum(water)
	_report(
		"foam persists then fades",
		born > 5.0 and later < born * 0.1,
		"%.1f -> %.1f" % [born, later]
	)
	water.queue_free()
