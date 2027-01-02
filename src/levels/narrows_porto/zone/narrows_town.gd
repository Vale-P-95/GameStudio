## The harbour with its three missing places and, beyond the salt pans, the little town of the
## Levante as a greybox to walk in: the bridge and the ford, the fishermen's quay, the market
## (step 1 of D-142), the forge, smokehouse, coopers, herbalist and wash house (step 2), with the
## volumes of the next steps around them. The scene of the three places is next door, untouched.
## The town itself comes and goes by LevanteTown.
## U moves the sea to the next height of HarbourTide: with the high water the ford is shut.
class_name NarrowsTown
extends NarrowsWider

const TOWN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"

## The tide of the start, one of HarbourTide.levels.
@export var water := "oggi"

@onready var town: LevanteTown = $LevanteTown


func _ready() -> void:
	town.paint = _town_surface
	super()
	set_tide(water)
	if player != null:
		town.walker = player


## The ways, places and joints of the town: its pieces stay in their file until she gets near.
func _extend() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TOWN))
	_join(plan)
	data["guado"] = plan["guado"]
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


func _town_surface(tint: Color) -> ShaderMaterial:
	var surface := ShaderMaterial.new()
	surface.shader = SURFACE
	surface.set_shader_parameter(&"tint", tint)
	_sea.tell(surface)
	return surface
