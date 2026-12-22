## The page writes itself in front of the reader (I-127): text wrapped in
## [pen]...[/pen] appears letter by letter, as if drawn by a nib.
class_name PenEffect
extends RichTextEffect

## Seconds a freshly written line takes to appear.
const LINE_SECONDS := 1.2

var bbcode := "pen"


## How many of `count` letters are on the page after `elapsed` seconds.
static func letters_shown(elapsed: float, count: int) -> int:
	return clampi(int(elapsed / LINE_SECONDS * count), 0, count)


func _process_custom_fx(char_fx: CharFXTransform) -> bool:
	var count := int(char_fx.env.get("n", 1))
	char_fx.visible = char_fx.relative_index < letters_shown(char_fx.elapsed_time, count)
	return true
