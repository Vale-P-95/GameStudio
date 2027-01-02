## Why the low plants of the shore (HarbourShore/Plants) cost so much: each voice takes away one
## part of their work and leaves the rest, so that triangles, cut-out points, light, wind and
## shadows are told apart. Those called COM'ERA take back what was made lighter: their
## saving comes with the sign turned. Those called PROVA are still to be judged by the eye.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_grass.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk] [prova]
## Each view is also saved as a picture, with the world stopped: as it is (`dopo`), with the tufts
## as they were (`prima`, twice: what changes between the two is noise) and with the simpler light.
extends "res://tools/godot/harbour_lighter.gd"

const LOW_VIEWS: Array[String] = ["promontorio", "rupe_a", "pineta"]
const SHEET_CODE := "res://assets/art/environments/narrows_riva/foglie_porto.gdshaderinc"
const LIBRARY := "res://assets/art/environments/narrows_riva/piante_rupe.glb"
## How much light goes through the leaves and the blades on the sheet, in the mean.
const THROUGH := "vec3(0.5, 0.5, UV.x < 0.0236 ? 0.39 : 0.61)"
const FESCUE := "festuca"
const SIMPLER := "PROVA luce semplice dal secondo livello"

var _plants: ShorePlants
## The drawn plants by level, and what only throws a shadow.
var _levels: Array[Array] = [[], [], []]
var _shades: Array[MeshInstance3D] = []
var _ready_made := false
var _kind_of: Dictionary[Mesh, String] = {}
## The tufts as they were, whatever moves the wind.
var _old_tufts: Array = []
var _photographed: Dictionary[String, bool] = {}


func _find_voices() -> void:
	_plants = _level.get_node(^"HarbourShore/Plants")
	for title: String in _plants._meshes:
		_kind_of[_plants._meshes[title]] = title
	var grass: Array[MeshInstance3D] = []
	var bushes: Array[MeshInstance3D] = []
	var every: Array[MeshInstance3D] = []
	for drawn: MeshInstance3D in _plants.find_children("*", "MeshInstance3D", false, false):
		every.append(drawn)
		(grass if _is_fescue(drawn) else bushes).append(drawn)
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
	_say_before()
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
	var clock := ["// Foglie, fiori", "#define OROLOGIO\n// Foglie, fiori"]
	var solid := _rewritten([clock, [alpha, ""], ["ALPHA = clamp(", "float pieno = clamp("]])
	_say("ritaglio (carte piene)", _paint(every, solid))
	var plain := _rewritten(
		[clock, ["void fragment() {", "void fragment() {\n\tALBEDO = vec3(0.1);"]]
	)
	plain.code = plain.code.replace("cull_disabled", "cull_disabled, unshaded")
	_say("luce sulle foglie", _paint(every, plain))
	_say("vento", _paint(every, ShorePlants.STILL_LEAVES))


## What the game draws already, taken back to how it was before: the saving has its sign turned.
func _say_before() -> void:
	var timed := _rewritten([["float ora = TIME;", "float ora = TIME;"]])
	var moved: Array[MeshInstance3D] = []
	moved.assign(_levels[0] + _levels[1])
	var wind := _paint(moved, timed)
	var whole := _whole_plants()
	var blades := _swap(0, whole) + _swap(1, whole)
	_say("COM'ERA vento con TIME", wind)
	_say("COM'ERA fili con tutti i tratti", blades)
	_say("COM'ERA tutto", wind + blades)
	_old_tufts = blades


## Lighter light on the leaves: its look is still to be judged.
func _say_trials() -> void:
	var clock := [["// Foglie, fiori", "#define OROLOGIO\n// Foglie, fiori"]]
	var still := [["// Foglie, fiori", "#define FERME\n// Foglie, fiori"]]
	# The sheet of the reliefs is not read: its blue, how much light goes through, is its mean.
	var flat := [["texture(normali, UV, -0.4).xyz", THROUGH]]
	var far: Array = _light_by(clock + flat, still + flat, ", specular_disabled, diffuse_lambert")
	_say(SIMPLER, far)
	var near: Array[MeshInstance3D] = []
	near.assign(_levels[0])
	var simple := _rewritten(clock + flat, ", specular_disabled, diffuse_lambert")
	_say("PROVA luce semplice ovunque", far + _paint(near, simple))
	_say("PROVA senza rilievo dal secondo livello", _light_by(clock + flat, still + flat, ""))
	var by_corner := _light_by(clock, still, ", vertex_lighting")
	_say("PROVA luce sui vertici dal secondo livello", by_corner)
	_say("PROVA ciuffi vicini fino a 5 m", _tufts_until(5.0))


## The middle and the far level, each with its own changes to the shader.
func _light_by(middle: Array, far: Array, modes: String) -> Array:
	var second: Array[MeshInstance3D] = []
	var third: Array[MeshInstance3D] = []
	second.assign(_levels[1])
	third.assign(_levels[2])
	return _paint(second, _rewritten(middle, modes)) + _paint(third, _rewritten(far, modes))


func _set_all(nodes: Array[MeshInstance3D], key: StringName, value: Variant) -> Array:
	return nodes.map(func(one: MeshInstance3D) -> Array: return [one, key, value])


## The shader of the leaves with each [old, new] of `changes` written in.
func _rewritten(changes: Array, modes := "") -> Shader:
	var code := (load(SHEET_CODE) as ShaderInclude).code
	for change: Array in changes:
		if not code.contains(change[0]):
			_fail("nello shader delle foglie non c'è più: %s" % change[0])
		code = code.replace(change[0], change[1])
	var made := Shader.new()
	made.code = "shader_type spatial;\nrender_mode cull_disabled%s;\n" % modes + code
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


func _is_fescue(drawn: MeshInstance3D) -> bool:
	return _kind_of[drawn.mesh].begins_with(FESCUE)


func _tufts_until(far: float) -> Array:
	var near: Array[MeshInstance3D] = []
	var middle: Array[MeshInstance3D] = []
	near.assign(_levels[0].filter(_is_fescue))
	middle.assign(_levels[1].filter(_is_fescue))
	return (
		_set_all(near, &"visibility_range_end", far + TideCorner.OVERLAP)
		+ _set_all(middle, &"visibility_range_begin", far)
	)


## The plants with every section of their blades, as they were.
func _whole_plants() -> Dictionary[String, Mesh]:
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
			made[title] = ShorePlants.LeafTrim.trim(made[title])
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
	var title := "%s_%s" % [light, spot_name(spot)]
	if not _photographed.has(title):
		_photographed[title] = true
		await _photograph(title)
	await super(light, spot)


func _photograph(title: String) -> void:
	await _frames(1 if _software else WARM_UP)
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	await _shoot(title + "_prima", _old_tufts)
	await _shoot(title + "_prima2", _old_tufts)
	await _shoot(title + "_dopo", [])
	await _shoot(title + "_luce_semplice", _voices[SIMPLER])
	Engine.time_scale = pace


## A picture with `changes` on, which are then taken back.
func _shoot(title: String, changes: Array) -> void:
	var before: Array = []
	for change: Array in changes:
		before.append(change[0].get(change[1]))
		change[0].set(change[1], change[2])
	await _frames(1 if _software else WARM_UP)
	if not _software:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(_folder.path_join(title + ".png"))
	for i in before.size():
		changes[i][0].set(changes[i][1], before[i])
