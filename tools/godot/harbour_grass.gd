## Why the low plants of the shore (HarbourShore/Plants) cost so much: each voice takes away one
## part of their work and leaves the rest, so that triangles, cut-out points, light, wind and
## shadows are told apart. Those called PROVA are lighter ways of drawing them, to be judged by
## the eye later.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_grass.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk] [prova]
extends "res://tools/godot/harbour_lighter.gd"

const LOW_VIEWS: Array[String] = ["promontorio", "rupe_a", "pineta"]
const SHEET_CODE := "res://assets/art/environments/narrows_riva/foglie_porto.gdshaderinc"
const LIBRARY := "res://assets/art/environments/narrows_riva/piante_rupe.glb"
## Blades of fescue lie on this strip of the sheet of the leaves (u up to, v from).
const BLADE := Vector2(0.0236, 0.5)
## Sections of a blade kept by the thinner one, by the triangles it has.
const KEPT: Dictionary[int, PackedInt32Array] = {10: [0, 2, 4, 5], 6: [0, 2, 3]}
const FESCUE := "festuca"

var _plants: ShorePlants
## The drawn plants by level, and what only throws a shadow.
var _levels: Array[Array] = [[], [], []]
var _shades: Array[MeshInstance3D] = []
var _ready_made := false
var _kind_of: Dictionary[Mesh, String] = {}


func _find_voices() -> void:
	_plants = _level.get_node(^"HarbourShore/Plants")
	for title: String in _plants._meshes:
		_kind_of[_plants._meshes[title]] = title
	var grass: Array[MeshInstance3D] = []
	var bushes: Array[MeshInstance3D] = []
	var every: Array[MeshInstance3D] = []
	for drawn: MeshInstance3D in _plants.find_children("*", "MeshInstance3D", false, false):
		every.append(drawn)
		(grass if _kind_of[drawn.mesh].begins_with(FESCUE) else bushes).append(drawn)
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			_shades.append(drawn)
		else:
			_levels[_kind_of[drawn.mesh].right(1).to_int()].append(drawn)
	_say("piante basse", [[_plants, &"visible", false]])
	_say("festuca", _set_all(grass, &"visible", false))
	_say("erica e ginestrone", _set_all(bushes, &"visible", false))
	_say_shadows()
	_say_paints(every)
	_say("primo livello (usa il secondo)", _swap(0, _meshes_of(1)))
	_say("secondo livello (usa il terzo)", _swap(1, _meshes_of(2)))
	_say_trials()


func _say_shadows() -> void:
	var off := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var only := GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var unshaded: Array = _set_all(_shades, &"visible", false)
	var unseen: Array = []
	for level in _levels:
		for drawn: MeshInstance3D in level:
			if drawn.cast_shadow == off:
				unseen.append([drawn, &"visible", false])
			else:
				unshaded.append([drawn, &"cast_shadow", off])
				unseen.append([drawn, &"cast_shadow", only])
	_say("ombre delle piante basse", unshaded)
	_say("piante basse nell'immagine (resta l'ombra)", unseen)


func _say_paints(every: Array[MeshInstance3D]) -> void:
	var alpha := "ALPHA_SCISSOR_THRESHOLD = 0.5;"
	var solid := _rewritten([[alpha, ""], ["ALPHA = clamp(", "float pieno = clamp("]])
	_say("ritaglio (carte piene)", _paint(every, solid))
	var plain := _rewritten([["void fragment() {", "void fragment() {\n\tALBEDO = vec3(0.1);"]])
	plain.code = plain.code.replace("cull_disabled", "cull_disabled, unshaded")
	_say("luce sulle foglie", _paint(every, plain))
	_say("vento", _paint(every, ShorePlants.STILL_LEAVES))


func _say_trials() -> void:
	# The engine draws the vertices twice where TIME moves them: a clock of the game does not count.
	var clock := _rewritten([["float ora = TIME;", "float ora = water_time;"]])
	clock.code = clock.code.replace("#include", "global uniform float water_time;\n#include")
	var moved: Array[MeshInstance3D] = []
	moved.assign(_levels[1])
	_say("PROVA vento con orologio nostro, secondo livello", _paint(moved, clock))
	moved.append_array(_levels[0])
	_say("PROVA vento con orologio nostro, primo e secondo", _paint(moved, clock))
	_say("PROVA primo livello fino a 5 m", _near_until(5.0))
	var whole := _untrimmed()
	var thin := _swap(0, _thinned(0, whole)) + _swap(1, _thinned(1, whole))
	_say("PROVA fili con meno tratti", thin)
	_say("PROVA secondo e terzo senza sagoma", _swap(1, whole) + _swap(2, whole))
	_say("PROVA tutto", thin + _swap(2, whole) + _paint(moved, clock) + _near_until(5.0))


func _set_all(nodes: Array[MeshInstance3D], key: StringName, value: Variant) -> Array:
	return nodes.map(func(one: MeshInstance3D) -> Array: return [one, key, value])


## The shader of the leaves with each [old, new] of `changes` written in.
func _rewritten(changes: Array) -> Shader:
	var code := (load(SHEET_CODE) as ShaderInclude).code
	for change: Array in changes:
		if not code.contains(change[0]):
			_fail("nello shader delle foglie non c'è più: %s" % change[0])
		code = code.replace(change[0], change[1])
	var made := Shader.new()
	made.code = "shader_type spatial;\nrender_mode cull_disabled;\n" + code
	return made


func _paint(nodes: Array[MeshInstance3D], shader: Shader) -> Array:
	var worn := nodes[0].mesh.surface_get_material(0).duplicate() as ShaderMaterial
	worn.shader = shader
	return _set_all(nodes, &"material_override", worn)


func _meshes_of(level: int) -> Dictionary[String, Mesh]:
	var found: Dictionary[String, Mesh] = {}
	for title: String in _plants._meshes:
		found[title.left(-1) + str(level)] = _plants._meshes[title.left(-1) + str(level)]
	return found


## Gives every plant of `level` the mesh of its own kind in `meshes`: of that level if there is one,
## else of the level they have.
func _swap(level: int, meshes: Dictionary[String, Mesh]) -> Array:
	var changes: Array = []
	for drawn: MeshInstance3D in _levels[level]:
		var title := _kind_of[drawn.mesh]
		if not meshes.has(title):
			title = title.left(-1) + meshes.keys()[0].right(1)
		if meshes.has(title):
			changes.append([drawn, &"mesh", meshes[title]])
	return changes


func _near_until(far: float) -> Array:
	var near: Array[MeshInstance3D] = []
	var middle: Array[MeshInstance3D] = []
	near.assign(_levels[0])
	middle.assign(_levels[1])
	return (
		_set_all(near, &"visibility_range_end", far + TideCorner.OVERLAP)
		+ _set_all(middle, &"visibility_range_begin", far)
	)


## The fescue of `level` with fewer sections along each blade: as many blades, just as wide.
func _thinned(level: int, whole: Dictionary[String, Mesh]) -> Dictionary[String, Mesh]:
	var made: Dictionary[String, Mesh] = {}
	for title in whole:
		if title.begins_with(FESCUE) and title.ends_with(str(level)):
			made[title] = ShorePlants.LeafTrim.trim(thinner(whole[title], [10, 6][level]))
	return made


## `mesh` has to come straight from its file: the importer puts its triangles in another order.
static func thinner(mesh: Mesh, sides: int) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var left := PackedInt32Array()
	var step := sides * 3
	var i := 0
	while i < order.size():
		var at := uvs[order[i]]
		if at.x > BLADE.x or at.y < BLADE.y:
			left.append_array(order.slice(i, i + 3))
			i += 3
			continue
		left.append_array(_fewer_rows(order.slice(i, i + step), uvs, KEPT[sides]))
		i += step
	arrays[Mesh.ARRAY_INDEX] = left
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
	)
	made.surface_set_material(0, mesh.surface_get_material(0))
	return made


## The triangles of `blade` with only the rows of corners `kept`, counted from its root.
static func _fewer_rows(
	blade: PackedInt32Array, uvs: PackedVector2Array, kept: PackedInt32Array
) -> PackedInt32Array:
	var corners: Array[int] = []
	for corner in blade:
		if corner not in corners:
			corners.append(corner)
	corners.sort_custom(
		func(a: int, b: int) -> bool:
			if is_equal_approx(uvs[a].y, uvs[b].y):
				return uvs[a].x < uvs[b].x
			return uvs[a].y < uvs[b].y
	)
	# The side that was the front stays the front.
	var first := uvs[blade[0]]
	var turned := (uvs[blade[1]] - first).cross(uvs[blade[2]] - first) < 0.0
	var made := PackedInt32Array()
	for k in kept.size() - 1:
		var low := kept[k] * 2
		var high := kept[k + 1] * 2
		var half := [corners[low], corners[low + 1], corners[high + 1]]
		var other := [corners[low], corners[high + 1], corners[high]]
		for triangle: Array in [half, other]:
			if turned:
				triangle.reverse()
			made.append_array(triangle)
	return made


## The plants as they were drawn, before their cards were cut on the shape of the leaf.
func _untrimmed() -> Dictionary[String, Mesh]:
	var made: Dictionary[String, Mesh] = {}
	var file := GLTFDocument.new()
	var state := GLTFState.new()
	if file.append_from_file(LIBRARY, state) != OK:
		_fail("libreria delle piante non letta")
		return made
	var built := file.generate_scene(state)
	for found: Node in built.find_children("*", "ImporterMeshInstance3D", true, false):
		made[String(found.name)] = found.mesh.get_mesh()
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		made[String(found.name)] = found.mesh
	built.free()
	for title in made:
		if _plants._meshes.has(title) and made[title].get_surface_count() == 1:
			made[title].surface_set_material(0, _plants._meshes[title].surface_get_material(0))
	return made


func _worst_spots() -> Array[Vector4]:
	var known: Array[Vector4] = []
	for view in LOW_VIEWS:
		known.append(Weigh.VIEWS[view])
	var spots := _standing(known)
	if spots.size() != known.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), known.size()])
	return spots


## Every voice is drawn once before it is measured: its shader would be made ready in the meantime.
func _round(light: String, spot: Vector4) -> void:
	if not _ready_made:
		_ready_made = true
		for title in _voices:
			var before: Array = []
			for change: Array in _voices[title]:
				before.append(change[0].get(change[1]))
				change[0].set(change[1], change[2])
			await _frames(1 if _software else WARM_UP)
			for i in before.size():
				_voices[title][i][0].set(_voices[title][i][1], before[i])
	await super(light, spot)
