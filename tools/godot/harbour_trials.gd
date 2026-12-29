## The lightening trials of the harbour, one change at a time: what each saves and what it changes
## in the picture. It is harbour_cost (same lights, Wren with her weapons, 2560x1440) with other
## voices, and it also stands inside every lit room.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_trials.tscn -- <folder> [WxH]
##   [punti=costi.json]
## In costi.md the row "tutto acceso" is the game as it is. In the other rows "Risparmio ms" is what
## the change saves; in "senza occlusion culling" and "ombre intere delle piante basse" read its
## sign turned (a negative number is what the game saves). The voices of harbour_cost (shadows of
## the sun, of the open sky and of the lamps, the sea...) are measured by harbour_cost itself.
## "ombre dei pini" and "bordi sfumati dei pini" only say where their cost lies: both change the
## picture. In "pini che colorano anche il nascosto" read the sign turned, as above.
## For each view it writes the picture of each change beside the one without it, of the very same
## instant, and counts the points that differ; "controllo" is how many differ with no change at all.
## Look at them before believing a saving. With `insieme` every view is only measured whole.
extends "res://tools/godot/harbour_cost.gd"

const CULLING := "occlusion culling"
const FULL_PLANT_SHADOWS := "ombre intere delle piante basse"
const PINE_SHADOWS := "ombre dei pini"
const SOFT_PINES := "bordi sfumati dei pini"
const HARDER := "ombre un po' meno morbide"
const OVERDRAWN_PINES := "pini che colorano anche il nascosto"
const PINE_MATERIAL := "foglie_alte"
const LOW_LEAVES := "res://assets/art/environments/narrows_riva/foglie_porto.gdshader"
## Places nearer than this (m) are the same one.
const SAME := 2.0

var _seen: Array[Dictionary] = []
var _made: Dictionary = {}


## The filter of the shadows is not a property of anything: this makes it one. `lower` takes one
## step of softness away from what the game asks by day or at dusk.
class Filter:
	var level: Node
	var lower := false:
		set(value):
			lower = value
			if not value:
				level.call(&"_filter_shadows")
				return
			var dusk: bool = level.get_node("OpenSky").visible
			RenderingServer.directional_soft_shadow_filter_set_quality(
				(
					RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
					if dusk
					else RenderingServer.SHADOW_QUALITY_SOFT_HIGH
				)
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
	_say(CULLING, [[get_viewport(), &"use_occlusion_culling", false]])
	var plants: ShorePlants = _level.get_node("HarbourShore/Plants")
	_say(FULL_PLANT_SHADOWS, [[plants, &"lightened", false]])
	_say_pines()
	var filter := Filter.new()
	filter.level = _level
	_say(HARDER, [[filter, &"lower", true]])


## Where the cost of the pines lies: their shadows, or their leaves against the sky.
func _say_pines() -> void:
	var shadows: Array = []
	for drawn: MeshInstance3D in _level.get_node("HarbourShore/Pines").find_children(
		"*", "MeshInstance3D", true, false
	):
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			shadows.append([drawn, &"visible", false])
		else:
			shadows.append([drawn, &"cast_shadow", GeometryInstance3D.SHADOW_CASTING_SETTING_OFF])
	_say(PINE_SHADOWS, shadows)
	var leaves := load(TideCorner.MATERIALS % PINE_MATERIAL) as ShaderMaterial
	_say(SOFT_PINES, [[leaves, &"shader", load(LOW_LEAVES)]])
	# The pines as they were, to read the saving and compare the two pictures.
	var before := Shader.new()
	before.code = leaves.shader.code.replace("depth_draw_opaque", "depth_draw_always")
	if before.code == leaves.shader.code:
		_fail("il materiale dei pini non è quello che la prova si aspetta")
	_say(OVERDRAWN_PINES, [[leaves, &"shader", before]])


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
	_found["occlusori"] = _made
	_found["immagini"] = _seen
	Engine.time_scale = pace
	get_tree().paused = false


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
