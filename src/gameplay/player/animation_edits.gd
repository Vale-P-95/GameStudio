## Edits of animation clips, libraries and blend trees for PlayerAnimator. All static.
extends RefCounted

## Its last pose is 9 cm higher than the first: Wren dropped by as much at every turn.
const OPEN_LOOP := &"Climb"
## Both hands on a crank, two turns to a loop, the feet still. Taken from the work clips of the
## villagers by tools/godot/estrai_manovella.gd.
const CRANK := preload("res://src/resources/player/turn_crank.res")
const CRANK_TURNS := 2.0


## The `spans` of `source` (start and end in seconds) one after the other,
## resampled at 30 keys per second. Pure, so tests can check it.
static func spliced(source: Animation, spans: Array) -> Animation:
	var result := Animation.new()
	var length := 0.0
	for span: Vector2 in spans:
		length += span.y - span.x
	result.length = length
	var steps := maxi(1, ceili(result.length * 30.0))
	for track in source.get_track_count():
		var type := source.track_get_type(track)
		var types := [
			Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D
		]
		if not type in types:
			continue
		var added := result.add_track(type)
		result.track_set_path(added, source.track_get_path(track))
		for step in steps + 1:
			var time := result.length * step / steps
			var at := _span_time(spans, time)
			match type:
				Animation.TYPE_POSITION_3D:
					var position := source.position_track_interpolate(track, at)
					result.position_track_insert_key(added, time, position)
				Animation.TYPE_ROTATION_3D:
					var rotation := source.rotation_track_interpolate(track, at)
					result.rotation_track_insert_key(added, time, rotation)
				Animation.TYPE_SCALE_3D:
					var scale := source.scale_track_interpolate(track, at)
					result.scale_track_insert_key(added, time, scale)
	return result


## Second of the source clip shown at `time` of the joined spans.
static func _span_time(spans: Array, time: float) -> float:
	var left := time
	for span: Vector2 in spans:
		if left <= span.y - span.x:
			return span.x + left
		left -= span.y - span.x
	return (spans.back() as Vector2).y


## A copy of `source` where the rotation of `bones` goes `factor` times as far
## from the first key. Pure, so tests can check it.
static func amplified(source: Animation, bones: Array[String], factor: float) -> Animation:
	var result := source.duplicate(true) as Animation
	for track in result.get_track_count():
		if result.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var path := result.track_get_path(track)
		if path.get_subname_count() == 0 or not String(path.get_subname(0)) in bones:
			continue
		var start: Quaternion = result.track_get_key_value(track, 0)
		for key in result.track_get_key_count(track):
			var delta: Quaternion = start.inverse() * result.track_get_key_value(track, key)
			if delta.w < 0.0:
				delta = -delta
			var angle := delta.get_angle()
			if angle < 0.001:
				continue
			var pushed := Quaternion(delta.get_axis().normalized(), angle * factor)
			result.track_set_key_value(track, key, (start * pushed).normalized())
	return result


## A clip of the pack named like one of the body's replaces it under the body's
## name (cleaned captures, pole and sling), keeping the body's loop.
static func prefer_cleaned(target: AnimationPlayer, library: StringName) -> void:
	if not target.has_animation_library(&""):
		return
	var pack := target.get_animation_library(library)
	var own := AnimationLibrary.new()
	var body := target.get_animation_library(&"")
	for name in body.get_animation_list():
		var clip := body.get_animation(name)
		if pack.has_animation(name):
			var cleaned := pack.get_animation(name).duplicate() as Animation
			cleaned.loop_mode = clip.loop_mode
			if name == OPEN_LOOP:
				close_loop(cleaned)
			clip = cleaned
		own.add_animation(name, clip)
	target.remove_animation_library(&"")
	target.add_animation_library(&"", own)


## The draw poses blended by the pull, with the legs of the walk over them.
static func archer_blend(
	animation_player: AnimationPlayer, draw_points: Dictionary, leg_bones: Array[String]
) -> AnimationNodeBlendTree:
	var draw := AnimationNodeBlendSpace1D.new()
	draw.min_space = 0.0
	draw.max_space = 1.0
	draw.sync = true
	for clip: StringName in draw_points:
		animation_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		draw.add_blend_point(anim, draw_points[clip])
	var walk := AnimationNodeAnimation.new()
	walk.animation = &"Walk"
	var legs := AnimationNodeBlend2.new()
	legs.filter_enabled = true
	var gait := animation_player.get_animation(&"Walk")
	for track in gait.get_track_count():
		var path := gait.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		if leg_bones.any(func(part: String) -> bool: return bone.contains(part)):
			legs.set_filter_path(path, true)
	var blend := AnimationNodeBlendTree.new()
	blend.add_node(&"draw", draw)
	blend.add_node(&"walk", walk)
	blend.add_node(&"scale", AnimationNodeTimeScale.new())
	blend.add_node(&"legs", legs)
	blend.connect_node(&"scale", 0, &"walk")
	blend.connect_node(&"legs", 0, &"draw")
	blend.connect_node(&"legs", 1, &"scale")
	blend.connect_node(&"output", 0, &"legs")
	return blend


## A synced 1D blend (clip -> position) behind a time scale, as a blend tree
## with "gait" and "scale" nodes.
static func gait_blend(points: Dictionary) -> AnimationNodeBlendTree:
	var blend := AnimationNodeBlendSpace1D.new()
	blend.min_space = 0.0
	blend.max_space = 1.0
	blend.sync = true
	for clip: StringName in points:
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		blend.add_blend_point(anim, points[clip])
	var tree_node := AnimationNodeBlendTree.new()
	tree_node.add_node(&"gait", blend)
	tree_node.add_node(&"scale", AnimationNodeTimeScale.new())
	tree_node.connect_node(&"scale", 0, &"gait")
	tree_node.connect_node(&"output", 0, &"scale")
	return tree_node


## Holds the arm that carries a long weapon near its idle pose over the gaits.
static func add_carry_arm(
	move_tree: AnimationNodeBlendTree, animation_player: AnimationPlayer, leg_bones: Array[String]
) -> void:
	var rest := AnimationNodeAnimation.new()
	rest.animation = &"Idle"
	var carry := AnimationNodeBlend2.new()
	carry.filter_enabled = true
	var idle := animation_player.get_animation(&"Idle")
	for track in idle.get_track_count():
		var path := idle.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		var leg := leg_bones.any(func(part: String) -> bool: return bone.contains(part))
		if bone.ends_with(".R") and not leg:
			carry.set_filter_path(path, true)
	move_tree.add_node(&"rest", rest)
	move_tree.add_node(&"carry", carry)
	move_tree.connect_node(&"carry", 0, &"scale")
	move_tree.connect_node(&"carry", 1, &"rest")
	move_tree.connect_node(&"output", 0, &"carry")


## Makes the last pose of a looping clip equal to its first, spreading the difference over the
## whole clip: otherwise the body jumps once every turn. A closed loop is left as it is.
static func close_loop(clip: Animation) -> void:
	for track in clip.get_track_count():
		var kind := clip.track_get_type(track)
		if kind == Animation.TYPE_POSITION_3D:
			var gap := (
				clip.position_track_interpolate(track, 0.0)
				- clip.position_track_interpolate(track, clip.length)
			)
			for key in clip.track_get_key_count(track):
				var part := clip.track_get_key_time(track, key) / clip.length
				var place: Vector3 = clip.track_get_key_value(track, key)
				clip.track_set_key_value(track, key, place + gap * part)
		elif kind == Animation.TYPE_ROTATION_3D:
			var last := clip.rotation_track_interpolate(track, clip.length)
			var gap := last.inverse() * clip.rotation_track_interpolate(track, 0.0)
			for key in clip.track_get_key_count(track):
				var part := clip.track_get_key_time(track, key) / clip.length
				var turn: Quaternion = clip.track_get_key_value(track, key)
				var closed := turn * Quaternion.IDENTITY.slerp(gap, part)
				clip.track_set_key_value(track, key, closed.normalized())


## The clip of the crank stands where the crank is: `crank_time` goes to its "at" at every tick.
static func crank_tree(target: AnimationPlayer) -> AnimationNodeBlendTree:
	if not target.has_animation_library(&"work"):
		var library := AnimationLibrary.new()
		library.add_animation(&"Turn_Crank", CRANK)
		target.add_animation_library(&"work", library)
	var clip := AnimationNodeAnimation.new()
	clip.animation = &"work/Turn_Crank"
	var turning := AnimationNodeBlendTree.new()
	turning.add_node(&"clip", clip)
	turning.add_node(&"at", AnimationNodeTimeSeek.new())
	turning.connect_node(&"at", 0, &"clip")
	turning.connect_node(&"output", 0, &"at")
	return turning


## Second of the clip with the crank at `angle` (rad).
static func crank_time(angle: float) -> float:
	return fposmod(angle / TAU, CRANK_TURNS) / CRANK_TURNS * CRANK.length
