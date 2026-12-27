# PROTOTYPE - NOT FOR PRODUCTION
## Numbers against the brute-force path tracer. Exit code 0 when all holds, 1 otherwise.
## Needs a graphics device (also a software one): --headless has none.
extends Node3D

const NAMES := ["terra", "erba", "bordo", "muro (sole)", "muro (ombra)", "chioma", "casa"]
## First probe of each group in scena.json.
const GROUPS := [0, 3, 6, 9, 16, 19, 26]

var _failed := 0
var _bytes: Array[PackedByteArray] = []


func _ready() -> void:
	var data := SceneData.read()
	var truth: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://riferimento/reference.json")
	)
	var field := BounceField.new()
	field.set_process(false)
	var sun := DirectionalLight3D.new()
	sun.basis = Basis.looking_at(-SceneData.sun_from(data))
	add_child(sun)
	field.sun = sun
	field.sky_fill = Color.BLACK
	field.as_painted = false
	field.far_paint = SceneData.colour(data["ground"])
	add_child(field)
	SceneData.fill(field, data)
	await get_tree().process_frame

	field.refresh(Vector3.ZERO, 3)
	_take(field)
	print("--- stampini in compute contro il riferimento")
	var error := _compare(truth)
	_check("errore rms sotto 0.013 (17% della luce media)", error < 0.013)
	var before := _bytes.duplicate()

	# The camera walks 4 m: what was in sight must not move by a hair.
	field.refresh(Vector3(4.0, 0.0, -3.0), 3)
	_take(field)
	var moved := 0.0
	for probe: Dictionary in truth["probes"]:
		var at := _v(probe["at"])
		moved = maxf(moved, _read(before, at, Vector3.LEFT).distance_to(_read(_bytes, at, Vector3.LEFT)))
	print("spostamento della camera di 5 m: differenza massima %.6f" % moved)
	_check("fermo quando la camera si muove (meno di un passo a 8 bit)", moved < 0.005)

	# Even ground: half its light on a wall, all of it on a ceiling, none on a floor.
	var up := SceneData.sun_from(data).y
	var open := Vector3(16.0, 1.0, 20.0)
	var paint := SceneData.colour(data["ground"])
	var wall := _read(_bytes, open, Vector3.BACK).y / (paint.g * up)
	var ceiling := _read(_bytes, open, Vector3.DOWN).y / (paint.g * up)
	var floor_light := _read(_bytes, open, Vector3.UP).y / (paint.g * up)
	print("terreno uniforme: muro %.3f (0.5), soffitto %.3f (1), pavimento %.3f (0)" % [wall, ceiling, floor_light])
	_check("limiti del terreno uniforme", absf(wall - 0.5) < 0.03 and absf(ceiling - 1.0) < 0.04 and floor_light < 0.03)

	var most := 0.0
	for i in range(0, _bytes[0].size(), 8):
		for c in 3:
			var level := _bytes[0].decode_half(i + c * 2)
			most = maxf(most, level + absf(_bytes[1].decode_half(i + c * 2)))
	print("luce massima in un punto %.3f, la carta più chiara al sole ne riceve 1" % most)
	_check("mai più luce di quella che arriva dal sole", most <= 1.0)

	sun.light_energy = 0.0
	field.refresh(Vector3.ZERO, 3)
	_take(field)
	var night := 0.0
	for channel in _bytes:
		for i in range(0, channel.size(), 2):
			night = maxf(night, absf(channel.decode_half(i)))
	print("notte: valore massimo %.6f" % night)
	_check("notte a zero", night == 0.0)
	sun.light_energy = 1.0

	# In the game the field is redone a few squares at a time: it must end where the whole one does.
	field.refresh(Vector3.ZERO, 6)
	_take(field)
	var whole := _bytes.duplicate()
	sun.basis = Basis.looking_at(-SceneData.to_sun(50.0, 250.0))
	field.refresh(Vector3(40.0, 0.0, 0.0), 1)
	sun.basis = Basis.looking_at(-SceneData.sun_from(data))
	for i in 48:
		field._place(Vector3.ZERO)
		field._step(8)
	_take(field)
	var gap := 0.0
	for probe: Dictionary in truth["probes"]:
		var at := _v(probe["at"])
		gap = maxf(gap, _read(whole, at, Vector3.LEFT).distance_to(_read(_bytes, at, Vector3.LEFT)))
	print("a pezzi, tornando da 40 m e con il sole girato: differenza massima %.6f" % gap)
	_check("a pezzi arriva allo stesso campo", gap < 0.002)

	var pictures := OverheadPictures.new()
	add_child(pictures)
	pictures.build(data, field.span, BounceField.SIDE, Vector2.ZERO)
	for i in 3:
		await RenderingServer.frame_post_draw
	field.refresh(Vector3.ZERO, 1)
	field.adopt(pictures.pictures(), Vector3.ZERO, 3)
	_take(field)
	print("--- quattro riprese dall'alto (SubViewport) contro il riferimento")
	_compare(truth)
	print("chiamate di disegno per le riprese: %d" % pictures.draws())
	print("byte sulla scheda: %.1f MB" % (BounceField.bytes_on_card() / 1048576.0))
	print("ESITO: %s" % ("ok" if _failed == 0 else "%d prove fallite" % _failed))
	get_tree().quit(1 if _failed > 0 else 0)


func _check(what: String, holds: bool) -> void:
	print("  [%s] %s" % ["ok" if holds else "NO", what])
	if not holds:
		_failed += 1


func _take(field: BounceField) -> void:
	_bytes = field.read_back()


func _compare(truth: Dictionary) -> float:
	var normals: Array = truth["normals"]
	var all := 0.0
	var count := 0
	var mean := 0.0
	var group := 0
	var sums := []
	for i in GROUPS.size():
		sums.append({"e": 0.0, "n": 0, "t": 0.0, "f": 0.0})
	for p in truth["probes"].size():
		if group + 1 < GROUPS.size() and p >= GROUPS[group + 1]:
			group += 1
		var probe: Dictionary = truth["probes"][p]
		for n in normals.size():
			var got := _read(_bytes, _v(probe["at"]), _v(normals[n]))
			var want := _v(probe["light"][n])
			var gap := got - want
			all += gap.length_squared()
			mean += want.x + want.y + want.z
			count += 3
			sums[group]["e"] += gap.length_squared()
			sums[group]["t"] += want.x + want.y + want.z
			sums[group]["f"] += got.x + got.y + got.z
			sums[group]["n"] += 3
	for i in GROUPS.size():
		var s: Dictionary = sums[i]
		print("  %-13s luce vera %.4f, nostra %.4f, scarto rms %.4f" % [
			NAMES[i], s["t"] / s["n"], s["f"] / s["n"], sqrt(s["e"] / s["n"])])
	var rms := sqrt(all / count)
	print("  tutto: scarto rms %.4f, %.1f%% della luce media %.4f" % [rms, 100.0 * rms / (mean / count), mean / count])
	return rms


func _v(from: Array) -> Vector3:
	return Vector3(from[0], from[1], from[2])


## The same reading as the shader, on the bare land at height zero. No step off the wall here: a
## probe is a point in the air.
func _read(bytes: Array[PackedByteArray], at: Vector3, normal: Vector3) -> Vector3:
	var a := _four(bytes[0], at)
	var b := _four(bytes[1], at)
	var c0 := Vector3(a[0], a[1], a[2])
	var cy := Vector3(b[0], b[1], b[2])
	var side := (c0 + cy).max(Vector3.ZERO) + 0.02 * c0 + Vector3.ONE * 1e-5
	side *= (a[3] * normal.x + b[3] * normal.z) / side.dot(Vector3(0.25, 0.5, 0.25))
	return (c0 + cy * normal.y + side).max(Vector3.ZERO)


func _four(bytes: PackedByteArray, at: Vector3) -> PackedFloat32Array:
	var side := BounceField.COLUMNS
	var p := Vector3(at.x * side / 64.0 - 0.5, at.z * side / 64.0 - 0.5, 0.0)
	p.z = clampf(log(at.y * 4.0 + 1.0) / log(2.0), 0.0, BounceField.SLICES - 1.0)
	var low := Vector3i(floori(p.x), floori(p.y), mini(floori(p.z), BounceField.SLICES - 2))
	var part := p - Vector3(low)
	var out := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
	for i in 8:
		var step := Vector3i(i & 1, (i >> 1) & 1, i >> 2)
		var cell := low + step
		var weight := (
			(part.x if step.x == 1 else 1.0 - part.x)
			* (part.y if step.y == 1 else 1.0 - part.y)
			* (part.z if step.z == 1 else 1.0 - part.z)
		)
		var index := ((cell.z * side + posmod(cell.y, side)) * side + posmod(cell.x, side)) * 8
		for k in 4:
			out[k] += weight * bytes.decode_half(index + k * 2)
	return out
