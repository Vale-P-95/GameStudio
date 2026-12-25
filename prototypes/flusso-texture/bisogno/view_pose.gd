# PROTOTYPE - NOT FOR PRODUCTION
class_name ViewPose
extends RefCounted
## One place of the camera, and the fewest UV units under a pixel that a surface can show from
## there. It is a lower bound: the card never reads a finer level than the one it leads to.
## Not thread-safe: measure() leaves its answer in `plain` and `sharp`. One object per thread.
##
## Example:
##   var pose := ViewPose.of_camera(camera, 1440.0, 8.0)
##   if pose.measure(MeshClusters.of(mesh, 0), node.global_transform, false):
##       level = NeededLevel.raw_level(texture_side * pose.plain)

## Beyond this many radii the whole surface stands for its groups: they would gain little.
const FAR := 10.0

## Answer of measure(): UV units per pixel with a plain filter and with an anisotropic one.
var plain := INF
var sharp := INF
## Groups looked at since the pose was made.
var looked_at := 0

var _view: Transform3D
var _half := Vector2.ONE
var _f := 1.0
var _near := 0.05
var _anisotropy := 1.0
## Any turn up to this angle and any step up to this length: see guard().
var _turn := 0.0
var _step := 0.0
var _corner := 1.0
var _flat := false


## `f`: NeededLevel.pixels_per_metre(). `half`: tangents of half the horizontal and vertical fov.
static func make(
	where: Transform3D, half: Vector2, f: float, near: float, anisotropy: float
) -> ViewPose:
	var pose := ViewPose.new()
	pose._view = where.orthonormalized().affine_inverse()
	pose._half = half
	pose._f = f
	pose._near = near
	pose._anisotropy = anisotropy
	pose._corner = 1.0 / sqrt(1.0 + half.length_squared())
	return pose


## The camera as it is, with its h_offset and v_offset, or its eye moved to `where`. `height`: pixels of the 3D picture. An orthogonal
## camera is not covered: every surface then asks for level 0.
static func of_camera(
	camera: Camera3D, height: float, anisotropy: float, where := Transform3D()
) -> ViewPose:
	var lens := camera.get_camera_projection()
	var place := camera.get_camera_transform() if where == Transform3D() else where
	var half := Vector2(1.0 / lens.x.x, 1.0 / lens.y.y)
	var pose := make(place, half, height * 0.5 * lens.y.y, camera.near, anisotropy)
	pose._flat = camera.projection != Camera3D.PROJECTION_PERSPECTIVE
	return pose


## The same place, but valid for every turn up to `turn` radians about any axis and every move
## up to `step` metres in any direction. Coarser knowledge, so it asks for finer levels.
func guard(turn: float, step: float) -> ViewPose:
	var wide := make(_view.affine_inverse(), _half, _f, _near, _anisotropy)
	wide._turn = turn
	wide._step = step
	wide._flat = _flat
	return wide


func position() -> Vector3:
	return _view.affine_inverse().origin


## Metres of movement that the pose already covers.
func reach() -> float:
	return _step


## Bound over a surface placed at `place`. False when nothing of it can be in the picture.
## `whole_only` uses the box of the surface and no normals. `grow`: metres added to the boxes.
## `keep_density`: the texture is laid in world metres, so the scale of `place` does not count.
func measure(
	clusters: MeshClusters,
	place: Transform3D,
	both_sides: bool,
	whole_only := false,
	grow := 0.0,
	keep_density := false
) -> bool:
	plain = INF
	sharp = INF
	if not place.is_finite():
		return false  # broken transform: the engine cannot draw it either
	var shape := place.basis
	var stretch := NeededLevel.largest_scale(shape)
	if stretch < NeededLevel.TINY:
		return false
	if _flat:
		plain = 0.0
		sharp = 0.0
		return true
	var to_camera := _view * place
	var centre := to_camera * clusters.centres[0]
	var axes := to_camera.basis
	var shortest := minf(axes.x.length(), minf(axes.y.length(), axes.z.length()))
	if shortest < NeededLevel.TINY:
		return false
	# Ball around the surface: the quick test that drops most objects.
	var around := (clusters.halves[0].length() + grow * 1.733 / shortest) * stretch
	if _outside(centre, around):
		return false
	var x := axes.x
	var y := axes.y
	var z := axes.z
	# Normals of the faces of the box (its axes, unless the transform is skewed).
	var yz := y.cross(z)
	var zx := z.cross(x)
	var xy := x.cross(y)
	var volume := absf(x.dot(yz))
	if volume < 1e-18:
		plain = 0.0
		sharp = 0.0
		return true
	var side_x := yz.normalized()
	var side_y := zx.normalized()
	var side_z := xy.normalized()
	# Half thickness of the box along each of them, for one unit of the mesh.
	var thick := Vector3(volume / yz.length(), volume / zx.length(), volume / xy.length())
	var skewed := absf(x.dot(y)) + absf(y.dot(z)) + absf(z.dot(x)) > 1e-4 * stretch * stretch
	var even := not skewed and shortest > stretch * 0.999
	var mirrored := -1.0 if x.dot(yz) < 0.0 else 1.0
	# An uneven scale opens a cone of normals: its sine grows at most by (product of the two
	# largest stretches) / (the smallest * the stretch of its own axis).
	var opening := 0.0
	if not even:
		var a := yz.length()
		var b := zx.length()
		var c := xy.length()
		if skewed:
			# Two largest <= half of the squares; smallest = determinant / two largest.
			var pair := (a * a + b * b + c * c) * 0.5
			opening = pair * pair / (volume * volume)
		else:
			var least := minf(a, minf(b, c))
			opening = a * b * c / (least * least)
	var spacing := 1.0 if keep_density else stretch
	var last := 1
	if not whole_only and clusters.count() > 2:
		if centre.length() - _step < around * FAR:
			last = clusters.count()
	for i in range(0 if last == 1 else 1, last):
		looked_at += 1
		var middle := to_camera * clusters.centres[i]
		var half := clusters.halves[i] + Vector3.ONE * (grow / shortest)
		var place_x := side_x.dot(middle)
		var place_y := side_y.dot(middle)
		var place_z := side_z.dot(middle)
		var gap := Vector3(
			absf(place_x) - half.x * thick.x,
			absf(place_y) - half.y * thick.y,
			absf(place_z) - half.z * thick.z
		)
		var open := gap.max(Vector3.ZERO)
		# Distance to the box: exact without skew, otherwise the farthest of its three slabs.
		var nearest := open[open.max_axis_index()] if skewed else open.length()
		var away := middle.length()
		var radius := (
			(half.x * x.length() + half.y * y.length() + half.z * z.length())
			if skewed
			else Vector3(half.x * x.length(), half.y * y.length(), half.z * z.length()).length()
		)
		var least_depth := _near
		var short := 0.0
		if _turn > 0.0 or _step > 0.0:
			var reach := radius + _step
			if away > reach:
				var off := acos(clampf(-middle.z / away, -1.0, 1.0)) - asin(reach / away)
				if off > acos(_corner) + _turn:
					continue
			nearest = maxf(nearest - _step, _near)
			least_depth = maxf(nearest * _corner, _near)
			short = maxf(nearest * _corner * _corner, _near * _corner)
		else:
			var spread_x := absf(x.x) * half.x + absf(y.x) * half.y + absf(z.x) * half.z
			var spread_y := absf(x.y) * half.x + absf(y.y) * half.y + absf(z.y) * half.z
			var spread_z := absf(x.z) * half.x + absf(y.z) * half.y + absf(z.z) * half.z
			if spread_z - middle.z < _near:
				continue
			least_depth = maxf(_near, -middle.z - spread_z)
			if gap.x > 0.0:
				least_depth = maxf(least_depth, _depth_before(side_x, place_x, gap.x))
			if gap.y > 0.0:
				least_depth = maxf(least_depth, _depth_before(side_y, place_y, gap.y))
			if gap.z > 0.0:
				least_depth = maxf(least_depth, _depth_before(side_z, place_z, gap.z))
			# Outside one of the four sides of the picture: not seen. Each side is a plane through
			# the camera, and the box reaches at most this far towards it.
			if (
				least_depth == INF
				or absf(middle.x) + middle.z * _half.x > _towards(x, y, z, half, middle.x, true)
				or absf(middle.y) + middle.z * _half.y > _towards(x, y, z, half, middle.y, false)
			):
				continue
			# How far from the centre of the screen the group can get.
			var edge_x := minf(_half.x, (absf(middle.x) + spread_x) / least_depth)
			var edge_y := minf(_half.y, (absf(middle.y) + spread_y) / least_depth)
			var cosine_squared := 1.0 / (1.0 + edge_x * edge_x + edge_y * edge_y)
			short = maxf(least_depth * sqrt(cosine_squared), nearest * cosine_squared)
			least_depth = maxf(least_depth, nearest * sqrt(cosine_squared))
		var long := maxf(least_depth, short)
		if not whole_only and _step == 0.0 and away > radius:
			var facing := _most_facing(clusters, i, middle / away, radius / away, yz, zx, xy,
				mirrored, opening, both_sides)
			if facing < 0.0:
				continue
			long = maxf(long, short / maxf(facing, 0.001))
		var s1 := clusters.dense[i] / spacing
		var s2 := clusters.sparse[i] / spacing
		var major := sqrt((s1 * s1 * short * short + s2 * s2 * long * long) * 0.5) / _f
		plain = minf(plain, major)
		sharp = minf(sharp, maxf(s2 * short / _f, major / _anisotropy))
	return plain < INF


## True when a ball is out of the picture, or out of every picture that a guard allows.
func _outside(centre: Vector3, radius: float) -> bool:
	if _turn > 0.0 or _step > 0.0:
		return false
	if centre.z - radius > -_near:
		return true
	return (
		absf(centre.x) + centre.z * _half.x > radius * sqrt(1.0 + _half.x * _half.x)
		or absf(centre.y) + centre.z * _half.y > radius * sqrt(1.0 + _half.y * _half.y)
	)


## How far the box goes from its centre towards the outside of the side of the picture where
## that centre is (right or left when `level`, else top or bottom).
func _towards(
	x: Vector3, y: Vector3, z: Vector3, half: Vector3, at: float, level: bool
) -> float:
	var way := -1.0 if at < 0.0 else 1.0
	if level:
		return (
			absf(way * x.x + x.z * _half.x) * half.x
			+ absf(way * y.x + y.z * _half.x) * half.y
			+ absf(way * z.x + z.z * _half.x) * half.z
		)
	return (
		absf(way * x.y + x.z * _half.y) * half.x
		+ absf(way * y.y + y.z * _half.y) * half.y
		+ absf(way * z.y + z.z * _half.y) * half.z
	)


## Least depth at which a ray of the picture can meet a face `gap` metres away. Every ray goes
## towards it by at most `speed` per metre of depth. INF when none goes towards it.
func _depth_before(side: Vector3, place: float, gap: float) -> float:
	var ahead := side.z if place > 0.0 else -side.z
	var speed := absf(side.x) * _half.x + absf(side.y) * _half.y - ahead
	return gap / speed if speed > 0.0 else INF


## Largest cosine between the surface and the ray, 1 = face on. -1 when only its back is seen.
func _most_facing(
	clusters: MeshClusters,
	i: int,
	towards: Vector3,
	sine_of_size: float,
	yz: Vector3,
	zx: Vector3,
	xy: Vector3,
	mirrored: float,
	opening: float,
	both_sides: bool
) -> float:
	var cone := clusters.cones[i]
	if cone >= 1.0:
		return 1.0
	var axis := clusters.normals[i]
	var turned := yz * axis.x + zx * axis.y + xy * axis.z
	var length := turned.length()
	if opening > 0.0:
		cone *= opening / length
		if cone >= 1.0:
			return 1.0
	var facing := -mirrored * turned.dot(towards) / length
	var slack := asin(cone) + asin(minf(sine_of_size, 1.0))
	var angle := acos(clampf(facing, -1.0, 1.0))
	if not both_sides and angle - slack > PI * 0.5:
		return -1.0
	return cos(maxf(0.0, minf(angle, PI - angle) - slack))
