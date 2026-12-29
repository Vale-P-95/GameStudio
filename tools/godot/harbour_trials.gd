## The lightening trials of the harbour, one change at a time: what each saves and what it changes
## in the picture. It is harbour_cost (same lights, Wren with her weapons, 2560x1440) with other
## voices, and it also stands inside every lit room.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_trials.tscn -- <folder> [WxH]
##   [punti=costi.json]
## In costi.md the row "tutto acceso" is the game as it is. "pini che colorano anche il nascosto"
## and "ombre di giorno morbide come prima" put back what was there: read "Risparmio ms" with the
## sign turned (a negative number is what the game saves). "torre" is what the tower costs.
## "schiuma e bagnato con le scorciatoie" is not in the game yet: its saving is read as it stands,
## and its points must be those of "controllo".
## For each view it writes the picture of each change beside the one without it, of the very same
## instant, and counts the points that differ; "controllo" is how many differ with no change at all.
## "sabbia con le scorciatoie" is on trial too. "48 orme" is what the prints of a walk cost (a row
## far from the eye, seen nowhere), with the sand of the game and with the one on trial.
## "sagome d'ombra" are on trial as well: the shadow shapes at a coarser level of detail.
## "bagnato solo dove serve" is on trial too.
## The game as it is is measured before and after every voice (rows of costi.json, with the heat and
## the clock of the card): a voice is to be set beside the two rows next to it.
## In a few views the camera also walks sideways, to count how much each way of drawing flickers.
## With `insieme` every view is only measured whole.
extends "res://tools/godot/harbour_cost.gd"

const OVERDRAWN_PINES := "pini che colorano anche il nascosto"
const SOFTER_DAY := "ombre di giorno morbide come prima"
const TOWER := "torre"
const SHORT_SURF := "schiuma e bagnato con le scorciatoie"
const SHORT_SAND := "sabbia con le scorciatoie"
const TRODDEN := "48 orme lontane sulla sabbia"
const SHORT_TRODDEN := "sabbia con le scorciatoie e 48 orme"
const SAND_ON_TRIAL := preload("res://tools/godot/sabbia_leggera.gdshader")
## Where the made-up prints lie (x, z, m): out of every view, they only cost.
const AWAY := 10000.0
const SIMPLER := "sagome d'ombra più semplici"
const SIMPLEST := "sagome d'ombra molto più semplici"
## How much earlier the meshes that only throw a shadow go to a coarser level of detail.
const SHADE_BIAS := {SIMPLER: 0.5, SIMPLEST: 0.2}
const DRY_COAT := "bagnato solo dove serve"
const COAT_ON_TRIAL := preload("res://tools/godot/harbour_wet_coat_leggero.gdshader")
const SURF := "res://assets/art/shaders/harbour_shore.gdshaderinc"
const SHORT_INCLUDE := "res://tools/godot/harbour_shore_leggero.gdshaderinc"
## The shaders that paint the surf of the shore on what stands by the water.
const SURFED: Array[Shader] = [
	preload("res://assets/art/shaders/harbour_wet_coat.gdshader"),
	preload("res://src/levels/narrows_porto/sabbia.gdshader"),
	preload("res://src/levels/narrows_porto/greybox.gdshader"),
]
const PINE_MATERIAL := "foglie_alte"
## The view of the tower, as in the table of places.
const TOWER_SPOT := Vector4(2.6, 3.6, -7.0, deg_to_rad(149.0))
## The camera walks in the first views of the measure (the pines) and in that of the tower.
const WALKED_VIEWS := 2
const STEPS := 9
const STEP := 0.04
## Places nearer than this (m) are the same one.
const SAME := 2.0

var _seen: Array[Dictionary] = []
var _made: Dictionary = {}
var _walked: Array[Dictionary] = []
var _seen_views: Array[String] = []


## The filter of the shadows is not a property of anything: this makes it one. `softer` gives the
## day back the softest shadows it had; at dusk nothing changes.
class Filter:
	var level: Node
	var softer := false:
		set(value):
			softer = value
			if not value:
				level.call(&"_filter_shadows")
				return
			if not level.get_node("OpenSky").visible:
				RenderingServer.directional_soft_shadow_filter_set_quality(
					RenderingServer.SHADOW_QUALITY_SOFT_ULTRA
				)


func _open_level() -> void:
	await super()
	# Without a graphics card only the working of the trial is checked: the shadow maps go small, or
	# a single frame takes minutes and the memory runs out.
	if _software:
		RenderingServer.directional_shadow_atlas_set_size(512, true)
		get_viewport().positional_shadow_atlas_size = 512
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	_made = _level.occluded
	print("HARBOUR|OCCLUDERS|%s" % JSON.stringify(_made))
	if _made["occlusori"] == 0:
		_fail("nessun occlusore: la prova dell'occlusion culling non dice niente")


func _find_voices() -> void:
	var leaves := load(TideCorner.MATERIALS % PINE_MATERIAL) as ShaderMaterial
	var before := Shader.new()
	before.code = leaves.shader.code.replace("depth_draw_opaque", "depth_draw_always")
	if before.code == leaves.shader.code:
		_fail("il materiale dei pini non è quello che la prova si aspetta")
	_say(OVERDRAWN_PINES, [[leaves, &"shader", before]])
	var filter := Filter.new()
	filter.level = _level
	_say(SOFTER_DAY, [[filter, &"softer", true]])
	_say(TOWER, [[_level.get_node("Torre"), &"visible", false]])
	var shortened: Array = []
	for shader in SURFED:
		var code := shader.code.replace(SURF, SHORT_INCLUDE)
		if code == shader.code:
			_fail("uno shader della riva non include più la schiuma: %s" % shader.resource_path)
		shortened.append([shader, &"code", code])
	_say(SHORT_SURF, shortened)
	_say(DRY_COAT, [[HarbourSea.WET_COAT, &"code", COAT_ON_TRIAL.code]])
	_say_sand()
	_say_shades()


## The sand on trial, and what the prints cost with the sand of the game and with that one.
func _say_sand() -> void:
	var sand := _level.get_node("Sand") as HarbourSand
	var prints := PackedVector4Array()
	for i in HarbourSand.KEPT:
		prints.append(Vector4(AWAY + i * HarbourSand.STRIDE, AWAY, 0.0, 1.0))
	var short: Array = [[HarbourSand.SURFACE, &"code", SAND_ON_TRIAL.code]]
	var trodden: Array = [
		[sand.material, &"shader_parameter/prints", prints],
		[sand.material, &"shader_parameter/print_count", prints.size()],
	]
	var box := [sand.material, &"shader_parameter/print_box", HarbourSand.box_of(prints)]
	_say(SHORT_SAND, short)
	_say(TRODDEN, trodden)
	_say(SHORT_TRODDEN, short + trodden + [box])


## The meshes that are never seen and only throw a shadow (rooms, finished corners, heavy plants
## and rocks), drawn with fewer triangles by the levels of detail they already have.
func _say_shades() -> void:
	var shades := _level.find_children("*", "MeshInstance3D", true, false).filter(
		func(drawn: MeshInstance3D) -> bool:
			return drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	)
	if shades.is_empty():
		_fail("nessuna sagoma d'ombra: la prova non dice niente")
	print("HARBOUR|SHADES|%d sagome" % shades.size())
	for title: String in SHADE_BIAS:
		var changes: Array = []
		for drawn: MeshInstance3D in shades:
			changes.append([drawn, &"lod_bias", SHADE_BIAS[title]])
		_say(title, changes)


## The game as it is before every voice, and once more at the end: each trial has its "before" and
## its "after" at a few seconds, so a card that heats and slows down weighs on both alike.
func _round(light: String, spot: Vector4) -> void:
	if not _sees_wren() and not spot in _rooms:
		_fail("Wren non è nell'immagine in %s" % spot_name(spot))
	for title in _voices:
		await _measure(light, spot, WHOLE)
		await _without(light, spot, title)
	await _measure(light, spot, WHOLE)


## The middle of every lit room too, with the places of an earlier run or with new ones. In a room
## the eye may come too near to see Wren: it is not a fault of the run.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	var middles: Array[Vector4] = []
	for room: LitRoom in _level.find_children("*", "LitRoom", false, false):
		var middle := room.transform * room.inside.get_center()
		var low := (room.transform * room.inside.position).y
		middles.append(Vector4(middle.x, low, middle.z, 0.0))
	for room_spot in _standing(middles):
		var there := spots.filter(
			func(at: Vector4) -> bool: return _place(at).distance_to(_place(room_spot)) < SAME
		)
		if there.is_empty():
			spots.append(room_spot)
			_rooms.append(room_spot)
		else:
			_rooms.append_array(there)
	spots.append_array(_standing([TOWER_SPOT]))
	return spots


## Instead of the FSR 2 pair: each change and the game as it is, at the very same instant.
func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	# The sea and the clouds move by the clock of the shaders, which a pause does not stop.
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	var name_of := "%s_%s" % [light, spot_name(spot)]
	print("HARBOUR|immagini|%s" % name_of)
	var as_it_is := await _picture()
	_pictures[name_of + "_com_e"] = as_it_is
	for title: String in _voices:
		var changes := _voices[title]
		var before: Array = []
		for change: Array in changes:
			before.append(change[0].get(change[1]))
			change[0].set(change[1], change[2])
		var picture := await _picture()
		for i in changes.size():
			changes[i][0].set(changes[i][1], before[i])
		_pictures["%s_senza %s" % [name_of, title]] = picture
		var points := _different(as_it_is, picture)
		_seen.append({"vista": name_of, "voce": title, "punti_diversi": points})
		print("HARBOUR|IMAGE|%s|%s|%d punti diversi" % [name_of, title, points])
	# The same picture once more: what differs here differs by itself, and is no change of ours.
	var again := _different(as_it_is, await _picture())
	_seen.append({"vista": name_of, "voce": "controllo", "punti_diversi": again})
	print("HARBOUR|IMAGE|%s|controllo|%d punti diversi" % [name_of, again])
	if not _seen_views.has(spot_name(spot)):
		_seen_views.append(spot_name(spot))
	var tower := Vector2(spot.x, spot.z).distance_to(Vector2(TOWER_SPOT.x, TOWER_SPOT.z)) < SAME
	if _seen_views.find(spot_name(spot)) < WALKED_VIEWS or tower:
		await _walk(name_of)
	_found["moto"] = _walked
	_found["occlusori"] = _made
	_found["immagini"] = _seen
	Engine.time_scale = pace
	get_tree().paused = false


## The camera walks sideways a few steps, with the game as it is and then with each of the two ways
## it had before and with the one on trial: how many points jump from one step to the next is how
## much it flickers.
func _walk(name_of: String) -> void:
	var start := _camera.global_transform
	for title: String in [
		"", OVERDRAWN_PINES, SOFTER_DAY, SHORT_SURF, DRY_COAT, SHORT_SAND, SIMPLER, SIMPLEST
	]:
		var changes: Array = _voices.get(title, [])
		var before: Array = []
		for change: Array in changes:
			before.append(change[0].get(change[1]))
			change[0].set(change[1], change[2])
		var last: Image = null
		var jumps := 0
		for step in STEPS:
			_camera.global_transform = start.translated(start.basis.x * step * STEP)
			var picture := await _picture()
			if last != null:
				jumps += _different(last, picture, 32)
			last = picture
		for i in changes.size():
			changes[i][0].set(changes[i][1], before[i])
		var how := "com'è" if title.is_empty() else title
		@warning_ignore("integer_division")
		var each := jumps / (STEPS - 1)
		_walked.append({"vista": name_of, "voce": how, "salti": each})
		print("HARBOUR|MOTO|%s|%s|%d salti a passo" % [name_of, how, each])
	_camera.global_transform = start


## The picture now, after the shadows of the sun have been fitted to what they reach.
func _picture() -> Image:
	_level.get_node("DayNightCycle").call(&"_fit_shadows", _level.sun, _camera)
	await _frames(3 if _software else WARM_UP)
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


## Points of `a` and `b`, of the same size, that differ by more than `by` in any colour (0-255).
static func _different(a: Image, b: Image, by := 8) -> int:
	var left := a.duplicate() as Image
	var right := b.duplicate() as Image
	left.convert(Image.FORMAT_RGB8)
	right.convert(Image.FORMAT_RGB8)
	var one := left.get_data()
	var two := right.get_data()
	var count := 0
	for i in range(0, one.size(), 3):
		if (
			absi(one[i] - two[i]) > by
			or absi(one[i + 1] - two[i + 1]) > by
			or absi(one[i + 2] - two[i + 2]) > by
		):
			count += 1
	return count
