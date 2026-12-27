## Puts side by side the levels of detail of everything in a land, each pair at the distance where
## one gives way to the other, and lists the pairs that differ most: the ones whose change shows.
## Then compares the twins of LevelBlend with the paints they stand for.
##
## Usage: godot --path . --resolution 640x360 res://tools/godot/level_check.tscn -- \
##   <land> <out_dir> [worst=<n>] [most=<n>] [only=<part of a name>]
## Only the `most` pairs that are largest on the screen when they change are compared (200).
## Writes levels.json, one line for each pair: name, distance (m), `shape` = pixels covered by one
## level and not by the other, `colour` = mean difference where both are (0 to 255), `weight` =
## the whole difference in pixels, `tone` = change of the mean colour. The worst pairs are saved
## as pictures, near level and far level; so are the twins that differ, after their paints.
extends Node

const HEIGHT := 3000.0
## The picture is a cut-out of the one of the game at 1280x720 with a 65 degree lens.
const LENS := 35.36
const BACK := Color(1.0, 0.0, 1.0)

var _camera: Camera3D
var _stand: Node3D


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[1]
	DirAccess.make_dir_recursive_absolute(out)
	var worst := 12
	var most := 200
	var only := ""
	for word in args.slice(2):
		if word.begins_with("worst="):
			worst = word.get_slice("=", 1).to_int()
		elif word.begins_with("most="):
			most = word.get_slice("=", 1).to_int()
		elif word.begins_with("only="):
			only = word.get_slice("=", 1)
	var world: StillmereWorld = (
		load("res://src/levels/%s/%s_world.tscn" % [args[0], args[0]]).instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var pairs := _pairs_of(world, only)
	_build_stand(world)
	var twins := await _check_twins(world, out)
	var largest := pairs.keys()
	largest.sort_custom(
		func(a: String, b: String) -> bool: return _size(pairs[a]) > _size(pairs[b])
	)
	largest = largest.slice(0, most)
	print("%d pairs of levels, %d compared" % [pairs.size(), largest.size()])
	var rows: Array[Dictionary] = []
	for key: String in largest:
		rows.append(await _compare(pairs[key]))
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["weight"] > b["weight"])
	for i in mini(worst, rows.size()):
		_save(rows[i], "%s/%02d_%s.png" % [out, i, rows[i]["name"]])
	for row in rows:
		row.erase("shots")
	var file := FileAccess.open("%s/levels.json" % out, FileAccess.WRITE)
	file.store_string(JSON.stringify({"pairs": rows, "twins": twins}, "\t"))
	file.close()
	OS.kill(OS.get_process_id())


## One node of each side for every different pair of meshes.
func _pairs_of(world: Node, only: String) -> Dictionary[String, Array]:
	var pairs: Dictionary[String, Array] = {}
	for border in LevelBlend.switches_of(
		world.find_children("*", "GeometryInstance3D", true, false)
	):
		var near := border.near.filter(_is_seen)
		var far := border.far.filter(_is_seen)
		if near.is_empty() or far.is_empty():
			continue
		var kind := String(near[0].get_meta("rule_id", near[0].get_parent().name))
		var key := (
			"%d|%d|%.0f"
			% [_mesh(near[0]).get_rid().get_id(), _mesh(far[0]).get_rid().get_id(), border.distance]
		)
		if not pairs.has(key) and (only == "" or kind.contains(only)):
			pairs[key] = [near, far, border, kind]
	return pairs


static func _is_seen(node: GeometryInstance3D) -> bool:
	return (
		node.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		and _mesh(node) != null
	)


static func _mesh(node: GeometryInstance3D) -> Mesh:
	if node is MeshInstance3D:
		return (node as MeshInstance3D).mesh
	if node is MultiMeshInstance3D:
		return (node as MultiMeshInstance3D).multimesh.mesh
	return null


func _build_stand(world: StillmereWorld) -> void:
	# Off with everything below: only the stand is drawn.
	for child in world.get_children():
		if child is Node3D and not child is DirectionalLight3D:
			(child as Node3D).hide()
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	cycle.time_of_day = 11.0
	cycle.apply()
	cycle.holding = true
	cycle.process_mode = Node.PROCESS_MODE_DISABLED
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.fov = LENS
	_camera.far = 1000.0
	var plain := Environment.new()
	plain.background_mode = Environment.BG_COLOR
	plain.background_color = BACK
	plain.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	plain.ambient_light_color = Color(0.75, 0.82, 0.9)
	plain.ambient_light_energy = 0.6
	_camera.environment = plain
	add_child(_camera)
	_camera.current = true
	_stand = Node3D.new()
	add_child(_stand)
	_stand.position.y = HEIGHT


## How large a pair is on the screen when it changes.
static func _size(pair: Array) -> float:
	var border: LevelBlend.Switch = pair[2]
	return (
		border.radius / border.distance
		if pair[0][0] is MeshInstance3D
		else _reach(pair) / border.distance
	)


## Radius of one piece of a pair (m): the border of a group has the radius of the group.
static func _reach(pair: Array) -> float:
	var node: GeometryInstance3D = pair[0][0]
	return (node.global_transform.basis * _mesh(node).get_aabb().size).length() * 0.5


func _compare(pair: Array) -> Dictionary:
	var border: LevelBlend.Switch = pair[2]
	var shots: Array[Image] = []
	for side: int in [0, 1]:
		_put_on_stand(pair[side], border)
		shots.append(await _shoot(border.distance, _size(pair)))
	var row := difference(shots[0], shots[1])
	row["name"] = String(pair[3]).validate_filename()
	row["distance"] = snappedf(border.distance, 0.1)
	row["shots"] = shots
	return row


## A copy of the nodes of one level, with the place in the middle of the stand.
func _put_on_stand(nodes: Array, border: LevelBlend.Switch) -> void:
	for child in _stand.get_children():
		child.free()
	for node: GeometryInstance3D in nodes:
		var copy := MeshInstance3D.new()
		copy.mesh = _mesh(node)
		copy.material_override = node.material_override
		var place := node.global_transform
		if node is MultiMeshInstance3D:
			place = Transform3D(place.basis, Vector3.ZERO)
			var middle := copy.mesh.get_aabb().get_center()
			place.origin = -(place.basis * middle)
		else:
			place.origin -= border.at
			for i in copy.mesh.get_surface_count():
				copy.set_surface_override_material(
					i, (node as MeshInstance3D).get_surface_override_material(i)
				)
		copy.transform = place
		_stand.add_child(copy)


## A picture of the stand from `away` metres, cut around a thing of this size (radius over
## distance).
func _shoot(away: float, size := 1.0) -> Image:
	_camera.position = Vector3(0.0, HEIGHT + away * 0.12, away)
	_camera.look_at(Vector3(0.0, HEIGHT, 0.0))
	for i in 2:
		await RenderingServer.frame_post_draw
	var picture := get_viewport().get_texture().get_image()
	var tall := float(picture.get_height())
	var half := mini(int(size / tan(deg_to_rad(LENS * 0.5)) * tall * 0.55) + 4, int(tall * 0.5))
	var middle := picture.get_size() / 2
	return picture.get_region(Rect2i(middle - Vector2i(half, half), Vector2i(half, half) * 2))


static func difference(a: Image, b: Image) -> Dictionary:
	a.convert(Image.FORMAT_RGB8)
	b.convert(Image.FORMAT_RGB8)
	var one := a.get_data()
	var two := b.get_data()
	var back := a.get_pixel(1, 1)
	var empty: Array[int] = [back.r8, back.g8, back.b8]
	var shape := 0
	var both := 0
	var colour := 0
	var weight := 0
	var tone: Array[int] = [0, 0, 0]
	for i in range(0, one.size(), 3):
		var step: int = (
			absi(one[i] - two[i]) + absi(one[i + 1] - two[i + 1]) + absi(one[i + 2] - two[i + 2])
		)
		if step == 0 and one[i] == empty[0] and one[i + 2] == empty[2] and one[i + 1] == empty[1]:
			continue
		var in_one: bool = one[i] != empty[0] or one[i + 1] != empty[1] or one[i + 2] != empty[2]
		var in_two: bool = two[i] != empty[0] or two[i + 1] != empty[1] or two[i + 2] != empty[2]
		if in_one and in_two:
			both += 1
			colour += step
			weight += step
			for c in 3:
				tone[c] += two[i + c] - one[i + c]
		else:
			shape += 1
			weight += 200
	var many := maxf(both, 1.0)
	return {
		"pixels": both + shape,
		"shape": shape,
		"colour": snappedf(colour / many / 3.0, 0.1),
		"tone":
		[
			snappedf(tone[0] / many, 0.1),
			snappedf(tone[1] / many, 0.1),
			snappedf(tone[2] / many, 0.1)
		],
		"weight": snappedf(weight / 765.0, 0.1),
	}


func _save(row: Dictionary, path: String) -> void:
	var shots: Array = row["shots"]
	var a: Image = shots[0]
	var b: Image = shots[1]
	var sheet := Image.create_empty(a.get_width() * 2, a.get_height(), false, Image.FORMAT_RGB8)
	sheet.blit_rect(a, Rect2i(Vector2i.ZERO, a.get_size()), Vector2i.ZERO)
	sheet.blit_rect(b, Rect2i(Vector2i.ZERO, b.get_size()), Vector2i(a.get_width(), 0))
	sheet.save_png(path)


## Every different plain paint of the borders of a land beside its twin, on the mesh that wears it.
func _check_twins(world: Node, out: String) -> Dictionary:
	var seen: Dictionary[String, bool] = {}
	var refused: Dictionary[String, int] = {}
	var worst := {}
	var blend := LevelBlend.new()
	for border in LevelBlend.switches_of(
		world.find_children("*", "GeometryInstance3D", true, false)
	):
		for node: GeometryInstance3D in (border.near + border.far).filter(_is_seen):
			var mesh := _mesh(node)
			for i in mesh.get_surface_count():
				var paint := node.material_override
				if paint == null:
					paint = mesh.surface_get_material(i)
					if node is MeshInstance3D:
						paint = (node as MeshInstance3D).get_active_material(i)
				if paint == null:
					continue
				if not TwinCode.can_write(paint):
					refused[paint.resource_name] = refused.get(paint.resource_name, 0) + 1
					continue
				var code: String = (
					(paint as ShaderMaterial).shader.resource_path
					if paint is ShaderMaterial
					else TwinCode.of_plain(paint as BaseMaterial3D)
				)
				if seen.has(code):
					continue
				seen[code] = true
				var shots: Array[Image] = []
				for with: Material in [paint, blend.twin_of(paint)]:
					_put_on_stand([node], border)
					var copy := _stand.get_child(0) as MeshInstance3D
					copy.material_override = null
					var bare := StandardMaterial3D.new()
					for k in mesh.get_surface_count():
						copy.set_surface_override_material(k, with if k == i else bare)
					if with != paint:
						# Half and half, as in the middle of a change: together they are whole.
						var rest := copy.duplicate() as MeshInstance3D
						copy.add_sibling(rest)
						copy.set_instance_shader_parameter(TwinCode.PHASE, 0.5)
						rest.set_instance_shader_parameter(TwinCode.PHASE, -0.5)
					shots.append(await _shoot(maxf(_reach([[node]]) * 2.5, 2.0)))
				var found := difference(shots[0], shots[1])
				if float(found["weight"]) > 1.0:
					found["shots"] = shots
					_save(found, "%s/twin_%02d.png" % [out, worst.size()])
					found.erase("shots")
					worst["%s (%s)" % [paint.resource_name, node.name]] = found
	blend.free()
	print(
		"%d kinds of paint, %d twins that differ, refused %s" % [seen.size(), worst.size(), refused]
	)
	return {"kinds": seen.size(), "differ": worst, "refused": refused}
