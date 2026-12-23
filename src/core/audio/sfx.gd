## Numbered takes of a sound (`name_01`, `name_02`, ...), played in turn so the
## same one is not heard twice in a row. A new take only has to be dropped in
## the folder.
class_name Sfx
extends RefCounted


## The takes matching `format` (a path with one %02d), or null if there are none.
static func takes(format: String, random_pitch := 1.03) -> AudioStreamRandomizer:
	var out: AudioStreamRandomizer = null
	var n := 1
	while ResourceLoader.exists(format % n):
		if out == null:
			out = AudioStreamRandomizer.new()
			out.random_pitch = random_pitch
		out.add_stream(-1, load(format % n))
		n += 1
	return out


## Plays one take at `at`, under `parent`, then removes its player.
static func play_at(
	parent: Node, at: Vector3, format: String, unit_size := 8.0
) -> AudioStreamPlayer3D:
	var stream := takes(format)
	if stream == null or parent == null or not parent.is_inside_tree():
		return null
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = &"SFX"
	player.unit_size = unit_size
	player.max_distance = 60.0
	player.finished.connect(player.queue_free)
	player.ready.connect(
		func() -> void:
			player.global_position = at
			player.play()
	)
	# Hits are found during the physics step, when the tree cannot change.
	parent.add_child.call_deferred(player)
	return player
