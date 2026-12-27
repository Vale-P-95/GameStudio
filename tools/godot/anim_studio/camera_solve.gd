extends RefCounted
## Camera fissa (posizione, imbardata, beccheggio, fov verticale; rollio nullo) che sovrappone
## punti 3D ai loro pixel. Levenberg-Marquardt con pesi robusti; convenzioni di Camera3D.

const FOV_PRIOR := 45.0
const PRIOR_WEIGHT := 0.3  ## pixel per grado: conta solo quando i dati non fissano la focale
const HUBER_PX := 8.0


static func basis_of(yaw: float, pitch: float) -> Basis:
	return Basis.from_euler(Vector3(pitch, yaw, 0.0), EULER_ORDER_YXZ)


## Parametri: [x, y, z, imbardata, beccheggio (rad), fov verticale (gradi)].
static func project(p: PackedFloat64Array, points: PackedVector3Array, size: Vector2) -> PackedVector2Array:
	var inv := basis_of(p[3], p[4]).transposed()
	var centre := Vector3(p[0], p[1], p[2])
	var focal := size.y * 0.5 / tan(deg_to_rad(p[5]) * 0.5)
	var out := PackedVector2Array()
	out.resize(points.size())
	for i in points.size():
		var q := inv * (points[i] - centre)
		var depth := maxf(-q.z, 0.1)
		out[i] = size * 0.5 + Vector2(q.x, -q.y) * focal / depth
	return out


static func _residuals(p: PackedFloat64Array, points: PackedVector3Array, pixels: PackedVector2Array, size: Vector2) -> PackedFloat64Array:
	var at := project(p, points, size)
	var r := PackedFloat64Array()
	r.resize(at.size() * 2 + 1)
	for i in at.size():
		r[2 * i] = at[i].x - pixels[i].x
		r[2 * i + 1] = at[i].y - pixels[i].y
	r[at.size() * 2] = (p[5] - FOV_PRIOR) * PRIOR_WEIGHT
	return r


static func _cost(r: PackedFloat64Array, w: PackedFloat64Array) -> float:
	var total := r[r.size() - 1] * r[r.size() - 1]
	for i in w.size():
		var d2 := r[2 * i] * r[2 * i] + r[2 * i + 1] * r[2 * i + 1]
		total += w[i] * 2.0 * HUBER_PX * HUBER_PX * (sqrt(1.0 + d2 / (HUBER_PX * HUBER_PX)) - 1.0)
	return total


static func _linear(a: Array, b: PackedFloat64Array) -> PackedFloat64Array:
	var n := b.size()
	for col in n:
		var best := col
		for r in range(col + 1, n):
			if absf(a[r][col]) > absf(a[best][col]):
				best = r
		var row: PackedFloat64Array = a[best]
		a[best] = a[col]
		a[col] = row
		var v := b[best]
		b[best] = b[col]
		b[col] = v
		if absf(row[col]) < 1e-12:
			return PackedFloat64Array()
		for r in range(col + 1, n):
			var other: PackedFloat64Array = a[r]
			var f := other[col] / row[col]
			for c in range(col, n):
				other[c] -= f * row[c]
			a[r] = other
			b[r] -= f * b[col]
	var x := PackedFloat64Array()
	x.resize(n)
	for r in range(n - 1, -1, -1):
		var s := b[r]
		for c in range(r + 1, n):
			s -= a[r][c] * x[c]
		x[r] = s / a[r][r]
	return x


static func _refine(p: PackedFloat64Array, points: PackedVector3Array, pixels: PackedVector2Array,
		weights: PackedFloat64Array, size: Vector2, iterations: int) -> Array:
	var r := _residuals(p, points, pixels, size)
	var cost := _cost(r, weights)
	var damping := 1e-3
	var steps := [0.001, 0.001, 0.001, 0.0005, 0.0005, 0.02]
	for it in iterations:
		var columns: Array = []
		for k in 6:
			var q := p.duplicate()
			q[k] += steps[k]
			var moved := _residuals(q, points, pixels, size)
			for i in moved.size():
				moved[i] = (moved[i] - r[i]) / steps[k]
			columns.append(moved)
		var w := PackedFloat64Array()  # pesi robusti per residuo
		w.resize(r.size())
		for i in weights.size():
			var d2 := r[2 * i] * r[2 * i] + r[2 * i + 1] * r[2 * i + 1]
			var v := weights[i] / sqrt(1.0 + d2 / (HUBER_PX * HUBER_PX))
			w[2 * i] = v
			w[2 * i + 1] = v
		w[r.size() - 1] = 1.0
		var normal: Array = []
		var gradient := PackedFloat64Array()
		gradient.resize(6)
		for k in 6:
			var line := PackedFloat64Array()
			line.resize(6)
			var a: PackedFloat64Array = columns[k]
			for m in 6:
				var c: PackedFloat64Array = columns[m]
				var s := 0.0
				for i in r.size():
					s += w[i] * a[i] * c[i]
				line[m] = s
			var g := 0.0
			for i in r.size():
				g += w[i] * a[i] * r[i]
			gradient[k] = -g
			normal.append(line)
		var improved := false
		while damping < 1e8 and not improved:
			var system: Array = []
			for k in 6:
				var line: PackedFloat64Array = normal[k].duplicate()
				line[k] += damping * maxf(line[k], 1e-6)
				system.append(line)
			var delta := _linear(system, gradient.duplicate())
			if delta.is_empty():
				damping *= 10.0
				continue
			var q := p.duplicate()
			for k in 6:
				q[k] += delta[k]
			q[5] = clampf(q[5], 5.0, 110.0)
			q[4] = clampf(q[4], -1.4, 1.4)
			var next := _residuals(q, points, pixels, size)
			var next_cost := _cost(next, weights)
			if next_cost < cost:
				improved = cost - next_cost > cost * 1e-6
				p = q
				r = next
				cost = next_cost
				damping = maxf(damping * 0.3, 1e-6)
				if not improved:
					break
			else:
				damping *= 10.0
		if not improved:
			break
	return [p, cost]


## {"position", "yaw", "pitch" (rad), "fov" (gradi), "error_px" (mediana)} oppure {} se i punti sono pochi.
static func solve(points: PackedVector3Array, pixels: PackedVector2Array, weights: PackedFloat64Array, size: Vector2) -> Dictionary:
	if points.size() < 8:
		return {}
	var mean := Vector3.ZERO
	var mid := Vector2.ZERO
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	var y_lo := INF
	var y_hi := -INF
	for i in points.size():
		mean += points[i] / points.size()
		mid += pixels[i] / points.size()
		lo = lo.min(pixels[i])
		hi = hi.max(pixels[i])
		y_lo = minf(y_lo, points[i].y)
		y_hi = maxf(y_hi, points[i].y)
	var focal := size.y * 0.5 / tan(deg_to_rad(FOV_PRIOR) * 0.5)
	var distance := focal * maxf(y_hi - y_lo, 0.5) / maxf(hi.y - lo.y, 1.0)
	var starts: Array = []
	for i in 8:
		var yaw := TAU * i / 8.0
		var basis := basis_of(yaw, 0.0)
		var shift := (mid - size * 0.5) * distance / focal
		var centre := mean + basis.z * distance - basis.x * shift.x + basis.y * shift.y
		starts.append(_refine(PackedFloat64Array([centre.x, centre.y, centre.z, yaw, 0.0, FOV_PRIOR]),
				points, pixels, weights, size, 8))
	starts.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	var best: Array = []
	for start: Array in starts.slice(0, 2):
		var done := _refine(start[0], points, pixels, weights, size, 60)
		if best.is_empty() or done[1] < best[1]:
			best = done
	var p: PackedFloat64Array = best[0]
	var at := project(p, points, size)
	var errors: Array = []
	for i in at.size():
		errors.append(at[i].distance_to(pixels[i]))
	errors.sort()
	return {"position": Vector3(p[0], p[1], p[2]), "yaw": wrapf(p[3], -PI, PI), "pitch": p[4],
			"fov": p[5], "error_px": errors[errors.size() / 2]}
