## Turns the sun without making the edges of its shadows swarm.
##
## The engine lays the texels of a shadow map on a grid that passes through the origin of the
## world. When the light turns, that grid turns around the origin: 300 m away from it, a
## hundredth of a degree slides the grid by several texels, every edge is cut again somewhere
## else and all of them jump together. Here the light turns around the player instead: the grid
## over her moves by whole texels or not at all, and what is left of the motion is the sun's own.
## Only the direction asked for (within `SLACK`) and the roll of the light, which nobody sees, are
## touched.
class_name SteadySun
extends RefCounted

## Reach of the cascades of the sun, as shares of the last one. The texel of the last is then a
## whole multiple of all the others: one step moves the four grids by whole texels.
const REACH: Array[float] = [0.1, 0.2, 0.5, 1.0]
## How far the light may point from the direction asked for before the grid steps (radians).
const SLACK := 0.0002
## Farthest place, in steps along either axis, that is looked at.
const WINDOW := 6
## Turns wider than this are a jump of the clock (rest, story scene): the grid starts afresh.
const JUMP := 0.02
## A step should turn the light by less than this (radians), or the long shadow of something tall is
## seen to hop.
const FINE := 0.0004
## Lengths of a step, in texels of the last cascade. The nearer the origin, the more a whole texel
## turns the light: there a step is a part of one. The grids of the near cascades still move by
## whole texels, and those far away by too little to see under their blur.
const STEPS: Array[float] = [1.0, 0.2, 0.1]
## Beside the origin even the shortest step turns the light by more than this (radians): there the
## sun turns freely, because it slides the grid little by itself.
const COARSE := 0.002
## A roll slides the grid away from the player: how much it weighs against a wrong direction.
const ROLL_WEIGHT := 0.5

## Side of the shadow map of the sun (texels): whoever sets it in the RenderingServer, which cannot
## be asked, writes it here too.
static var map_side := 4096


## The basis of a light that shines from `to_light`, the nearest to `before` whose grid of texels
## (`texel` metres wide) stays put over `spot`, in world coordinates.
static func turned(before: Basis, to_light: Vector3, spot: Vector3, texel: float) -> Basis:
	var aim := to_light.normalized()
	if texel <= 0.0 or before.z.angle_to(aim) > JUMP:
		return Basis.looking_at(-aim, Vector3.UP)
	var far := spot.length()
	var here := Vector2(before.x.dot(spot), before.y.dot(spot))
	var step := _step(texel, minf(here.length(), absf(before.z.dot(spot))))
	if step <= 0.0:
		return _rolled_least(before, aim)
	var axis := spot / far
	var wanted := axis.angle_to(aim)
	var depth_sign := 1.0 if before.z.dot(spot) >= 0.0 else -1.0
	var best := here
	var best_cost := INF
	for i in range(-WINDOW, WINDOW + 1):
		for j in range(-WINDOW, WINDOW + 1):
			var place := here + Vector2(i, j) * step
			var flat := place.length()
			if flat >= far:
				continue
			var wrong := absf(acos(depth_sign * sqrt(1.0 - (flat / far) ** 2)) - wanted)
			if i == 0 and j == 0 and wrong < SLACK:
				return _placed(place, axis, far, aim, depth_sign)
			var roll := absf(here.angle_to(place))
			var cost := wrong + ROLL_WEIGHT * roll
			if cost < best_cost:
				best_cost = cost
				best = place
	return _placed(best, axis, far, aim, depth_sign)


## Length of a step (m) for a player whose lever on the light is `lever` metres: the longest that is
## too fine to see, else the shortest; 0 when even that is too coarse.
static func _step(texel: float, lever: float) -> float:
	for share in STEPS:
		if texel * share <= lever * FINE:
			return texel * share
	var shortest: float = texel * STEPS[-1]
	return shortest if shortest <= lever * COARSE else 0.0


## The light turned about the line to the player until it is nearest to `aim`, with the player
## at `place` on the grid.
static func _placed(place: Vector2, axis: Vector3, far: float, aim: Vector3, side: float) -> Basis:
	var flat := place.length()
	var deep := side * sqrt(maxf(1.0 - (flat / far) ** 2, 0.0))
	var away := (aim - axis * axis.dot(aim)).normalized()
	var z := (axis * deep + away * (flat / far)).normalized()
	var outward := (axis - z * deep).normalized()
	var across := z.cross(outward)
	var share := place / flat
	return Basis(outward * share.x - across * share.y, outward * share.y + across * share.x, z)


## `before` tilted onto `aim` without rolling it.
static func _rolled_least(before: Basis, aim: Vector3) -> Basis:
	var x := (before.x - aim * before.x.dot(aim)).normalized()
	return Basis(x, aim.cross(x), aim)


## Tangent of half the angle between two opposite corners of what `camera` shows.
static func spread_of(camera: Camera3D) -> float:
	var size := camera.get_viewport().get_visible_rect().size
	var aspect := size.x / maxf(size.y, 1.0)
	if camera.keep_aspect == Camera3D.KEEP_WIDTH:
		aspect = 1.0 / aspect
	return tan(deg_to_rad(camera.fov) * 0.5) * Vector2(aspect, 1.0).length()


## Shares of the reach of the shadows where the first three cascades end, so that their radii (and
## so their texels) are in the proportions of `REACH`. `spread` is the tangent of half the angle
## between two opposite corners of the screen.
static func splits(near: float, reach: float, spread: float) -> Array[float]:
	var ends := _ends(near, reach, spread)
	var shares: Array[float] = []
	for end in ends:
		shares.append((end - near) / (reach - near))
	return shares


## Width of a texel of the last cascade (m), in a map `side` texels wide that four cascades share.
static func texel_width(near: float, reach: float, spread: float, side: int = map_side) -> float:
	return 2.0 * _radius(_ends(near, reach, spread)[2], reach, spread) / (side * 0.5 - 2.0)


## Distances where the first three cascades end (m).
static func _ends(near: float, reach: float, spread: float) -> Array[float]:
	var ends: Array[float] = [near, near, reach * REACH[2]]
	# The last radius depends on where the third cascade ends, and the other way round.
	for round_trip in 16:
		var last := _radius(ends[2], reach, spread)
		var begin := near
		for i in 3:
			begin = _end(begin, last * REACH[i], spread)
			ends[i] = begin
	return ends


## Radius of the sphere the engine draws around the piece of view between two distances.
static func _radius(begin: float, end: float, spread: float) -> float:
	return Vector2(end * spread, (end - begin) * 0.5).length()


## Where the piece of view that starts at `begin` ends, for a sphere of this radius.
static func _end(begin: float, radius: float, spread: float) -> float:
	var a := spread * spread + 0.25
	var c := 0.25 * begin * begin - radius * radius
	return (0.5 * begin + sqrt(maxf(0.25 * begin * begin - 4.0 * a * c, 0.0))) / (2.0 * a)
