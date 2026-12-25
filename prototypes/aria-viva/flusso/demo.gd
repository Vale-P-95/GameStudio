## PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the heavy air on the test valley.
## `./scatto.sh flusso/demo.gd -- mappa` six moments of one night and its morning, from above.
## `./scatto.sh flusso/demo.gd -- vista valle,muro [seconds,...] [wind x,wind z]`: 128 plain steps.
## `./scatto.sh flusso/demo.gd -- alba [view]` eight moments from the dawn to the morning.
## `./scatto.sh flusso/demo.gd -- moto muro 200` six pictures a second apart, somebody walks by.
extends SceneTree

const Air := preload("heavy_air.gd")
const Valle := preload("res://comune/valle.gd")
const March := preload("marcia.gd")
const SIDE := 256
const DX := 2.0
## Seconds of simulation and night (1) or day (0) for the six squares of the map.
const MOMENTS: Array[Vector2] = [
	Vector2(20, 1),
	Vector2(60, 1),
	Vector2(120, 1),
	Vector2(240, 1),
	Vector2(300, 0),
	Vector2(360, 0)
]

## Seconds of the fog between two moments of `alba`.
const DAWN_STEP := 18.0

var _rd: RenderingDevice
var _air := Air.new()
var _maps: Array[RID] = []
var _wind := Vector2(0.5, 0.2)
var _time := 0.0


func _initialize() -> void:
	_rd = RenderingServer.get_rendering_device()
	var args := OS.get_cmdline_user_args()
	_air.setup(_rd)
	_ground()
	_air.follow(Vector3.ZERO)
	if args.size() > 3:
		var parts := args[3].split_floats(",")
		_wind = Vector2(parts[0], parts[1])
	if args.is_empty() or args[0] == "mappa":
		await _sheet()
	elif args[0] == "alba":
		await _dawn(args[1] if args.size() > 1 else "valle")
	elif args[0] == "moto":
		await _motion(args[1], args[2].to_float())
	else:
		var times := args[2] if args.size() > 2 else "240"
		await _views(args[1].split(","), times.split_floats(","))
	_air.release()
	for map in _maps:
		_rd.free_rid(map)
	quit()


## Ground of the valley: 0.5 m a texel around the house, 8 m a texel as far as the wide level goes.
func _ground() -> void:
	var fine := _map(Rect2(-128, -128, 256, 256), 512)
	var wide := _map(Rect2(-1024, -1024, 2048, 2048), 256)
	_air.set_ground(
		fine, Vector4(-128, -128, 0.5, 512), wide, Vector4(-1024, -1024, 8.0, 256), true
	)


func _map(rect: Rect2, count: int) -> RID:
	var lands := Valle.obstacles(rect, count)
	var floats := PackedFloat32Array()
	floats.resize(count * count * 4)
	for k in lands.size():
		var x := rect.position.x + (k % count + 0.5) * rect.size.x / count
		var z := rect.position.y + (k / count + 0.5) * rect.size.y / count
		floats[k * 4] = lands[k].x
		floats[k * 4 + 1] = lands[k].y
		# The wood on the right holds the air back.
		var wood := (
			x > 14.0 and x < 105.0 and z > -90.0 and z < 45.0 and Vector2(x, z).length() > 38.0
		)
		floats[k * 4 + 2] = 0.08 if wood else 0.0
	var form := RDTextureFormat.new()
	form.width = count
	form.height = count
	form.format = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	var map := _rd.texture_create(form, RDTextureView.new(), [floats.to_byte_array()])
	_maps.append(map)
	return map


## The night leaves the hollows full, then the sun climbs and the fog breaks into shreds.
func _dawn(view: String) -> void:
	_go(240.0, 1.0)
	var valley := Valle.build(root, view)
	var march := _marcher(valley)
	var light: DirectionalLight3D = valley.sun
	var env: Environment = valley.environment
	var paint := env.sky.sky_material as ProceduralSkyMaterial
	var heading: float = (Valle.VIEWS[view][3] as Vector2).y
	var sheet := Image.create(4 * 640, 2 * 360, false, Image.FORMAT_RGB8)
	for n in 8:
		var day := n / 7.0
		var turn := deg_to_rad(heading + 12.0 * day)
		var up := deg_to_rad(lerpf(3.0, 32.0, day))
		var to_sun := Vector3(cos(up) * sin(turn), sin(up), cos(up) * cos(turn))
		var shine := smoothstep(-0.12, 0.45, day)
		light.basis = Basis.looking_at(-to_sun, Vector3.UP)
		light.light_energy = 1.7 * shine
		light.light_color = Color(1.0, 0.66, 0.4).lerp(
			Color(1.0, 0.9, 0.74), smoothstep(0.0, 0.7, day)
		)
		env.ambient_light_energy = lerpf(0.26, 0.45, day)
		paint.sky_top_color = Color(0.2, 0.28, 0.46).lerp(Color(0.3, 0.46, 0.72), day)
		paint.sky_horizon_color = Color(0.72, 0.56, 0.5).lerp(Color(0.8, 0.8, 0.76), day)
		march.sun = to_sun
		march.power = shine
		march.golden = 1.0 - smoothstep(0.0, 0.8, day)
		march.sky = lerpf(0.6, 1.0, day)
		_air.sun = to_sun
		if n > 0:
			_go(240.0 + n * DAWN_STEP, 1.0 - smoothstep(0.0, 0.4, day))
		_say(1.0 - smoothstep(0.0, 0.4, day))
		march.time = _time
		var path := "res://out/flusso/alba_%d.png" % n
		var picture: Image = await Valle.shoot(root, path, 3)
		picture.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(picture, Rect2i(0, 0, 640, 360), Vector2i(n % 4 * 640, n / 4 * 360))
	sheet.save_jpg("res://out/flusso/alba.jpg", 0.9)
	await _stop(march)


## Goes on to `seconds`, the wide level in step with the near one.
func _go(seconds: float, night: float) -> void:
	_air.conditions(_wind, night)
	while _time < seconds:
		_air.advance(Air.Level.FAR, 5)
		_air.advance(Air.Level.NEAR, 20)
		_air.get_layer(Air.Level.NEAR)
		_time += 20.0 * Air.STEP[Air.Level.NEAR]


func _sheet() -> void:
	var sheet := Image.create(3 * 400, 2 * 400, false, Image.FORMAT_RGB8)
	for n in MOMENTS.size():
		_go(MOMENTS[n].x, MOMENTS[n].y)
		var picture := _from_above(400)
		sheet.blit_rect(picture, Rect2i(0, 0, 398, 398), Vector2i(n % 3 * 400, n / 3 * 400))
		_say(MOMENTS[n].y)
	DirAccess.make_dir_recursive_absolute("res://out/flusso")
	sheet.save_png("res://out/flusso/mappa.png")
	await process_frame


func _say(night: float) -> void:
	var layer := _air.get_layer(Air.Level.NEAR)
	var speed := _air.get_speeds(Air.Level.NEAR)
	var words := "t %.0f s, notte %.0f:" % [_time, night]
	var places := {
		"fondo": Vector2(-22, -12),
		"prima del muro": Vector2(-24, 12),
		"dopo il muro": Vector2(-25, 0),
		"a monte della casa": Vector2(0, 8),
		"costa": Vector2(-60, 0),
		"fondo a 80 m": Vector2(-24, -80),
	}
	for name: String in places:
		var at: Vector2 = places[name] / DX
		var k := (floori(at.y) & 255) * SIDE + (floori(at.x) & 255)
		var v := Vector2(speed[k * 2], speed[k * 2 + 1])
		words += " %s %.2f m %.2f m/s," % [name, layer[k * 2], v.length()]
	print(words)


## The 200 m around the house: ground with its light, fog as thickness, arrows for the speed.
func _from_above(pixels: int) -> Image:
	var image := Image.create(pixels, pixels, false, Image.FORMAT_RGB8)
	var layer := _air.get_layer(Air.Level.NEAR)
	var land := _air.get_land(Air.Level.NEAR)
	var speed := _air.get_speeds(Air.Level.NEAR)
	var scale := 200.0 / pixels
	var last := -99
	for j in pixels:
		for i in pixels:
			var at := (Vector2(i, j) - Vector2.ONE * pixels * 0.5) * scale
			var ground := Valle.height(at.x, at.y)
			var lit := (Valle.height(at.x + 1.0, at.y + 1.0) - ground) * 0.6 + 0.42
			var band := floori(ground / 2.0)
			if band != last and i > 0:
				lit *= 0.8
			last = band
			var colour := Color(0.34, 0.42, 0.22) * clampf(lit + 0.2, 0.1, 1.0)
			var h := _smooth_h(layer, at / DX)
			var tint := Color(0.3, 0.45, 0.75).lerp(Color(1, 1, 1), clampf(h / 9.0, 0.0, 1.0))
			image.set_pixel(i, j, colour.lerp(tint, clampf(h * 0.45, 0.0, 0.92)))
	var a: Vector2 = Valle.WALL[0]
	var b: Vector2 = Valle.WALL[1]
	_line(image, a / scale, b / scale, Color(0.9, 0.2, 0.1))
	var half := Vector2(Valle.HOUSE_SIZE.x, Valle.HOUSE_SIZE.z) * 0.5 / scale
	image.fill_rect(
		Rect2i(Vector2i(-half) + Vector2i.ONE * (pixels / 2), Vector2i(half * 2.0)),
		Color(0.6, 0.15, 0.1)
	)
	for j in range(-48, 49, 5):
		for i in range(-48, 49, 5):
			var k := (j & 255) * SIDE + (i & 255)
			var v := Vector2(speed[k * 2], speed[k * 2 + 1])
			if layer[k * 2] > 0.1 and v.length() > 0.03 and land[k * 4] < 90.0:
				var from := (Vector2(i, j) + Vector2(0.5, 0.5)) * DX / scale
				# 1 m/s = 20 pixels; the dot is the tail.
				_line(image, from, from + v * 20.0, Color(0.05, 0.05, 0.2))
				image.fill_rect(
					Rect2i(Vector2i(from) + Vector2i.ONE * (pixels / 2 - 1), Vector2i(3, 3)),
					Color(0.05, 0.05, 0.2)
				)
	return image


func _smooth_h(layer: PackedFloat32Array, cell: Vector2) -> float:
	var at := cell - Vector2(0.5, 0.5)
	var low := Vector2i(at.floor())
	var f := at - Vector2(low)
	var sum := 0.0
	for n in 4:
		var c := low + Vector2i(n & 1, n >> 1)
		var w := (f.x if n & 1 else 1.0 - f.x) * (f.y if n >> 1 else 1.0 - f.y)
		sum += w * layer[((c.y & 255) * SIDE + (c.x & 255)) * 2]
	return sum


func _line(image: Image, from: Vector2, to: Vector2, colour: Color) -> void:
	var count := int(from.distance_to(to)) + 1
	for n in count + 1:
		var at := Vector2i(from.lerp(to, float(n) / count)) + Vector2i.ONE * (image.get_width() / 2)
		if Rect2i(Vector2i.ZERO, image.get_size()).has_point(at):
			image.set_pixelv(at, colour)


## The game's own calls (`follow` and `step` every 1/30 s), with a walker through the near fog.
func _motion(view: String, seconds: float) -> void:
	_go(seconds, 1.0)
	var valley := Valle.build(root, view)
	var march := _marcher(valley)
	var capsule := MeshInstance3D.new()
	capsule.mesh = CapsuleMesh.new()
	root.add_child(capsule)
	var eye: Vector3 = Valle.VIEWS[view][0]
	for n in 6:
		var foot := Vector3.ZERO
		for i in 30:
			var walked := (n + i / 30.0) * 2.0
			foot = Vector3(-20.0 + walked, 0.0, 22.0)
			foot.y = Valle.height(foot.x, foot.z)
			_air.follow(eye.lerp(foot, 0.7))
			var bodies: PackedVector4Array = [
				Vector4(foot.x, foot.y, foot.z, 0.7), Vector4(2.0, 0.0, 1.9, 0.0)
			]
			_air.step(1.0 / 30.0, _wind, 1.0, bodies)
			_time += 1.0 / 30.0
		capsule.position = foot + Vector3.UP
		march.time = _time
		await Valle.shoot(root, "res://out/flusso/moto_%d.png" % n, 3)
	await _stop(march)


func _marcher(valley: Dictionary) -> March:
	var march := March.new()
	march.air = _air
	march.wind = _wind
	march.maps = _maps
	march.sun = (valley.sun as DirectionalLight3D).basis.z
	valley.world.compositor.compositor_effects = [march]
	return march


func _stop(march: March) -> void:
	march.enabled = false
	await process_frame
	march.free_all()


func _views(views: PackedStringArray, times: PackedFloat64Array) -> void:
	var valley := Valle.build(root, views[0])
	var march := _marcher(valley)
	for seconds in times:
		_go(seconds, 1.0)
		_say(1.0)
		for view in views:
			Valle.look(valley, view)
			march.sun = (valley.sun as DirectionalLight3D).basis.z
			march.time = _time
			await Valle.shoot(root, "res://out/flusso/%s_%d.png" % [view, int(seconds)], 3)
			print(view, " ", seconds)
	await _stop(march)
