# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Pure logic, no GPU: godot --headless --path . -s res://tests/run_tests.gd

const VtLayout := preload("res://vt_layout.gd")
const VtBlockChain := preload("res://vt_block_chain.gd")
const VtPageFile := preload("res://vt_page_file.gd")
const VtLru := preload("res://vt_lru.gd")
const VtIndirection := preload("res://vt_indirection.gd")
const VtPageTree := preload("res://vt_page_tree.gd")
const VtPool := preload("res://vt_pool.gd")
const VtStreamer := preload("res://vt_streamer.gd")


## A cache with slots and no graphics card.
class FakePool:
	extends VtPool

	func _init(count: int) -> void:
		super(VtLayout.new(), 0, [])
		slots = count

	func write(_slot: int, _record: PackedByteArray) -> void:
		pass


var _checks := 0
var _failed := 0


func _initialize() -> void:
	for test: Callable in [
		_test_layout, _test_cut_copies_blocks, _test_cut_encodes_again, _test_lru_order_and_pins,
		_test_lru_grow, _test_indirection_matches_brute_force, _test_page_tree_covers_every_pixel,
		_test_page_tree_skips_hidden, _test_page_tree_stretched_and_scaled, _test_footprint_stays_in_border,
		_test_later_pages_give_way, _test_fade_stamp
	]:
		var before := _failed
		test.call()
		print("%s %s" % ["ok  " if _failed == before else "FAIL", test.get_method()])
	print("%d checks, %d failed" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


func _check(condition: bool, what: String) -> void:
	_checks += 1
	if not condition:
		_failed += 1
		if _failed < 20:
			print("  failed: ", what)


func _test_layout() -> void:
	var layout := VtLayout.new(128, 8, 2)
	_check(layout.tile_side() == 144 and layout.tile_side(1) == 72, "tile sides")
	_check(layout.tile_bytes() == 25920, "tile bytes")
	_check(layout.level_count(16384) == 8 and layout.level_count(128) == 1, "levels")
	_check(layout.is_block_aligned(), "8 + mip is aligned")
	_check(VtLayout.new(128, 4, 1).is_block_aligned(), "4 without mip is aligned")
	_check(not VtLayout.new(128, 4, 2).is_block_aligned(), "4 with mip is not aligned")
	_check(VtLayout.level_offset(8, 8) == 21845, "page total")
	var key := VtLayout.key(3, 7, 200, 511)
	_check(VtLayout.key_vt(key) == 3 and VtLayout.key_level(key) == 7, "key id and level")
	_check(VtLayout.key_page(key) == Vector2i(200, 511), "key page")
	_check(VtLayout.key(0, 1, 0, 0) > VtLayout.key(9, 0, 500, 500), "coarser sorts last")


func _noise_image(size: int) -> Image:
	var image := Image.create_empty(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var v := hash(Vector2i(x / 3, y / 5)) & 255
			image.set_pixel(x, y, Color8(v, (x * 3) & 255, (y * 5) & 255))
	image.generate_mipmaps()
	image.compress(Image.COMPRESS_BPTC)
	return image


## x = largest, y = mean channel difference between a tile and the same texels (wrapped) of the decoded source.
func _tile_error(file: VtPageFile, source: Image, level: int, page: Vector2i) -> Vector2:
	var record := file.read_page(level, page.x, page.y)
	var worst := 0
	var sum := 0.0
	var count := 0
	var at := 0
	for mip in file.layout.mips:
		var side := file.layout.tile_side(mip)
		var bytes := side * side
		var tile := Image.create_from_data(
			side, side, false, Image.FORMAT_BPTC_RGBA, record.slice(at, at + bytes)
		)
		at += bytes
		tile.decompress()
		var whole := source.get_size().x >> (level + mip)
		var picture := Image.create_from_data(
			whole, whole, false, Image.FORMAT_RGBA8, _level_bytes(source, level + mip)
		)
		var corner := page * (file.layout.payload >> mip) - Vector2i.ONE * (file.layout.border >> mip)
		for y in range(0, side, 3):
			for x in side:
				var a := tile.get_pixel(x, y)
				var b := picture.get_pixel(posmod(corner.x + x, whole), posmod(corner.y + y, whole))
				var off := maxi(absi(a.r8 - b.r8), maxi(absi(a.g8 - b.g8), absi(a.b8 - b.b8)))
				worst = maxi(worst, off)
				sum += off
				count += 1
	return Vector2(worst, sum / count)


func _level_bytes(image: Image, level: int) -> PackedByteArray:
	var side := image.get_width() >> level
	var start := image.get_mipmap_offset(level)
	return image.get_data().slice(start, start + side * side * 4)


func _cut_and_compare(layout: VtLayout) -> Vector2:
	var image := _noise_image(512)
	var path := "user://cut_test.vtp"
	var pages := VtPageFile.cut([VtBlockChain.from_image(image)], layout, path)
	_check(pages == 21, "21 pages for 512")
	var file: VtPageFile = VtPageFile.open(path)
	_check(file.levels == 3 and file.maps == 1, "header")
	image.decompress()
	var worst := Vector2.ZERO
	for spec: Vector3i in [Vector3i(0, 0, 0), Vector3i(3, 1, 0), Vector3i(1, 1, 1), Vector3i(0, 0, 2)]:
		worst = worst.max(_tile_error(file, image, spec.z, Vector2i(spec.x, spec.y)))
	return worst


func _test_cut_copies_blocks() -> void:
	_check(_cut_and_compare(VtLayout.new(128, 8, 2)) == Vector2.ZERO, "aligned cut is exact, borders included")
	_check(_cut_and_compare(VtLayout.new(128, 4, 1)) == Vector2.ZERO, "aligned cut without mip is exact")


func _test_cut_encodes_again() -> void:
	var worst := _cut_and_compare(VtLayout.new(128, 4, 2))
	print("  error after encoding again: worst %d, mean %.2f of 255" % [worst.x, worst.y])
	_check(worst.x > 0.0 and worst.y < 6.0, "misaligned cut is close, not exact")


func _test_lru_order_and_pins() -> void:
	var lru := VtLru.new(4)
	for page in 4:
		lru.assign(lru.victim(page + 1), 100 + page, page + 1)
	_check(lru.used == 4, "all used")
	lru.touch(lru.page_of.find(100), 5)
	_check(lru.page_of[lru.victim(6)] == 101, "oldest goes first")
	lru.pin(lru.page_of.find(101))
	lru.touch(lru.page_of.find(101), 6)
	_check(lru.page_of[lru.victim(6)] == 102, "pinned is skipped")
	for page in [102, 103, 100]:
		lru.touch(lru.page_of.find(page), 7)
	_check(lru.victim(7) == VtLru.NONE, "nothing used now is given away")


func _test_lru_grow() -> void:
	var lru := VtLru.new(2)
	lru.assign(lru.victim(1), 7, 1)
	lru.assign(lru.victim(1), 8, 1)
	lru.grow(5)
	_check(lru.page_of.find(7) >= 0 and lru.page_of.find(8) >= 0, "pages stay")
	_check(lru.page_of[lru.victim(1)] == VtLru.NONE, "new slots go first")


func _test_indirection_matches_brute_force() -> void:
	var levels := 5
	var table := VtIndirection.new(levels)
	var random := RandomNumberGenerator.new()
	random.seed = 11
	var resident: Dictionary[Vector3i, int] = {Vector3i(0, 0, 4): 0}
	table.insert(4, 0, 0, 0)
	for step in 600:
		var level := random.randi_range(0, 3)
		var side := VtLayout.pages_per_side(levels, level)
		var page := Vector3i(random.randi() % side, random.randi() % side, level)
		if resident.has(page):
			resident.erase(page)
			table.remove(level, page.x, page.y)
		else:
			resident[page] = step + 1
			table.insert(level, page.x, page.y, step + 1)
		if step % 60 != 59:
			continue
		var wrong := 0
		for l in levels:
			for y in VtLayout.pages_per_side(levels, l):
				for x in VtLayout.pages_per_side(levels, l):
					var up := Vector3i(x, y, l)
					while not resident.has(up):
						up = Vector3i(up.x >> 1, up.y >> 1, up.z + 1)
					if table.lookup(l, x, y) != Vector2i(resident[up], up.z):
						wrong += 1
		_check(wrong == 0, "step %d: %d wrong entries" % [step, wrong])


## Shoots rays through a pixel grid at a tilted plane and at a sphere, computes the exact page of each
## hit with finite differences, and checks that the tree asked for it.
func _test_page_tree_covers_every_pixel() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(16, 16)
	var ball := SphereMesh.new()
	ball.radius = 2.0
	ball.height = 4.0
	for mesh: Mesh in [plane, ball]:
		var size := 8192
		var levels := VtLayout.new().level_count(size)
		var tree := VtPageTree.new()
		tree.build(mesh, 0, levels, size)
		var missed := 0
		var seen: Dictionary[int, bool] = {}
		var asked := 0
		for spec: Array in [
			[Vector3(0, 1.7, 7), Vector3(0.5, 0, 0)], [Vector3(5, 0.4, 5), Vector3(-5, 0.2, -5)],
			[Vector3(3, 6, 1), Vector3(0, 0, 0.1)], [Vector3(-2.6, 1.0, 0.4), Vector3(0, 0.7, 0)]
		]:
			var camera := Transform3D(Basis.IDENTITY, spec[0]).looking_at(spec[1])
			var screen := Vector2(960, 540)
			var view := VtPageTree.View.from(camera, deg_to_rad(70.0), screen)
			var keys := PackedInt64Array()
			tree.collect(view, Transform3D.IDENTITY, 0, keys)
			asked += keys.size()
			var set_of_keys: Dictionary[int, bool] = {}
			for key in keys:
				set_of_keys[key] = true
			for y in range(5, 540, 14):
				for x in range(5, 960, 14):
					var key := _exact_page(mesh, camera, screen, Vector2(x, y), size, levels)
					if key >= 0:
						seen[key] = true
						if not set_of_keys.has(key):
							missed += 1
		print("  %s: %d pages asked in 4 views, %d pages hit, %d pixels missed" % [
			mesh.get_class(), asked, seen.size(), missed])
		_check(missed == 0, "every pixel is covered")


func _uv_at(mesh: Mesh, camera: Transform3D, screen: Vector2, pixel: Vector2) -> Vector2:
	var half := tan(deg_to_rad(35.0))
	var ndc := (pixel + Vector2(0.5, 0.5)) / screen * 2.0 - Vector2.ONE
	var ray := camera.basis * Vector3(ndc.x * half * screen.x / screen.y, -ndc.y * half, -1.0).normalized()
	var from := camera.origin
	if mesh is PlaneMesh:
		if ray.y >= -1e-4:
			return Vector2.INF
		var hit := from - ray * (from.y / ray.y)
		if absf(hit.x) > 7.99 or absf(hit.z) > 7.99:
			return Vector2.INF
		return Vector2(hit.x, hit.z) / 16.0 + Vector2(0.5, 0.5)
	var hits := Geometry3D.segment_intersects_sphere(from, from + ray * 100.0, Vector3.ZERO, 1.997)
	if hits.is_empty():
		return Vector2.INF
	var normal := hits[1]
	var u := fposmod(atan2(normal.x, normal.z) / TAU, 1.0)
	return Vector2(u, acos(clampf(normal.y, -1.0, 1.0)) / PI)


func _exact_page(
	mesh: Mesh, camera: Transform3D, screen: Vector2, pixel: Vector2, size: int, levels: int
) -> int:
	var uv := _uv_at(mesh, camera, screen, pixel)
	var right := _uv_at(mesh, camera, screen, pixel + Vector2.RIGHT)
	var down := _uv_at(mesh, camera, screen, pixel + Vector2.DOWN)
	if uv == Vector2.INF or right == Vector2.INF or down == Vector2.INF:
		return -1
	var dx := (right - uv).length() * size
	var dy := (down - uv).length() * size
	if maxf(dx, dy) > size * 0.3:
		return -1  # Across the seam of the sphere.
	var lod := log(maxf(minf(dx, dy), maxf(dx, dy) / 6.0)) / log(2.0)
	var level := clampi(floori(lod), 0, levels - 1)
	var side := VtLayout.pages_per_side(levels, level)
	var page := Vector2i((uv * side).floor()).clampi(0, side - 1)
	return VtLayout.key(0, level, page.x, page.y)


func _test_page_tree_skips_hidden() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(16, 16)
	var tree := VtPageTree.new()
	tree.build(plane, 0, 6, 4096)
	for spec: Array in [["below", Vector3(0, -2, 0), Vector3(0, 0, 0.1)], ["behind", Vector3(0, 2, 20), Vector3(0, 2, 40)]]:
		var camera := Transform3D(Basis.IDENTITY, spec[1]).looking_at(spec[2])
		var keys := PackedInt64Array()
		tree.collect(VtPageTree.View.from(camera, 1.2, Vector2(960, 540)), Transform3D.IDENTITY, 0, keys)
		_check(keys.is_empty(), "nothing asked from %s: %d" % [spec[0], keys.size()])


## Flat sheet of 8 x 8 m, UV turned by `turn` and `ratio` times sparser along one side; `curve` = radius of a cylinder.
func _sheet(ratio: float, turn: float, curve := 0.0) -> ArrayMesh:
	var n := 24
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	for j in n + 1:
		for i in n + 1:
			var at := Vector2(float(i) / n - 0.5, float(j) / n - 0.5) * 8.0
			points.append(
				Vector3(at.x, 0, at.y) if curve == 0.0
				else Vector3(sin(at.x / curve) * curve, cos(at.x / curve) * curve - curve, at.y)
			)
			var uv := at.rotated(turn) / 12.0
			uvs.append(Vector2(uv.x, uv.y / ratio) + Vector2(0.5, 0.5))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			indices.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Random points of the mesh with exact UV derivatives, at 2560 x 1440: their page must have been asked.
## Checked against both rules for the level: ellipse axes (our shader) and longer of dx, dy (Vulkan).
func _test_page_tree_stretched_and_scaled() -> void:
	var tilt := Basis(Vector3(1, 2, 0.5).normalized(), 0.7)
	for spec: Array in [
		["even, grazing", 1.0, 0.0, 0.0, true, Basis()],
		["even turned 45, grazing", 1.0, PI / 4, 0.0, true, Basis()],
		["stretched 4x, grazing", 4.0, 0.0, 0.0, true, Basis()],
		["stretched 4x turned 45, grazing", 4.0, PI / 4, 0.0, true, Basis()],
		["stretched 10x, grazing", 10.0, 0.0, 0.0, true, Basis()],
		["cylinder", 1.0, PI / 4, 1.5, false, Basis()],
		["cylinder, scale (3, 1, 0.5)", 2.0, 0.4, 1.5, false, Basis.from_scale(Vector3(3, 1, 0.5))],
		["scale (1, 1, 0.25)", 1.0, 0.0, 0.0, false, Basis.from_scale(Vector3(1, 1, 0.25))],
		["scale (3, 1, 1)", 1.0, 0.0, 0.0, false, Basis.from_scale(Vector3(3, 1, 1))],
		["scale (1, 1, 3), grazing", 1.0, 0.0, 0.0, true, Basis.from_scale(Vector3(1, 1, 3))],
		["mirrored", 1.0, 0.0, 0.0, false, Basis.from_scale(Vector3(-1, 1, 1))],
		["sheared", 1.0, 0.0, 1.5, false, tilt * Basis.from_scale(Vector3(2, 1, 0.5)) * tilt.inverse()],
	]:
		_count_missing(spec[0], _sheet(spec[1], spec[2], spec[3]), spec[4], spec[5])


func _count_missing(label: String, mesh: ArrayMesh, grazing: bool, basis: Basis) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 3
	var size := 16384
	var levels := 8
	var tree := VtPageTree.new()
	tree.build(mesh, 0, levels, size)
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var place := Transform3D(basis, Vector3.ZERO)
	var screen := Vector2(2560, 1440)
	var tested := 0
	var missing := 0
	var pages := 0
	for index in 40:
		var fov := deg_to_rad(random.randf_range(40, 75))
		var height := random.randf_range(0.05, 0.4) if grazing else random.randf_range(0.3, 6.0)
		var eye := Vector3(random.randf_range(-6, 6), height, random.randf_range(-6, 6))
		var aim := Vector3(random.randf_range(-3, 3), 0, random.randf_range(-3, 3))
		var camera := Transform3D(Basis.looking_at(aim - eye), eye)
		var view := VtPageTree.View.from(camera, fov, screen)
		var keys := PackedInt64Array()
		tree.collect(view, place, 0, keys)
		pages += keys.size()
		var asked: Dictionary[int, bool] = {}
		for key in keys:
			asked[key] = true
		var to_view := camera.affine_inverse() * place
		var half := Vector2(tan(fov / 2) * screen.x / screen.y, tan(fov / 2))
		for sample in 700:
			var t := random.randi() % (indices.size() / 3) * 3
			var a := to_view * points[indices[t]]
			var ab := to_view * points[indices[t + 1]] - a
			var ac := to_view * points[indices[t + 2]] - a
			var u := random.randf()
			var v := random.randf()
			if u + v > 1.0:
				u = 1.0 - u
				v = 1.0 - v
			var hit := a + ab * u + ac * v
			if hit.z > -0.05 or absf(hit.x) > -hit.z * half.x or absf(hit.y) > -hit.z * half.y:
				continue
			var normal := ab.cross(ac)
			if -normal.dot(hit) * signf(basis.determinant()) >= -1e-6:
				continue  # Seen from behind.
			var uv_ab := uvs[indices[t + 1]] - uvs[indices[t]]
			var uv_ac := uvs[indices[t + 2]] - uvs[indices[t]]
			var sides: Array[Vector2] = []
			for direction: Vector3 in [Vector3.RIGHT, Vector3.UP]:
				var step := direction * (-hit.z / view.pixels_per_metre)
				step -= hit * (normal.dot(step) / normal.dot(hit))
				sides.append((
					uv_ab * step.cross(ac).dot(normal) + uv_ac * ab.cross(step).dot(normal)
				) / normal.length_squared() * size)
			var uv := uvs[indices[t]] + uv_ab * u + uv_ac * v
			for axes: Vector2 in [_ellipse(sides[0], sides[1]), _longer_side(sides[0], sides[1])]:
				var lod := log(maxf(axes.y, axes.x / view.anisotropy)) / log(2.0)
				var level := clampi(floori(lod), 0, levels - 1)
				var page := Vector2i(uv * (1 << (levels - 1 - level)))
				tested += 1
				missing += 0 if asked.has(VtLayout.key(0, level, page.x, page.y)) else 1
	print("  %-32s %d of %d without their page, %d pages a view" % [label, missing, tested, pages / 40])
	_check(missing == 0 and tested > 1000, label)


## Long and short half side: the same maths as vt_axes().
static func _ellipse(dx: Vector2, dy: Vector2) -> Vector2:
	var gap := 0.5 * (dx.x * dx.x + dy.x * dy.x - dx.y * dx.y - dy.y * dy.y)
	var spread := sqrt(gap * gap + pow(dx.x * dx.y + dy.x * dy.y, 2.0))
	var longest := sqrt(0.5 * (dx.length_squared() + dy.length_squared()) + spread)
	return Vector2(longest, absf(dx.cross(dy)) / longest)


static func _longer_side(dx: Vector2, dy: Vector2) -> Vector2:
	return Vector2(maxf(dx.length(), dy.length()), minf(dx.length(), dy.length()))


## Farthest texel read from the pixel, for a card that follows the true ellipse, old rule and new one.
func _test_footprint_stays_in_border() -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 5
	var worst := {old = 0.0, new = 0.0}
	for i in 200000:
		var dx := Vector2.from_angle(random.randf() * TAU) * exp(random.randf_range(0.0, 4.0))
		var dy := Vector2.from_angle(random.randf() * TAU) * exp(random.randf_range(0.0, 4.0))
		var sides := _longer_side(dx, dy)
		var axes := _ellipse(dx, dy)
		for rule: Array in [["old", maxf(sides.y, sides.x / 8.0)], ["new", maxf(axes.y, axes.x / 6.0)]]:
			var tile := pow(2.0, maxf(0.0, floorf(log(rule[1]) / log(2.0))))
			# Half of the long side, then 2 texels for the bilinear filter of the half-size mip.
			worst[rule[0]] = maxf(worst[rule[0]], axes.x / tile * 0.5 + 2.0)
	print("  farthest texel read: %.1f before, %.1f now, border 8" % [worst.old, worst.new])
	_check(worst.old > 8.0 and worst.new <= 8.0 + 1e-3, "footprint inside the border")
	_check(VtLayout.new(128, 8, 2).max_anisotropy() == 6 and VtLayout.new(128, 4, 1).max_anisotropy() == 3, "limits")


func _test_later_pages_give_way() -> void:
	var streamer := VtStreamer.new(FakePool.new(101))
	streamer.tables.append(VtIndirection.new(8))
	streamer._place(VtLayout.key(0, 7, 0, 0), PackedByteArray(), false)
	streamer.lru.pin(streamer.lru.page_of.find(VtLayout.key(0, 7, 0, 0)))
	var now := PackedInt64Array()
	var later := PackedInt64Array()
	for i in 100:
		var key := VtLayout.key(0, 0, i, 0)
		streamer._place(key, PackedByteArray(), false)
		(now if i < 40 else later).append(key)
	streamer._frame += 1
	var missing := VtLayout.key(0, 0, 5, 50)
	now.append(missing)
	streamer.request(now, later)
	_check(streamer._wanted == PackedInt64Array([missing]), "only the visible page is asked")
	_check(streamer._place(missing, PackedByteArray(), false), "a visible page takes the slot of a prefetched one")
	_check(_all_resident(streamer, now), "visible pages stay")
	_check(streamer.lod_bias == 0.0 and streamer.later_bias > 0.0, "prefetch counts, and gives up detail first")
	# A prefetched page must not push out anything asked for now or soon.
	streamer._frame += 1
	var extra := VtLayout.key(0, 0, 7, 70)
	later.append(extra)
	streamer.request(now, later)
	_check(not streamer._wanted.has(extra), "no room, no prefetch")
	_check(not streamer._place(extra, PackedByteArray(), false), "nor does it take a slot")
	_check(_all_resident(streamer, now), "visible pages still there")


func _all_resident(streamer: VtStreamer, keys: PackedInt64Array) -> bool:
	for key in keys:
		if streamer._slot_of(key) == VtLru.NONE:
			return false
	return true


func _test_fade_stamp() -> void:
	var table := VtIndirection.new(3)
	table.insert(2, 0, 0, 1)
	table.insert(1, 1, 0, 2, 77)
	var texel := table._tables[0].get_pixel(3, 1)
	_check(texel.b8 == 77, "finer pages without data show the stamp of the page they borrow")
	_check(table._tables[0].get_pixel(0, 0).b8 == 0, "the others do not")
	table.settle(1, 1, 0)
	_check(table._tables[0].get_pixel(3, 1).b8 == 0 and table.lookup(0, 3, 1) == Vector2i(2, 1), "settled")
	for tick in 600:
		if VtStreamer._stamp(tick) == 0:
			_check(false, "0 is kept for settled pages")
