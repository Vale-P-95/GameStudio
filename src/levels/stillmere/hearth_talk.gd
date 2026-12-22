## Opens a conversation of The Landing (common table, cobbler) on the painted
## dialogue sheet, with the world waiting until it ends.
class_name HearthTalk
extends RefCounted

const SCRIPT_PATH := "res://src/levels/stillmere/dialogue/stillmere_hearth.dialogue"


## Starts `cue` under `host`; `states` are what the script may call.
static func open(host: Node, cue: String, states: Array = []) -> DialogueBalloon:
	var tree := host.get_tree()
	var was_paused := tree.paused
	tree.paused = true
	var balloon := DialogueBalloon.open(host, load(SCRIPT_PATH), cue, states)
	balloon.process_mode = Node.PROCESS_MODE_ALWAYS
	balloon.finished.connect(func() -> void: tree.paused = was_paused)
	return balloon
