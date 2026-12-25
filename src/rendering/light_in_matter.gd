## Switch of the light that travels inside leaves and grass (docs/TECNICHE.md, "Luce che attraversa
## i materiali"). Off by default and at no cost: a land that is built while it is off loads today's
## shaders and nothing else. It is read when the materials are built: set it before loading a land.
class_name LightInMatter
extends RefCounted

## Argument after `--` on the command line that turns it on, for shots and measures.
const ARGUMENT := "light-in-matter"

static var _set := false
static var _on := false


static func is_on() -> bool:
	if not _set:
		use(ARGUMENT in OS.get_cmdline_user_args())
	return _on


static func use(on: bool) -> void:
	_on = on
	_set = true
