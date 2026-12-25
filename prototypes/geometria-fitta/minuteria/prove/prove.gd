# PROTOTYPE - NOT FOR PRODUCTION
## Makes the evidence: `-- prove=foto|catalogo|conti|cammino|nati|mossa|scambi|stesso|mappe|palo|ricariche|finestra cartella=<dir>`. Tools only.
extends Node

const VISTE: PackedStringArray = ["occhi", "basso", "terza"]

## Far side of each ring of distance (m).
const RING: Array[float] = [3.0, 6.0, 12.0, 20.0, 1000.0]

var vista_cammino := "occhi"
var what := ""
var main: Node3D
var folder := "/home/user/tools/data/minuteria"


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("cartella="):
			folder = argument.get_slice("=", 1)
		elif argument.begins_with("vista="):
			vista_cammino = argument.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(folder)
	await _wait(3)
	await call(what)
	get_tree().quit()


func _wait(frames: int) -> void:
	for i in frames:
		await RenderingServer.frame_post_draw


func _shoot(file: String) -> Image:
	await _wait(3)
	var image := get_viewport().get_texture().get_image()
	if file != "":
		image.save_png(folder.path_join(file + ".png"))
	return image


## Before, after for the three views.
func foto() -> void:
	for which in VISTE:
		main.vista(which)
		main.accendi(false)
		await _shoot(which + "_prima")
		main.accendi(true)
		await _shoot(which + "_dopo")
		print(which, " ", _totals())


func _totals() -> Dictionary:
	var counts: Array[PackedInt32Array] = main.minuteria.conta()
	var seen := 0
	var shadow := 0
	var many := 0
	for family in counts.size():
		var form: FormeMinute = main.minuteria.forme[family]
		for level in form.triangles.size():
			seen += counts[family][level] * form.triangles[level]
			many += counts[family][level]
		shadow += counts[family][4] * form.triangles[GeneriMinuti.OMBRA[family]]
	return {liste = counts, istanze = many, triangoli = seen, triangoli_ombra = shadow}


## Every shape at each mesh, from near: to judge the modelling.
func catalogo() -> void:
	main.luogo.visible = false
	main.minuteria.visible = false
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40, 40)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.34, 0.25, 0.17)
	plane.material = paint
	floor_mesh.mesh = plane
	add_child(floor_mesh)
	for family in FormeMinute.Famiglia.size():
		prints("scala", main.minuteria.forme[family].swells, main.minuteria.forme[family].triangles)
		var form: FormeMinute = main.minuteria.forme[family]
		var rows := form.shapes.get_height()
		var holder := Node3D.new()
		add_child(holder)
		for level in form.meshes.size():
			var many := MultiMesh.new()
			many.transform_format = MultiMesh.TRANSFORM_3D
			many.use_custom_data = true
			many.mesh = form.meshes[level]
			many.instance_count = rows
			for row in rows:
				var column := row % 11
				var line := level * 2 + row / 11
				many.set_instance_transform(row, Transform3D(Basis(Vector3.UP, 0.6), Vector3((column - 5) * 1.15, 0, (line - 3) * 1.1)))
				many.set_instance_custom_data(row, Color(row, 0, fmod(row * 0.37 + 0.1, 1.0), 0))
			var node := MultiMeshInstance3D.new()
			node.multimesh = many
			node.material_override = main.minuteria.materiale(family, level)
			node.custom_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 10, 40))
			holder.add_child(node)
		main.camera.position = Vector3(0, 6.2, 5.6)
		main.camera.look_at(Vector3(0, 0, 0.15))
		await _shoot("catalogo_%d" % family)
		holder.queue_free()


## Instances and triangles by distance, and what each saving takes away, view by view.
## Run with `spazio=6`: without the frustum the lists are much longer.
func conti() -> void:
	var small: Minuteria = main.minuteria
	print("byte ", small.bytes())
	for which in VISTE:
		main.vista(which)
		small.usa_profondita = true
		await _wait(4)
		prints(which, "normale", _totals())
		var many: Array[int] = [0, 0, 0, 0, 0]
		var drawn: Array[int] = [0, 0, 0, 0, 0]
		for thing in _things():
			var ring := RING.bsearch(thing.far)
			many[ring] += 1
			drawn[ring] += small.forme[thing.family].triangles[thing.level]
		prints(which, "anelli", RING, "istanze", many, "triangoli", drawn)
		small.usa_profondita = false
		await _wait(3)
		prints(which, "senza_profondita", _totals())
		small.usa_inquadratura = false
		await _wait(3)
		prints(which, "senza_profondita_ne_inquadratura", _totals())
		small.usa_inquadratura = true
		small.verita = true
		await _wait(3)
		prints(which, "verita", _totals())
		small.verita = false


# Everything drawn now: place, size, family, level, kind, distance.
func _things() -> Array[Dictionary]:
	var small: Minuteria = main.minuteria
	var counts := small.conta()
	var eye: Vector3 = main.camera.global_position
	var out: Array[Dictionary] = []
	for family in counts.size():
		for level in 4:
			var data := small.leggi(family, level, counts[family][level])
			for i in range(0, data.size(), 16):
				var at := Vector3(data[i + 3], data[i + 7], data[i + 11])
				out.append({
					at = at, family = family, level = level, kind = int(data[i + 15]),
					size = Vector3(data[i], data[i + 4], data[i + 8]).length(), far = at.distance_to(eye)
				})
	return out


## The walk: 40 frames, 5 cm each. Every frame is drawn three times: as in the game, with nothing
## hidden (the depth map must not change the picture) and everything at full size (ground truth).
## Prints for each frame the mean and the worst 8x8 block of the difference with the truth, and the
## largest change of that difference from the frame before: a pop would be a peak.
func cammino() -> void:
	var small: Minuteria = main.minuteria
	var before := PackedFloat32Array()
	for i in 40:
		main.vista(vista_cammino, i * 0.05)
		small.verita = false
		small.usa_profondita = true
		var game := await _shoot("cammino_%02d" % i if i % 13 == 0 else "")
		small.usa_profondita = false
		var open := await _shoot("")
		small.verita = true
		var truth := await _shoot("verita_%02d" % i if i % 13 == 0 else "")
		var full := false
		var counts := small.conta()
		for family in counts.size():
			for level in 4:
				full = full or counts[family][level] >= small._rooms[family * 5 + level] and counts[family][level] > 0
		var error := _blocks(game, truth)
		var hidden := _blocks(game, open)
		var jump := 0.0
		var jump_sum := 0.0
		for b in before.size():
			jump = maxf(jump, absf(error[b] - before[b]))
			jump_sum += absf(error[b] - before[b])
		prints("passo", i, "media", _mean(error), "peggiore", _most(error), "salto_medio", jump_sum / error.size(), "salto_peggiore", jump, "profondita_media", _mean(hidden), "profondita_peggiore", _most(hidden), "liste_piene", full)
		before = error


## The hard case for the depth of the frame before: the first frame after a step of 25 cm and a
## turn of 4 degrees, with and without it. Anything wrongly hidden shows as a difference.
func mossa() -> void:
	var small: Minuteria = main.minuteria
	var cam: Camera3D = main.camera
	for i in 16:
		var shots: Array[Image] = []
		for hides: bool in [true, false]:
			small.usa_profondita = hides
			main.vista("terza" if i % 2 == 0 else "basso", i * 0.25)
			main.manichino.visible = false
			await _wait(4)
			main.vista("terza" if i % 2 == 0 else "basso", (i + 1) * 0.25)
			main.manichino.visible = false
			cam.rotate_y(deg_to_rad(4.0 if i % 4 < 2 else -4.0))
			await _wait(1)
			shots.append(get_viewport().get_texture().get_image())
		prints("mossa", i, "media", _mean(_blocks(shots[0], shots[1])), "peggiore", _most(_blocks(shots[0], shots[1])))


## Same walk, from the lists: things that were not there a frame before though their place was
## already in view, how many pixels wide the largest is, and how much the others swell in a frame.
func nati() -> void:
	var small: Minuteria = main.minuteria
	small.usa_profondita = false
	main.luogo.visible = false # only the lists matter
	main.sole.shadow_enabled = false
	var cam: Camera3D = main.camera
	var size := Vector2(get_viewport().get_visible_rect().size)
	var k := size.y * cam.get_camera_projection().y.y * 0.5
	var before: Dictionary[Vector3, Dictionary] = {}
	var worst := {nato = 0.0, sparito = 0.0, gonfiato = 0.0}
	var by_kind: Dictionary[int, float] = {}
	for i in 40:
		var view := cam.global_transform.affine_inverse()
		var lens := cam.get_camera_projection()
		main.vista(vista_cammino, i * 0.05)
		await _wait(2)
		var now: Dictionary[Vector3, Dictionary] = {}
		var born := 0
		var gone := 0
		var most_born := 0.0
		var most_grown := 0.0
		for thing in _things():
			var key := Vector3(thing.at.x, thing.kind, thing.at.z)
			now[key] = thing
			if i == 0:
				continue
			if before.has(key):
				# What it grew by, without the part due to coming closer.
				most_grown = maxf(most_grown, absf(thing.size - before[key].size) * k / thing.far)
			elif _inside(view, lens, thing.at):
				born += 1
				var wide: float = thing.size * k / thing.far
				most_born = maxf(most_born, wide)
				by_kind[thing.kind] = maxf(by_kind.get(thing.kind, 0.0), wide)
		if i > 0:
			view = cam.global_transform.affine_inverse()
			for key: Vector3 in before:
				if not now.has(key) and _inside(view, lens, before[key].at):
					gone += 1
					worst.sparito = maxf(worst.sparito, before[key].size * k / before[key].far)
			worst.nato = maxf(worst.nato, most_born)
			worst.gonfiato = maxf(worst.gonfiato, most_grown)
			prints("passo", i, "nati", born, "piu_largo_px", most_born, "gonfiato_px", most_grown, "spariti", gone)
		before = now
	prints("peggiori", worst, "per genere", by_kind)


# Well inside the view: 3% from the border, so that a thing coming in from the side does not count.
func _inside(view: Transform3D, lens: Projection, at: Vector3) -> bool:
	var spot := view * at
	if spot.z > -0.15:
		return false
	var clip := lens * Vector4(spot.x, spot.y, spot.z, 1.0)
	return absf(clip.x / clip.w) < 0.94 and absf(clip.y / clip.w) < 0.94


# Mean difference (0-255) of every 8x8 block of two pictures.
func _blocks(a: Image, b: Image) -> PackedFloat32Array:
	var wide := a.get_width() / 8
	var tall := a.get_height() / 8
	var sum := PackedFloat32Array()
	sum.resize(wide * tall)
	var one := a.duplicate() as Image
	var two := b.duplicate() as Image
	one.convert(Image.FORMAT_L8)
	two.convert(Image.FORMAT_L8)
	var p := one.get_data()
	var q := two.get_data()
	var row := a.get_width()
	for y in tall * 8:
		for x in wide * 8:
			var i := y * row + x
			sum[(y / 8) * wide + x / 8] += absf(p[i] - q[i]) / 64.0
	return sum


func _mean(of: PackedFloat32Array) -> float:
	var sum := 0.0
	for one in of:
		sum += one
	return sum / of.size()


func _most(of: PackedFloat32Array) -> float:
	var most := 0.0
	for one in of:
		most = maxf(most, one)
	return most


## Mesh swaps: every shape fully bent into the coarser mesh against the coarser mesh itself, at
## the size where the game swaps them.
func scambi() -> void:
	main.luogo.visible = false
	main.minuteria.visible = false
	var small: Minuteria = main.minuteria
	for family in 4:
		var form: FormeMinute = small.forme[family]
		for level in form.meshes.size() - 1:
			var shots: Array[Image] = []
			for turn in 3:
				var many := MultiMesh.new()
				many.transform_format = MultiMesh.TRANSFORM_3D
				many.use_custom_data = true
				many.mesh = form.meshes[level + 1 if turn == 1 else level]
				var rows := form.shapes.get_height()
				many.instance_count = rows
				for row in rows:
					many.set_instance_transform(row, Transform3D(Basis(Vector3.UP, row * 1.3), Vector3((row % 6 - 2.5) * 1.3, 0, (row / 6 - 1.5) * 1.3)))
					many.set_instance_custom_data(row, Color(row, 1.0 if turn == 0 else 0.0, fmod(row * 0.37 + 0.1, 1.0), 0))
				var node := MultiMeshInstance3D.new()
				node.multimesh = many
				node.material_override = small.materiale(family, level + 1 if turn == 1 else level)
				node.custom_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 10, 40))
				add_child(node)
				var pixels: float = GeneriMinuti.PASSI[family][level]
				var cam: Camera3D = main.camera
				var k := get_viewport().get_visible_rect().size.y * cam.get_camera_projection().y.y * 0.5
				cam.position = Vector3(0, 0.75, 0.75).normalized() * k / pixels
				cam.look_at(Vector3.ZERO)
				shots.append(await _shoot(""))
				node.free()
			prints("scambio", family, level, "->", level + 1, "peggiore 8x8 dopo la piega", _most(_blocks(shots[0], shots[1])), "senza piega", _most(_blocks(shots[2], shots[1])))


## Same place, same things; then the bake from a stand-in of Terrain3D against the real ground.
func stesso() -> void:
	var small: Minuteria = main.minuteria
	main.vista("terza")
	await _wait(3)
	var first := small.leggi(0, 3, 5000)
	var one := await _shoot("")
	main.vista("basso")
	await _wait(3)
	main.vista("terza")
	await _wait(4)
	prints("stessa immagine tornando", _most(_blocks(one, await _shoot(""))), "stesse istanze", _same(first, small.leggi(0, 3, 5000)))
	small.aggiorna(main.luogo.height, main.luogo.mask, LuogoProva.CORNER)
	await _wait(4)
	prints("dopo aggiorna", _most(_blocks(one, await _shoot(""))))
	var fake := TerrenoFinto.new()
	fake.data = fake
	fake.luogo = main.luogo
	var source := TerrenoMinuteria.new()
	source.sentieri = [3]
	source.prati = [1]
	for trunk in LuogoProva.TRUNKS:
		source.alberi.append(trunk)
	var start := Time.get_ticks_msec()
	var maps := source.cuoci(fake, LuogoProva.CORNER, LuogoProva.SIDE, LuogoProva.TEXEL)
	var worst := 0.0
	for y in range(8, LuogoProva.SIDE - 16, 7):
		for x in range(8, LuogoProva.SIDE - 16, 7):
			worst = maxf(worst, absf(maps.altezza.get_pixel(x, y).r - main.luogo.height.get_pixel(x, y).r))
	prints("cottura ms (CPU)", Time.get_ticks_msec() - start, "scarto peggiore con vertici ogni 0,25 m", worst)
	small.aggiorna(maps.altezza, maps.maschera, LuogoProva.CORNER)
	main.vista("occhi")
	await _shoot("da_terreno_finto")


# As a set: the order in a list changes from frame to frame.
func _same(a: PackedFloat32Array, b: PackedFloat32Array) -> float:
	var known: Dictionary[Vector2, bool] = {}
	for i in range(0, a.size(), 16):
		known[Vector2(a[i + 3], a[i + 11])] = true
	var found := 0
	for i in range(0, b.size(), 16):
		found += int(known.has(Vector2(b[i + 3], b[i + 11])))
	return found / (b.size() / 16.0)


## Answers like a Terrain3D: the plugin itself is not in the container.
class TerrenoFinto:
	extends RefCounted
	var vertex_spacing := 0.25
	var data: Object
	var luogo: LuogoProva

	func get_height(p: Vector3) -> float:
		return luogo.at(Vector2(p.x, p.z).clampf(-32.0, 31.7))

	func _mask(p: Vector3) -> Color:
		var i := Vector2i(((Vector2(p.x, p.z) - LuogoProva.CORNER) / LuogoProva.TEXEL).round()).clampi(0, LuogoProva.SIDE - 1)
		return luogo.mask.get_pixelv(i)

	func get_control_base_id(p: Vector3) -> int:
		return 1 if _mask(p).g > 0.5 else 0

	func get_control_overlay_id(_p: Vector3) -> int:
		return 3

	func get_control_blend(p: Vector3) -> float:
		return _mask(p).r


## The baked maps from above: leaves, grit, hollow and damp in four squares, then the mask.
func mappe() -> void:
	var small: Minuteria = main.minuteria
	var data: Array[PackedByteArray] = []
	RenderingServer.call_on_render_thread(
		func() -> void: data.append(RenderingServer.get_rendering_device().texture_get_data(small.deposito.texture_rd_rid, 0))
	)
	RenderingServer.force_sync()
	var side := LuogoProva.SIDE
	Image.create_from_data(side, side, false, Image.FORMAT_RGBA8, data[0]).save_png(folder.path_join("deposito.png"))
	main.luogo.mask.save_png(folder.path_join("maschera.png"))


## A post 1.2 m from the eye, that steps 10 cm sideways a frame: the first frame after each step
## hides with the depth of the frame before. Wrong pixels against the same place with nothing hidden.
func palo() -> void:
	var small: Minuteria = main.minuteria
	var post := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.16, 1.9, 0.16)
	post.mesh = box
	main.vista("occhi")
	var camera: Camera3D = main.camera
	var start := camera.position
	var ahead := -camera.basis.z
	post.position = start + Vector3(ahead.x, 0, ahead.z).normalized() * 1.2 - Vector3(0, 0.7, 0)
	post.rotation.y = camera.rotation.y
	main.add_child(post)
	var side := camera.basis.x
	var wrong_all := 0
	var worst := 0
	var saved := PackedInt32Array()
	for step in 8:
		small.usa_profondita = true
		camera.position = start + side * (0.1 * step - 0.4)
		await _wait(5)
		camera.position += side * 0.1
		await _wait(1)
		var with_depth := get_viewport().get_texture().get_image()
		var counted: int = _totals().istanze
		small.usa_profondita = false
		await _wait(3)
		var truth := get_viewport().get_texture().get_image()
		saved.append(_totals().istanze - counted)
		var wrong := 0
		for y in truth.get_height():
			for x in truth.get_width():
				var a := with_depth.get_pixel(x, y)
				var b := truth.get_pixel(x, y)
				if maxf(absf(a.r - b.r), maxf(absf(a.g - b.g), absf(a.b - b.b))) > 0.03:
					wrong += 1
		wrong_all += wrong
		worst = maxi(worst, wrong)
	small.usa_profondita = true
	prints("palo: pixel sbagliati, somma di 8 passi", wrong_all, "passo peggiore", worst, "istanze tolte", saved)


## Loads and frees it four times, then takes the node out of the tree and puts it back.
func ricariche() -> void:
	var air: WorldEnvironment = main.ambiente
	main.vista("occhi")
	var before := await _shoot("")
	for turn in 4:
		main.minuteria.free()
		var small := Minuteria.new()
		small.altezza = ImageTexture.create_from_image(main.luogo.height)
		small.maschera = ImageTexture.create_from_image(main.luogo.mask)
		small.angolo = LuogoProva.CORNER
		small.passo = LuogoProva.TEXEL
		small.ambiente = air
		small.sole = main.sole
		main.minuteria = small
		main.add_child(small)
		main.luogo.ground.set_shader_parameter(&"open_sky", small.cielo_aperto)
		main.luogo.ground.set_shader_parameter(&"litter_map", small.deposito)
		await _wait(4)
		prints("giro", turn, "effetti sul compositor", air.compositor.compositor_effects.size())
	var after := await _shoot("")
	prints("dopo 4 giri, differenza massima", _worst(before, after))
	main.remove_child(main.minuteria)
	await _wait(3)
	var gone := await _shoot("")
	prints("fuori dall'albero: effetti", air.compositor.compositor_effects.size(), "differenza", _worst(before, gone))
	main.add_child(main.minuteria)
	var back := await _shoot("")
	prints("rimesso: effetti", air.compositor.compositor_effects.size(), "differenza massima", _worst(before, back))


func _worst(a: Image, b: Image) -> int:
	var x := a.get_data()
	var y := b.get_data()
	var most := 0
	for i in x.size():
		most = maxi(most, absi(x[i] - y[i]))
	return most


## Moves the window by two metres over the same land: what lay within twelve metres must stay.
func finestra() -> void:
	var small: Minuteria = main.minuteria
	small.usa_profondita = false
	main.vista("occhi")
	await _wait(3)
	var before := _near_places(small)
	var by := 16
	var side: int = main.luogo.height.get_width()
	var maps: Array[Image] = []
	for from: Image in [main.luogo.height, main.luogo.mask]:
		var to: Image = from.duplicate()
		to.blit_rect(from, Rect2i(by, by, side - by, side - by), Vector2i.ZERO)
		maps.append(to)
	small.aggiorna(maps[0], maps[1], LuogoProva.CORNER + Vector2.ONE * by * LuogoProva.TEXEL)
	await _wait(3)
	var after := _near_places(small)
	var lost := 0
	for key: String in before:
		lost += 0 if after.has(key) else 1
	prints("finestra spostata: cose entro 12 m", before.size(), "sparite o mosse", lost)


func _near_places(small: Minuteria) -> Dictionary:
	var places := {}
	var eye: Vector3 = main.camera.position
	var counts := small.conta()
	for family in counts.size():
		for level in 4:
			var rows := small.leggi(family, level, counts[family][level])
			for i in range(0, rows.size(), 16):
				var at := Vector2(rows[i + 3], rows[i + 11])
				if at.distance_to(Vector2(eye.x, eye.z)) < 12.0:
					places["%d %.3f %.3f" % [family, at.x, at.y]] = true
	return places
