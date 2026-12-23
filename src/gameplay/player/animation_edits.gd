## Edits of animation clips and libraries for PlayerAnimator. All static.
extends RefCounted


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
			clip = cleaned
		own.add_animation(name, clip)
	target.remove_animation_library(&"")
	target.add_animation_library(&"", own)
