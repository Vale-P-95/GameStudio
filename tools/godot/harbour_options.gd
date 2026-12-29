## Two questions on the harbour, each a run of its own, from the places of harbour_cost:
##   ombre       who pays for the shadows of the sun: each thing in turn throws none
##   fsr         the picture drawn smaller and rebuilt by FSR 2, at several fixed sizes
##
##   godot --path . --disable-vsync res://tools/godot/harbour_options.tscn -- <folder> <WxH>
##   punti=costi.json <question> [immagini]
## With `immagini` it also writes the picture of each change beside the one without it, of the very
## same instant, and counts the points that differ; "controllo" is how many differ by themselves.
## Everything else is as in harbour_trials.
extends "res://tools/godot/harbour_trials.gd"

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


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	for question: String in ["ombre", "fsr"]:
		if args.has(question):
			_question = question
	_with_pictures = args.has("immagini")
	super()


func _find_voices() -> void:
	match _question:
		"ombre":
			_find_casters()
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
			_fail("quale domanda? ombre o fsr")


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
	if _with_pictures:
		await super(light, spot)


## Nothing to walk for: how much it flickers is not asked here.
func _walk(_name_of: String) -> void:
	pass
