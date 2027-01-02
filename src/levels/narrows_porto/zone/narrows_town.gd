## The harbour with its three missing places and, beyond the salt pans, the little town of the
## Levante as a greybox to walk in: the bridge and the ford, the fishermen's quay, the market
## (step 1 of D-142), with the volumes of the next steps around them. The scene of the three
## places is next door, untouched. The town itself comes and goes by LevanteTown.
## Y moves the sea to the next height of HarbourTide: with the high water the ford is shut.
class_name NarrowsTown
extends NarrowsWider

const TOWN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"
const SEA_LEVEL := &"sea_level"

## The tide of the start, one of HarbourTide.levels.
@export var tide := "oggi"

@onready var town: LevanteTown = $LevanteTown


func _ready() -> void:
	town.paint = _town_surface
	super()
	set_tide(tide)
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
	if key.physical_keycode == KEY_Y:
		var names := HarbourTide.levels.keys()
		set_tide(names[(names.find(tide) + 1) % names.size()])
		_say_view()
		_words.text += "\nMarea: %s, %+.2f m   Y cambia marea" % [tide, _sea.level]


## Moves the still sea to a height of HarbourTide, for her and for all that knows where it is. The
## waves keep the ways worked out for the sea of today.
func set_tide(height: String) -> void:
	tide = height
	var level := HarbourTide.levels[height]
	data["mare"] = level
	_sea.level = level
	_sea.water.position.y = level
	var told: Dictionary[ShaderMaterial, bool] = {}
	for drawn: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		for paint: Material in [drawn.material_override, drawn.material_overlay]:
			var known := paint as ShaderMaterial
			if known == null or told.has(known):
				continue
			told[known] = true
			if known.get_shader_parameter(SEA_LEVEL) != null:
				known.set_shader_parameter(SEA_LEVEL, level)


func _town_surface(tint: Color) -> ShaderMaterial:
	var surface := ShaderMaterial.new()
	surface.shader = SURFACE
	surface.set_shader_parameter(&"tint", tint)
	_sea.tell(surface)
	return surface
