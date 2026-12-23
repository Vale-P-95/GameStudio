## Where the sasabonsam's blow will land: his shadow on the ground, small and pale while he is
## high, wider and darker as he comes, with a rim of the red ink that says "dodge".
class_name SasabonsamMark
extends Decal

const SIDE := 256
const THICK := 5.0

static var _picture: ImageTexture

## Metres across when the blow lands.
var width := 3.2


func _ready() -> void:
	texture_albedo = _ink()
	top_level = true
	visible = false
	upper_fade = 0.6
	lower_fade = 0.6


## `share` of the time before contact, 0 to 1; anything else hides it.
func show_at(point: Vector3, share: float) -> void:
	visible = share >= 0.0 and share < 1.0
	if not visible:
		return
	var grown := lerpf(0.45, 1.0, smoothstep(0.0, 1.0, share))
	size = Vector3(width * grown, THICK, width * grown)
	modulate.a = lerpf(0.35, 1.0, share)
	global_position = point


## A blot with an uneven edge: dark in the middle, red at the rim.
static func _ink() -> ImageTexture:
	if _picture != null:
		return _picture
	var image := Image.create_empty(SIDE, SIDE, true, Image.FORMAT_RGBA8)
	var middle := Vector2.ONE * SIDE * 0.5
	for y in SIDE:
		for x in SIDE:
			var to := (Vector2(x, y) + Vector2.ONE * 0.5 - middle) / (SIDE * 0.5)
			var turn := to.angle()
			var edge := 0.86 + 0.05 * sin(turn * 5.0 + 1.3) + 0.035 * sin(turn * 11.0 + 0.4)
			var far := to.length() / edge
			var body := 1.0 - smoothstep(0.9, 1.0, far)
			var rim := smoothstep(0.7, 0.86, far)
			var color := Color(0.07, 0.05, 0.05).lerp(Creature.TELEGRAPH_DODGE, rim)
			color.a = body * lerpf(0.82, 1.0, rim)
			image.set_pixel(x, y, color)
	image.generate_mipmaps()
	_picture = ImageTexture.create_from_image(image)
	return _picture
