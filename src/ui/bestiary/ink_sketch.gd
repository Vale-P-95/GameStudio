## The creature's portrait on its Bestiary page (I-127): a pen drawing that
## draws itself, then takes a watercolour wash, while the words are written.
class_name InkSketch
extends Control

const ART := "res://assets/ui/bestiary/sketch_%s_%s.png"
const SHADER := preload("res://src/ui/bestiary/ink_reveal.gdshader")
## Seconds the whole drawing takes, pen then wash.
const SECONDS := 2.6

var _wash := _layer(true)
var _line := _layer(false)
var _elapsed := SECONDS
var _noise := NoiseTexture2D.new()


func _init() -> void:
	name = "InkSketch"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	var noise := FastNoiseLite.new()
	noise.frequency = 0.02
	_noise.noise = noise
	for layer in [_wash, _line]:
		(layer.material as ShaderMaterial).set_shader_parameter("grain", _noise)
		add_child(layer)


## True if there is a drawing for creature `id`.
static func has_art(id: StringName) -> bool:
	return ResourceLoader.exists(ART % [id, "line"])


## Shows the drawing of `id`; `draw_now` draws it again from a blank page.
func show_creature(id: StringName, draw_now: bool) -> void:
	_line.texture = load(ART % [id, "line"])
	_wash.texture = load(ART % [id, "wash"])
	_elapsed = 0.0 if draw_now else SECONDS
	_apply()


## How much of the drawing is on the page, 0 to 1.
func progress() -> float:
	return clampf(_elapsed / SECONDS, 0.0, 1.0)


func _process(delta: float) -> void:
	if not is_visible_in_tree() or _elapsed >= SECONDS:
		return
	_elapsed += delta
	_apply()


func _apply() -> void:
	(_line.material as ShaderMaterial).set_shader_parameter(
		"progress", clampf(progress() / 0.7, 0.0, 1.0)
	)
	(_wash.material as ShaderMaterial).set_shader_parameter(
		"progress", clampf((progress() - 0.45) / 0.55, 0.0, 1.0)
	)


static func _layer(wash: bool) -> TextureRect:
	var rect := TextureRect.new()
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shaded := ShaderMaterial.new()
	shaded.shader = SHADER
	shaded.set_shader_parameter("bloom", wash)
	rect.material = shaded
	return rect
