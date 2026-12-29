## Three questions on the harbour, each a run of its own, from the places of harbour_cost:
##   ombre       who pays for the shadows of the sun: each thing in turn throws none
##   interventi  leaves cut on their shape, small plants out of the shadow of the open sky
##   fsr         the picture drawn smaller and rebuilt by FSR 2, at several fixed sizes
##
##   godot --path . --disable-vsync res://tools/godot/harbour_options.tscn -- <folder> <WxH>
##   punti=costi.json <question> [immagini] [senza_vento]
## With `immagini` it also writes the picture of each change beside the one without it, of the very
## same instant, and counts the points that differ; "controllo" is how many differ by themselves.
## With `senza_vento` the pictures are taken with no wind: a cut leaf bends at more corners than a
## whole one, and only in still air must the two be the same point by point.
## Everything else is as in harbour_trials.
extends "res://tools/godot/harbour_trials.gd"

const LeafTrim := preload("res://tools/godot/leaf_trim.gd")
## A layer nobody uses: what is on it alone throws no shadow from the open sky.
const SMALL_LAYER := 1 << 14
## Plants lower than this (m) are small.
const LOW := 0.7
## The game as it is is measured again every so many voices of the shadows.
const AGAIN := 6
const NAMES := {
	"Player": "Wren",
	"Loggia": "loggia del pesce",
	"Porta": "porta del porto",
	"Scala": "scala della porta",
	"Rimessa": "rimessa delle barche",
	"Case": "case della terrazza",
	"Torre": "torre",
	"Gru": "gru",
	"Riva": "scala e scivolo",
	"HarbourShore/Rocks": "rocce della rupe",
	"HarbourShore/Boulders": "massi della riva",
	"HarbourShore/Plants": "piante basse",
	"HarbourShore/Pines": "pini",
	"HarbourShore/TideCorner": "angolo delle pozze",
}

var _question := ""
var _with_pictures := false


## Things that throw a shadow, all together: `off` takes it away from them and gives it back as it
## was at that moment, because the rooms change theirs from day to night.
class Casters:
	var things: Array[GeometryInstance3D] = []
	var off := false:
		set(value):
			if value == off:
				return
			off = value
			if value:
				_take()
			else:
				_give_back()
	var _hidden: Array[GeometryInstance3D] = []
	var _stopped: Dictionary[GeometryInstance3D, int] = {}

	func _take() -> void:
		for thing in things:
			var how := thing.cast_shadow
			if how == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
				if thing.visible:
					thing.visible = false
					_hidden.append(thing)
			elif how != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				_stopped[thing] = how
				thing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	func _give_back() -> void:
		for thing in _hidden:
			thing.visible = true
		for thing in _stopped:
			thing.cast_shadow = _stopped[thing] as GeometryInstance3D.ShadowCastingSetting
		_hidden.clear()
		_stopped.clear()


## The edge of the shadows without any softness: what is left is the price of drawing the maps.
class HardEdge:
	var level: Node
	var on := false:
		set(value):
			on = value
			if value:
				RenderingServer.directional_soft_shadow_filter_set_quality(
					RenderingServer.SHADOW_QUALITY_HARD
				)
			else:
				level.call(&"_filter_shadows")


## Plants with their leaves cut on their shape.
class CutLeaves:
	var drawn: Array[MeshInstance3D] = []
	var before: Array[Mesh] = []
	var after: Array[Mesh] = []
	var on := false:
		set(value):
			on = value
			for i in drawn.size():
				drawn[i].mesh = after[i] if value else before[i]


## Plants that throw no shadow from the open sky.
class OutOfSky:
	var plants: Array[MeshInstance3D] = []
	var on := false:
		set(value):
			on = value
			for plant in plants:
				plant.layers = SMALL_LAYER if value else 1


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	for question: String in ["ombre", "interventi", "fsr"]:
		if args.has(question):
			_question = question
	_with_pictures = args.has("immagini")
	super()


func _find_voices() -> void:
	match _question:
		"ombre":
			_find_casters()
		"interventi":
			_find_changes()
		"fsr":
			for title: String in SMALLER:
				_say(
					title,
					[
						[get_viewport(), &"msaa_3d", Viewport.MSAA_DISABLED],
						[get_viewport(), &"scaling_3d_scale", SMALLER[title]],
						[get_viewport(), &"scaling_3d_mode", Viewport.SCALING_3D_MODE_FSR2],
					]
				)
		_:
			_fail("quale domanda? ombre, interventi o fsr")


func _find_casters() -> void:
	var all := Casters.new()
	var grey := Casters.new()
	var groups: Dictionary[String, Casters] = {}
	var parts: Array[Node] = _level.get_children()
	var shore := _level.get_node("HarbourShore")
	parts.erase(shore)
	parts.append_array(shore.get_children())
	for part in parts:
		var path := String(_level.get_path_to(part))
		var group := Casters.new()
		var inside: Array[Node] = part.find_children("*", "GeometryInstance3D", true, false)
		inside.append(part)
		for thing in inside:
			if thing is GeometryInstance3D and _throws(thing):
				group.things.append(thing)
		if group.things.is_empty():
			continue
		if part == _level.player:
			path = "Player"
		var title: String = NAMES.get(path, "")
		if title.is_empty() and path.begins_with("Drawn_"):
			_join(grey, group)
		elif title.is_empty() and part.get_parent() == shore:
			title = "rupe, prati e muro della riva"
		elif title.is_empty():
			title = path
		if not title.is_empty():
			_join(groups.get_or_add(title, Casters.new()), group)
		_join(all, group)
	groups["pezzi grigi"] = grey
	_say("ombre del sole", [[_level.sun, &"shadow_enabled", false]])
	_say("tutte le forme nelle ombre", [[all, &"off", true]])
	var edge := HardEdge.new()
	edge.level = _level
	_say("morbidezza delle ombre", [[edge, &"on", true]])
	for title: String in groups:
		if not groups[title].things.is_empty():
			_say("ombra: " + title, [[groups[title], &"off", true]])
			print("HARBOUR|CASTERS|%s|%d" % [title, groups[title].things.size()])


static func _throws(thing: GeometryInstance3D) -> bool:
	return thing.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func _join(to: Casters, from: Casters) -> void:
	to.things.append_array(from.things)


func _find_changes() -> void:
	var low := _cut_leaves([_level.get_node("HarbourShore/Plants")])
	var tall := _cut_leaves([_level.get_node("HarbourShore/Pines")])
	var share := 100.0 * LeafTrim.kept / maxf(LeafTrim.whole, 0.001)
	print("HARBOUR|TRIM|%d triangoli|%.1f%% della superficie" % [LeafTrim.cut, share])
	_found["foglie"] = {"triangoli": LeafTrim.cut, "superficie_tenuta_pct": share}
	if LeafTrim.cut == 0:
		_fail("nessuna foglia ritagliata")
	_say("foglie ritagliate, piante basse", [[low, &"on", true]])
	_say("foglie ritagliate, pini", [[tall, &"on", true]])
	_say("foglie ritagliate, tutte", [[low, &"on", true], [tall, &"on", true]])
	var small := OutOfSky.new()
	var every := OutOfSky.new()
	for plant: MeshInstance3D in _level.get_node("HarbourShore/Plants").get_children():
		every.plants.append(plant)
		if plant.mesh.get_aabb().size.y * plant.transform.basis.get_scale().y < LOW:
			small.plants.append(plant)
	print("HARBOUR|SMALL|%d di %d" % [small.plants.size(), every.plants.size()])
	var open_sky := _level.get_node("OpenSky") as Light3D
	open_sky.shadow_caster_mask &= ~SMALL_LAYER
	_say("piante sotto 0,7 m fuori dall'ombra del cielo", [[small, &"on", true]])
	_say("tutte le piante basse fuori dall'ombra del cielo", [[every, &"on", true]])


func _cut_leaves(holders: Array[Node]) -> CutLeaves:
	var leaves := CutLeaves.new()
	var made: Dictionary[Mesh, Mesh] = {}
	for holder in holders:
		for plant: MeshInstance3D in holder.get_children():
			if not made.has(plant.mesh):
				made[plant.mesh] = LeafTrim.trim(plant.mesh)
			if made[plant.mesh] != plant.mesh:
				leaves.drawn.append(plant)
				leaves.before.append(plant.mesh)
				leaves.after.append(made[plant.mesh])
	return leaves


## The places are those of the earlier run, and no others.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots


## With few voices the game as it is stands before each; with many, every AGAIN.
func _round(light: String, spot: Vector4) -> void:
	if _question != "ombre":
		await super(light, spot)
		return
	if not _sees_wren():
		_fail("Wren non è nell'immagine in %s" % spot_name(spot))
	var done := 0
	for title in _voices:
		if done % AGAIN == 0:
			await _measure(light, spot, WHOLE)
		done += 1
		await _without(light, spot, title)
	await _measure(light, spot, WHOLE)


func _compare(light: String, spot: Vector4) -> void:
	if not _with_pictures:
		return
	if OS.get_cmdline_user_args().has("senza_vento"):
		# WindField, which would put it back, stands still while the pictures are taken.
		get_tree().paused = true
		RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(1.0, 0.0, 0.0, 0.0))
	await super(light, spot)


## Nothing to walk for: how much it flickers is not asked here.
func _walk(_name_of: String) -> void:
	pass
