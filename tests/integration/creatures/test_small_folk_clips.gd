extends GdUnitTestSuite
## The clips of leprechauns and fairies against design/art/guida-animazioni.md:
## every clip is there, no bone snaps (crossfades and loop seams included) and
## a yielding creature is told apart from an idle one.

const PATH := "res://assets/art/creatures/%s/%s_rigged.glb"
const LEPRECHAUNS: Array[String] = [
	"leprecauno",
	"leprecauno_panciuto",
	"leprecauno_anziano",
	"leprecauno_fiera",
	"leprecauno_cenciaio",
]
const FAIRIES: Array[String] = [
	"fate", "fata_uomo", "fata_tonda", "fata_uomo_autunno", "fata_tonda_ninfea"
]
const CLIPS: Array[String] = [
	"Idle", "Walk", "Run", "Attack", "Hit", "Yield", "Talk", "Bow", "Point"
]
const LOOPS: Array[String] = ["Idle", "Walk", "Run", "Talk", "Dance", "Hammer"]
## Degrees per tick, same limit as Wren's test. Wings beat faster on purpose.
const MAX_STEP := 100.0
const MAX_WING_STEP := 120.0
const BLEND := 0.2
const TICK := 1.0 / 60.0


func _model(id: String) -> Node3D:
	var model: Node3D = (load(PATH % [id, id]) as PackedScene).instantiate()
	add_child(auto_free(model))
	return model


func _player(model: Node3D) -> AnimationPlayer:
	var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for clip in LOOPS:
		if player.has_animation(clip):
			player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	return player


func _poses(rig: Skeleton3D) -> Array[Quaternion]:
	var result: Array[Quaternion] = []
	for i in rig.get_bone_count():
		result.append(rig.get_bone_global_pose(i).basis.get_rotation_quaternion())
	return result


## Plays every clip after the other with a crossfade, loops more than one turn.
func _assert_smooth(id: String) -> void:
	var model := _model(id)
	var player := _player(model)
	var rig: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	player.play("Idle")
	player.advance(TICK)
	var last := _poses(rig)
	for clip in player.get_animation_list():
		player.play(clip, BLEND)
		var turns := 1.3 if clip in LOOPS else 1.0
		for tick in int(player.get_animation(clip).length * turns / TICK):
			player.advance(TICK)
			var now := _poses(rig)
			for i in now.size():
				var bone := rig.get_bone_name(i)
				var limit := MAX_WING_STEP if bone.begins_with("wing") else MAX_STEP
				var angle := rad_to_deg(last[i].angle_to(now[i]))
				if angle > limit:
					fail("%s, %s: %s turns %.0f degrees at %d" % [id, clip, bone, angle, tick])
					return
			last = now


func test_every_clip_is_there() -> void:
	for id in LEPRECHAUNS + FAIRIES:
		var player := _player(_model(id))
		for clip in CLIPS:
			(
				assert_bool(player.has_animation(clip))
				. override_failure_message("%s has no %s" % [id, clip])
				. is_true()
			)
		assert_bool(player.has_animation("Dance")).is_equal(id in FAIRIES)


func test_leprechaun_bones_do_not_snap() -> void:
	for id in LEPRECHAUNS:
		_assert_smooth(id)


func test_fairy_bones_do_not_snap() -> void:
	for id in FAIRIES:
		_assert_smooth(id)


func test_yield_is_not_mistaken_for_idle() -> void:
	for id in LEPRECHAUNS + FAIRIES:
		var model := _model(id)
		var player := _player(model)
		var rig: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		player.play("Idle")
		player.advance(TICK)
		var idle := _poses(rig)
		player.play("Yield")
		player.advance(player.current_animation_length)
		var yielded := _poses(rig)
		var most := 0.0
		for i in idle.size():
			if not rig.get_bone_name(i).begins_with("wing"):
				most = maxf(most, rad_to_deg(idle[i].angle_to(yielded[i])))
		assert_float(most).override_failure_message("%s: %.0f degrees" % [id, most]).is_greater(
			30.0
		)
