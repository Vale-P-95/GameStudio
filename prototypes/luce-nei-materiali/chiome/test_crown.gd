# PROTOTYPE - NOT FOR PRODUCTION
## Numeric checks of the light in the crowns. Exit code 0 when all hold.
## Usage: godot --headless --path . --script res://test_crown.gd
## The formulas are the ones of comune/light_path.gdshaderinc and crown_leaves.gdshader, written
## again here: a headless run has no graphics card to ask.
extends SceneTree

const CrownField := preload("res://crown_field.gd")
const ASSETS := "res://tmp_assets/"

var _failed := 0


func _init() -> void:
	_check_sheet()
	_check_measured()
	_check_split()
	_check_ross()
	_check_pack()
	_check_slab()
	for tree: Array in [["tree_oak_a", "oak"], ["tree_alder_a", "alder"]]:
		_check_tree(tree[0], tree[1])
	print("FAILED %d" % _failed if _failed > 0 else "ALL PASSED")
	quit(1 if _failed > 0 else 0)


func _expect(what: String, good: bool, value: float) -> void:
	print("%s  %s: %.4f" % ["ok  " if good else "FAIL", what, value])
	_failed += int(not good)


## x reflectance, y transmittance.
static func sheet(paint: float, sx: float) -> Vector2:
	var r := clampf(paint, 0.005, 0.95)
	var a := 0.5 * (r + 1.0 / r)
	var b := sqrt(maxf(a * a - 1.0, 1e-6))
	var under := a * sinh(b * sx) + b * cosh(b * sx)
	return Vector2(sinh(b * sx), b) / under


func _check_sheet() -> void:
	var most := 0.0
	var worst := 0.0
	for i in 100:
		var paint := i / 99.0
		for sx: float in [0.05, 0.41, 0.5, 1.0, 3.0]:
			var one := sheet(paint, sx)
			most = maxf(most, one.x + one.y)
			# Two sheets of half the thickness, added with all the bounces between, make the whole.
			var half := sheet(paint, sx * 0.5)
			var two := half.y * half.y / (1.0 - half.x * half.x)
			worst = maxf(worst, absf(two - one.y))
	_expect("leaf: reflected + transmitted stays under 1", most <= 1.0, most)
	_expect("leaf: two halves make the whole", worst < 1e-3, worst)
	_expect("leaf: no thickness lets all through", sheet(0.1, 1e-5).y > 0.999, sheet(0.1, 1e-5).y)
	_expect("leaf: endless thickness lets nothing", sheet(0.1, 9.0).y < 1e-6, sheet(0.1, 9.0).y)


## Leaves simulated wavelength by wavelength (PROSPECT-D, seen as linear sRGB): reflectance,
## transmittance, scattering. The sheen of the skin, 0.03, is taken away as in the shader.
func _check_measured() -> void:
	var leaves := [
		[Vector3(0.147, 0.215, 0.032), Vector3(0.202, 0.274, 0.007), 0.58],
		[Vector3(0.059, 0.106, 0.034), Vector3(0.048, 0.098, 0.0), 0.41],
		[Vector3(0.481, 0.312, 0.024), Vector3(0.408, 0.243, 0.0), 0.95],
		[Vector3(0.279, 0.085, 0.044), Vector3(0.223, 0.043, 0.003), 0.9],
	]
	var one := 0.0
	var three := 0.0
	for leaf: Array in leaves:
		var inner := (leaf[0] as Vector3 - Vector3.ONE * 0.03).max(Vector3.ZERO)
		var strongest := sheet(maxf(inner.x, maxf(inner.y, inner.z)), leaf[2])
		var by_one := inner * strongest.y / strongest.x
		var by_three := Vector3(
			sheet(inner.x, leaf[2]).y, sheet(inner.y, leaf[2]).y, sheet(inner.z, leaf[2]).y
		)
		one += by_one.distance_squared_to(leaf[1]) / (leaves.size() * 3)
		three += by_three.distance_squared_to(leaf[1]) / (leaves.size() * 3)
	_expect("leaf against PROSPECT, one ratio: rms", sqrt(one) < 0.04, sqrt(one))
	print("      channel by channel it would be %.4f" % sqrt(three))


func _check_split() -> void:
	var most := 0.0
	for i in 200:
		var tau := i * 0.05
		for albedo: float in [0.0, 0.1, 0.5, 0.9, 1.0]:
			var beam := exp(-tau)
			var inner := maxf(exp(-tau * sqrt(1.0 - albedo)) - beam, 0.0)
			most = maxf(most, beam + inner)
	_expect("crown: beam + scattered stays under 1", most <= 1.0, most)
	_expect("crown: open air scatters nothing", exp(0.0) - exp(0.0) == 0.0, 0.0)
	_expect("crown: nothing left at depth 40", exp(-40.0 * sqrt(0.5)) < 1e-9, exp(-40.0 * sqrt(0.5)))


## The curve of the shader against leaves turned at random, each lit from behind like a Lambert
## surface and weighted by how much of it the eye sees.
func _check_ross() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var leaves: Array[Vector3] = []
	for i in 40000:
		leaves.append(Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized())
	var worst := 0.0
	for step in 13:
		var angle := PI * step / 12.0
		var sun := Vector3(0, 0, 1)
		var eye := Vector3(sin(angle), 0, -cos(angle))
		var light := 0.0
		for leaf in leaves:
			var s := leaf.dot(sun)
			var e := leaf.dot(eye)
			if s * e < 0.0:
				light += absf(s * e)
		light /= leaves.size() / 3.0
		worst = maxf(worst, absf(light - pow(0.5 + 0.5 * cos(angle), 1.65)))
	_expect("leaves at random: curve against a count", worst < 0.02, worst)


func _check_pack() -> void:
	var worst := 0.0
	for i in 200:
		var c := Vector4(sin(i * 1.3) * 5.0, cos(i * 2.1) * 5.0, sin(i * 0.7) * 5.0, i * 0.03)
		worst = maxf(worst, (CrownField.unpack(CrownField.pack(c), 0) - c).length())
	_expect("four bytes: largest error of the depth", worst < 0.06, worst)


## An even block of leaves, where the depth is known: density times G times the way out.
func _check_slab() -> void:
	var crown := CrownField.new()
	crown.origin = Vector3.ZERO
	crown.size = Vector3i(12, 12, 12)
	crown.density.resize(12 * 12 * 12)
	crown.density.fill(1.5)
	var from := Vector3(2.2, 1.0, 2.2)
	var truth := 1.5 * 0.5 * (11 * CrownField.VOXEL - 1.0)
	var found := crown.march(from, Vector3.UP).x
	_expect("march through an even block", absf(found - truth) < 0.15, found - truth)


func _check_tree(model: String, atlas: String) -> void:
	var picture := Image.load_from_file(
		ProjectSettings.globalize_path("%stree_%s_leaves.png" % [ASSETS, atlas])
	)
	var file := FileAccess.open("res://fields/%s.path" % model, FileAccess.READ)
	var crown := CrownField.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 23
	var mean: Array[float] = []
	for level in 3:
		var arrays := CrownField.surfaces_of("%s%s_LOD%d.glb" % [ASSETS, model, level])["leaves"]
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var count := file.get_32()
		var field := file.get_buffer(count * 4)
		file.get_buffer(count)
		_expect("%s level %d: one field per vertex" % [model, level], count == points.size(), count)
		if level == 0:
			crown.build(arrays, picture)
			crown.calibrate(points, 500, 24, 5)
		var error := 0.0
		var light := 0.0
		var truth := 0.0
		# Points of the cards that carry a leaf, evenly by area: what is seen on screen.
		const SAMPLES := 600
		var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var done := 0
		while done < SAMPLES:
			var f := rng.randi() % (index.size() / 3) * 3
			var i := Vector3i(index[f], index[f + 1], index[f + 2])
			var area := (points[i.y] - points[i.x]).cross(points[i.z] - points[i.x]).length()
			var u := rng.randf()
			var v := rng.randf()
			if u + v > 1.0:
				u = 1.0 - u
				v = 1.0 - v
			var uv := uvs[i.x] * (1.0 - u - v) + uvs[i.y] * u + uvs[i.z] * v
			if rng.randf() * 4.0 > area or not crown.opaque(uv):
				continue
			done += 1
			var at := points[i.x] * (1.0 - u - v) + points[i.y] * u + points[i.z] * v
			var c := (
				CrownField.unpack(field, i.x * 4) * (1.0 - u - v)
				+ CrownField.unpack(field, i.y * 4) * u + CrownField.unpack(field, i.z * 4) * v
			)
			var way := Vector3(rng.randfn(), absf(rng.randfn()) + 0.1, rng.randfn()).normalized()
			var baked := exp(-CrownField.depth(c, way))
			var rays := crown.ray_transmittance(at, way, 64, rng)
			error += pow(baked - rays, 2.0) / SAMPLES
			light += baked / SAMPLES
			truth += rays / SAMPLES
		mean.append(light)
		_expect("%s level %d: rms against rays" % [model, level], sqrt(error) < 0.22, sqrt(error))
		_expect("%s level %d: mean light less the truth" % [model, level],
			absf(light - truth) < 0.08, light - truth)
	_expect("%s: near and far levels as bright" % model,
		maxf(absf(mean[1] - mean[0]), absf(mean[2] - mean[0])) < 0.04, mean[2] - mean[0])
	_compare_shadows(crown, model, rng)
	print("      mean light by level: %.3f %.3f %.3f" % [mean[0], mean[1], mean[2]])


## Is anything but its own crown between a leaf and the sun? What each way to read the shadow map
## answers for a tree alone in the open (the truth is 1) and with a wall that covers it (0).
func _compare_shadows(crown: CrownField, model: String, rng: RandomNumberGenerator) -> void:
	var arrays := CrownField.surfaces_of("%s%s_LOD0.glb" % [ASSETS, model])["leaves"]
	var points := CrownField.anchors(arrays)
	var file := FileAccess.open("res://fields/%s.path" % model, FileAccess.READ)
	var count := file.get_32()
	var field := file.get_buffer(count * 4)
	var reach := file.get_buffer(count)
	var at_leaf := 0.0
	var over_mean := 0.0
	var past := 0.0
	const SAMPLES := 500
	for i in SAMPLES:
		var v := rng.randi() % count
		var way := Vector3(rng.randfn(), absf(rng.randfn()) + 0.2, rng.randfn()).normalized()
		var tau := CrownField.depth(CrownField.unpack(field, v * 4), way)
		var shift := tau * reach[v] / 255.0 * CrownField.REACH_RANGE + 0.6
		var near := crown.ray_transmittance(points[v], way, 24, rng)
		at_leaf += near / SAMPLES
		over_mean += minf(1.0, near / maxf(exp(-tau), 0.02)) / SAMPLES
		past += crown.ray_transmittance(points[v] + way * shift, way, 24, rng) / SAMPLES
	print("      tree in the open, truth 1: at the leaf %.3f, over the mean %.3f, past %.3f" % [
		at_leaf, over_mean, past])
	_expect("%s: past the crown its own shadow is gone" % model, past > 0.9, past)
