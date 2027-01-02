## The harbour with its three missing places and, beyond the salt pans, the little town of the
## Levante as a greybox to walk in: the bridge and the ford, the fishermen's quay, the market
## (step 1 of D-142), the forge, smokehouse, coopers, herbalist and wash house (step 2), the
## customs house with its sewer and sea cave, and the giants' stair (step 3), the yard of the
## guards, the house of the tide and the high gate (step 4). The scene of the three places is next
## door, untouched.
## The town itself comes and goes by LevanteTown.
## U moves the sea to the next height of HarbourTide: with the high water the ford is shut.
class_name NarrowsTown
extends NarrowsWider

const TOWN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"

## The tide of the start, one of HarbourTide.levels.
@export var water := "oggi"

## What of the town floats: there only while all of it is.
var rafts: Array[TideRaft] = []
## The rest of it that moves, there as long as the rafts.
var posts: Array[StrawPost] = []
var tide_signs: TideSigns
var high_gate: ZoneGate

## Once cleared from inside, the high gate stays open when the town goes and comes back.
var _gate_is_open := false

@onready var town: LevanteTown = $LevanteTown


func _ready() -> void:
	town.paint = _town_surface
	town.changed.connect(_launch)
	super()
	set_tide(water)
	if player != null:
		town.walker = player


## The ways, places and joints of the town: its pieces stay in their file until she gets near.
func _extend() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TOWN))
	_join(plan)
	data["guado"] = plan["guado"]
	for part: String in ["zattere", "bersagli", "porta_alta", "segni_della_marea"]:
		data[part] = plan[part]
	town.raise_skyline(plan[LevanteTown.PIECES])


## The town is there before she is put in it.
func go_to(place: String) -> void:
	town.bring(town.wanted_at(point_of(data["luoghi"][place]["punto"])))
	super(place)


func _unhandled_input(event: InputEvent) -> void:
	super(event)
	var key := event as InputEventKey
	if player == null or key == null or not key.pressed or key.echo:
		return
	if key.physical_keycode == KEY_U:
		var names := HarbourTide.levels.keys()
		set_tide(names[(names.find(water) + 1) % names.size()])
		_say_view()
		_words.text += "\nMarea: %s, %+.2f m   U cambia marea" % [water, _sea.level]


## The light brings its own water only while the tide is on: otherwise the sea stays where it was.
func show_light(preset: String) -> void:
	super(preset)
	if tide != null and not tide.active:
		set_tide(water)


## Moves the still sea to a height of HarbourTide.
func set_tide(height: String) -> void:
	water = height
	_sea.level = HarbourTide.levels[height]


func _launch(state: LevanteTown.State) -> void:
	for raft in rafts:
		raft.queue_free()
	rafts.clear()
	for post in posts:
		post.queue_free()
	posts.clear()
	if tide_signs != null:
		tide_signs.queue_free()
		high_gate.queue_free()
		tide_signs = null
		high_gate = null
	if state != LevanteTown.State.WHOLE:
		return
	var still_sea := func() -> float: return _sea.level
	for spec: Dictionary in data["zattere"]:
		var raft := TideRaft.new()
		raft.build(spec, _tinted("legno"), still_sea)
		add_child(raft)
		rafts.append(raft)
	for at: Array in data["bersagli"]:
		var post := StrawPost.new()
		post.build(_tinted("legno"), _tinted("vela"))
		post.position = point_of(at)
		add_child(post)
		posts.append(post)
	tide_signs = TideSigns.new()
	tide_signs.build(
		data["segni_della_marea"], {"alga": _tinted("alga"), "corda": _tinted("corda")}, still_sea
	)
	add_child(tide_signs)
	_hang_gate()


func _hang_gate() -> void:
	high_gate = ZoneGate.new()
	high_gate.build(data["porta_alta"], _tinted("legno"))
	add_child(high_gate)
	high_gate.opened.connect(func() -> void: _gate_is_open = true)
	if _gate_is_open:
		high_gate.open()


func _tinted(material: String) -> ShaderMaterial:
	return _town_surface(town.tints[material])


func _town_surface(tint: Color) -> ShaderMaterial:
	var surface := ShaderMaterial.new()
	surface.shader = SURFACE
	surface.set_shader_parameter(&"tint", tint)
	_sea.tell(surface)
	return surface
