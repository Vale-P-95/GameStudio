## The depth of a picture on the processor, with coarser copies that keep the farthest value:
## enough to tell whether a box is wholly behind what is already drawn.
extends RefCounted

## Engine depth runs from 1 (near) to 0 (far): farther is smaller.
var _mips: Array[PackedFloat32Array] = []
var _sizes: Array[Vector2i] = []


func _init(values: PackedFloat32Array, size: Vector2i) -> void:
	_mips.append(values)
	_sizes.append(size)
	while size.x > 1 or size.y > 1:
		var finer := _mips[-1]
		var half := Vector2i(maxi(1, ceili(size.x / 2.0)), maxi(1, ceili(size.y / 2.0)))
		var coarse := PackedFloat32Array()
		coarse.resize(half.x * half.y)
		for y in half.y:
			var top := mini(y * 2, size.y - 1) * size.x
			var low := mini(y * 2 + 1, size.y - 1) * size.x
			for x in half.x:
				var left := mini(x * 2, size.x - 1)
				var right := mini(x * 2 + 1, size.x - 1)
				coarse[y * half.x + x] = minf(
					minf(finer[top + left], finer[top + right]),
					minf(finer[low + left], finer[low + right])
				)
		_mips.append(coarse)
		_sizes.append(half)
		size = half


## True when every part of `box` is behind the picture. A box that touches the eye never is.
func hides(box: AABB, view: Transform3D, projection: Projection) -> bool:
	var low := Vector2.ONE * 2.0
	var high := Vector2.ONE * -2.0
	var nearest := 0.0
	for i in 8:
		var point := view * box.get_endpoint(i)
		var clip := projection * Vector4(point.x, point.y, point.z, 1.0)
		if clip.w <= 0.05:
			return false
		var flat := Vector2(clip.x, -clip.y) / clip.w * 0.5 + Vector2.ONE * 0.5
		low = low.min(flat)
		high = high.max(flat)
		# get_camera_projection gives -1 near, 1 far; the depth buffer 1 near, 0 far.
		nearest = maxf(nearest, 0.5 - 0.5 * clip.z / clip.w)
	low = low.clamp(Vector2.ZERO, Vector2.ONE)
	high = high.clamp(Vector2.ZERO, Vector2.ONE)
	var full := Vector2(_sizes[0])
	var span := (high - low) * full
	var level := clampi(ceili(log(maxf(maxf(span.x, span.y), 1.0)) / log(2.0)), 0, _mips.size() - 1)
	var size := _sizes[level]
	var step := float(1 << level)
	var from := Vector2i(low * full / step).min(size - Vector2i.ONE)
	var to := Vector2i(high * full / step).min(size - Vector2i.ONE)
	for y in range(from.y, to.y + 1):
		for x in range(from.x, to.x + 1):
			if nearest >= _mips[level][y * size.x + x]:
				return false
	return true
