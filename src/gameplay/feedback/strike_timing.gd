## When a swing clip strikes: the moment its hand moves fastest, read from the
## clip's tracks. Sounds timed on it follow new animations by themselves.
class_name StrikeTiming
extends RefCounted

const SAMPLES := 40


## Fraction (0..1) of `animation` where one of `bones` moves fastest, or -1
## when the clip does not move them.
static func strike_fraction(
	animation: Animation, skeleton: Skeleton3D, bones: Array[String]
) -> float:
	var tracks := {}
	for track in animation.get_track_count():
		var path := animation.track_get_path(track)
		if path.get_subname_count() == 0:
			continue
		var bone := skeleton.find_bone(path.get_subname(0))
		if bone >= 0:
			tracks["%d/%d" % [bone, animation.track_get_type(track)]] = track
	var wanted := PackedInt32Array()
	for name in bones:
		var bone := skeleton.find_bone(name)
		if bone >= 0:
			wanted.append(bone)
	if tracks.is_empty() or wanted.is_empty():
		return -1.0
	var best := 0.0
	var at := -1.0
	var last: Array[Vector3] = []
	for step in SAMPLES + 1:
		var time := animation.length * step / SAMPLES
		for i in wanted.size():
			var here := _origin(animation, skeleton, tracks, wanted[i], time)
			if step == 0:
				last.append(here)
				continue
			var moved := here.distance_to(last[i])
			if moved > best:
				best = moved
				at = (step - 0.5) / SAMPLES
			last[i] = here
	return at


static func _origin(
	animation: Animation, skeleton: Skeleton3D, tracks: Dictionary, bone: int, time: float
) -> Vector3:
	var pose := Transform3D.IDENTITY
	while bone >= 0:
		var rest := skeleton.get_bone_rest(bone)
		var position := rest.origin
		var rotation := rest.basis.get_rotation_quaternion()
		var key := "%d/%d" % [bone, Animation.TYPE_POSITION_3D]
		if tracks.has(key):
			position = animation.position_track_interpolate(tracks[key], time)
		key = "%d/%d" % [bone, Animation.TYPE_ROTATION_3D]
		if tracks.has(key):
			rotation = animation.rotation_track_interpolate(tracks[key], time)
		var basis := Basis(rotation).scaled_local(rest.basis.get_scale())
		pose = Transform3D(basis, position) * pose
		bone = skeleton.get_bone_parent(bone)
	return pose.origin
