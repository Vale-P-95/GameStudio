# PROTOTYPE - NOT FOR PRODUCTION
## The life of the effect: on, off, other sizes, MSAA, cuts, no fog, no shadows, every quality.
## No broken number, no memory left behind, the picture without air back as it was. Exits 1 on
## failure. SIZE=320x180 ./scatto.sh aria/prova_vita.gd
extends SceneTree

const Scena := preload("scena.gd")
const Valle := preload("res://comune/valle.gd")

var _scene: Scena
var _failed := 0


func _initialize() -> void:
	_scene = Scena.new(root, "muro")
	var sun: DirectionalLight3D = _scene.land.sun
	await _wait(3)
	var bare := root.get_texture().get_image()
	var before := _memory()
	for quality in 3:
		_scene.hang(quality, 0, true)
		_scene.look("muro")
		await _wait(6)
		await _healthy("qualita %d" % quality)
	_check("la memoria si vede crescere (byte in meno del dovuto)", 1e6 - (_memory() - before), 0.0)
	var quiet := root.get_texture().get_image()
	_check("si vede: differenza media dalla foto senz'aria", 0.02 / _apart(bare, quiet), 1.0)

	# The history must neither creep nor fade while the camera stands still.
	await _wait(30)
	var settled := root.get_texture().get_image()
	await _wait(120)
	var later := root.get_texture().get_image()
	await _wait(7)
	# What is left of the grain between two near frames is not a drift.
	var grain := _apart(later, root.get_texture().get_image())
	print("  grana fra due fotogrammi vicini: %.5f" % grain)
	_check("camera ferma, 120 fotogrammi dopo: distanza", _apart(settled, later) - grain, 0.001)

	_scene.look("valle")
	_scene.air.cut()
	await _wait(2)
	Valle.look(_scene.land, "muro")
	await _wait(1)
	var jumped := root.get_texture().get_image()
	_check(
		"salto di camera: un fotogramma dopo, distanza dalla foto ferma",
		_apart(jumped, quiet),
		0.03
	)

	for size: Vector2i in [Vector2i(200, 160), Vector2i(333, 187), Vector2i(320, 180)]:
		root.size = size
		await _wait(3)
		await _healthy("finestra %s" % size)
	for msaa: int in [Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_DISABLED]:
		root.msaa_3d = msaa as Viewport.MSAA
		await _wait(3)
		await _healthy("MSAA %d" % msaa)
	var heavy: RefCounted = _scene.air.heavy
	_scene.air.heavy = null
	await _wait(2)
	await _healthy("senza HeavyAir")
	_scene.air.heavy = heavy
	sun.shadow_enabled = false
	await _wait(3)
	await _healthy("sole senza ombre")
	sun.visible = false
	await _wait(3)
	await _healthy("notte, sole spento")
	sun.visible = true
	sun.shadow_enabled = true
	await _wait(6)
	await _healthy("ombre di nuovo accese")
	_check("  le ha ritrovate (0 = si)", 0.0 if _scene.air.call("_has_atlas") else 1.0, 0.5)

	_scene.unhang()
	await _wait(4)
	var after := root.get_texture().get_image()
	_check("spenta: distanza dalla foto senz'aria", _apart(bare, after), 0.002)
	_check("memoria rimasta sulla scheda (byte)", absf(_memory() - before), 0.0)
	for i in 5:
		_scene.hang(i % 3)
		await _wait(2)
		_scene.unhang()
		await _wait(3)
	_check("  e dopo altre cinque volte", absf(_memory() - before), 0.0)
	await _scene.close()
	print("ESITO: ", "tutto torna" if _failed == 0 else "%d prove fallite" % _failed)
	quit(1 if _failed > 0 else 0)


func _wait(frames: int) -> void:
	for i in frames:
		await RenderingServer.frame_post_draw


## Every number of the air is finite, light is not negative, transmittance stays in 0..1.
func _healthy(what: String) -> void:
	var broken := 0
	var lit := 0.0
	var v := _scene.air.read_air().to_float32_array()
	for i in range(0, v.size(), 4):
		var ok := v[i] >= 0.0 and v[i + 1] >= 0.0 and v[i + 2] >= 0.0
		ok = ok and v[i + 3] >= 0.0 and v[i + 3] <= 1.001
		ok = ok and is_finite(v[i] + v[i + 1] + v[i + 2] + v[i + 3])
		broken += 0 if ok else 1
		lit += v[i + 1]
	_check("%s: punti rotti" % what, broken, 0.0)
	_check("  aria presente (1 = niente)", 1.0 if lit <= 0.0 else 0.0, 0.0)


## Textures and buffers held by the card (bytes).
func _memory() -> float:
	var rd := RenderingServer.get_rendering_device()
	return float(
		(
			rd.get_memory_usage(RenderingDevice.MEMORY_TEXTURES)
			+ rd.get_memory_usage(RenderingDevice.MEMORY_BUFFERS)
		)
	)


func _apart(a: Image, b: Image) -> float:
	var sum := 0.0
	var count := 0
	for y in range(0, a.get_height(), 3):
		for x in range(0, a.get_width(), 3):
			var p := a.get_pixel(x, y)
			var q := b.get_pixel(x, y)
			sum += (absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)) / 3.0
			count += 1
	return sum / count


func _check(what: String, value: float, limit: float) -> void:
	var ok := value <= limit and not is_nan(value)
	_failed += 0 if ok else 1
	print("%s %s: %.5f (limite %.5f)" % ["ok     " if ok else "FALLITA", what, value, limit])
