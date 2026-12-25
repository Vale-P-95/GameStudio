# PROTOTYPE - NOT FOR PRODUCTION
class_name NeededLevel
extends RefCounted
## Which level (mip) of a texture the graphics card will read, from geometry alone.
## Level 0 is the full resolution, +1 is half the side. A SMALLER number is FINER.
##
## Everything here is static, keeps no state and may be called from any thread, except the
## functions that read a Mesh (mesh_density, safe_density, triangle_table): main thread only.
##
## Names used in the formulas (derived in README.md):
##   F        pixels_per_metre_at_1m = screen_height / (2 * tan(fov_y / 2))
##   s1 >= s2 UV units per metre of a triangle, along its densest and its sparsest direction
##   p1 >= p2 metres of surface under one pixel, along the longest and the shortest direction,
##            multiplied by F (so that both are "effective distances")
##   level    log2(texels per pixel)

## Below this a density counts as zero.
const TINY := 1e-9
## Level given back where the surface cannot be seen at all.
const NOT_SEEN := INF


## F: how many pixels one metre covers at one metre from the camera, facing it.
## Example: NeededLevel.pixels_per_metre(1440.0, deg_to_rad(70.0))
static func pixels_per_metre(screen_height: float, fov_y: float) -> float:
	return screen_height / (2.0 * tan(fov_y * 0.5))


## The contract: UV units per metre at scale 1, at the 95th percentile of the area.
## WARNING: a high density gives a COARSE level, so 95% of the surface needs a finer level than
## this number says. Good for "how dense is this mesh"; to choose a level use safe_density().
## Example: NeededLevel.mesh_density(mesh, 0)
static func mesh_density(mesh: Mesh, surface: int) -> float:
	return _percentile(mesh, surface, 0.95, false)


## UV units per metre at scale 1 that never leads to a level too coarse, but for the `trim`
## share of the area that is sparser still (0 = none, the strict bound).
## Example: level_for(4096.0, safe_density(mesh, 0), nearest_metres, f)
static func safe_density(mesh: Mesh, surface: int, trim := 0.0) -> float:
	return _percentile(mesh, surface, trim, true)


## The contract: the level needed by a texture of `texture_size` texels (the shorter side) on a
## surface seen face on, at `distance` metres. Never below 0 nor beyond the last level.
## `uv_scale` multiplies the UVs (uv1_scale); divide it by the scale of the instance.
## `distance` has to be the nearest visible point, and off the centre of the screen a pixel is
## smaller: pass distance * edge_factor(...) for a bound that is safe up to the corners.
## Example: NeededLevel.level_for(2048.0, 0.5, 12.0, NeededLevel.pixels_per_metre(1440.0, 1.2))
static func level_for(
	texture_size: float,
	uv_per_metre: float,
	distance: float,
	pixels_per_metre_at_1m: float,
	uv_scale := 1.0
) -> float:
	var texels := texture_size * uv_per_metre * absf(uv_scale) * distance
	return clamp_level(raw_level(texels / pixels_per_metre_at_1m), texture_size)


## log2 of the texels under a pixel; -INF for none (one colour everywhere: the card reads level 0).
static func raw_level(texels_per_pixel: float) -> float:
	return log(texels_per_pixel) / log(2.0) if texels_per_pixel > TINY else -INF


## The level inside the range that the texture has. NOT_SEEN stays as it is.
static func clamp_level(level: float, texture_size: float) -> float:
	if level == NOT_SEEN:
		return level
	return clampf(level, 0.0, maxf(0.0, raw_level(texture_size)))


## cos^2 of the angle between the centre and the corner of the screen: the worst ratio between
## the distance of a point and its effective distance.
## Example: level_for(size, uv, distance * NeededLevel.edge_factor(1.2, 16.0 / 9.0), f)
static func edge_factor(fov_y: float, aspect: float) -> float:
	var half := tan(fov_y * 0.5)
	return 1.0 / (1.0 + half * half * (1.0 + aspect * aspect))


## s1 and s2 of one triangle: the singular values of its UV Jacobian. Vector2.ZERO when all its
## corners read the same texel; Vector2(-1, -1) when the triangle has no area.
static func triangle_density(
	a: Vector3, b: Vector3, c: Vector3, uv_a: Vector2, uv_b: Vector2, uv_c: Vector2
) -> Vector2:
	var ab := b - a
	var ac := c - a
	var along := ab.length()
	var double_area := ab.cross(ac).length()
	if along < TINY or double_area < TINY * TINY:
		return Vector2(-1.0, -1.0)
	# The triangle laid flat: b on the first axis, c at (x, y).
	var x := ab.dot(ac) / along
	var y := double_area / along
	# Columns of J: how the UV moves for one metre along each axis.
	var first := (uv_b - uv_a) / along
	var second := ((uv_c - uv_a) - first * x) / y
	return singular_values(first, second)


## Singular values (larger, smaller) of the 2x2 matrix with these columns.
static func singular_values(first: Vector2, second: Vector2) -> Vector2:
	var half_sum := (first.length_squared() + second.length_squared()) * 0.5
	var determinant := absf(first.cross(second))
	var larger := sqrt(half_sum + sqrt(maxf(0.0, half_sum * half_sum - determinant * determinant)))
	return Vector2(larger, determinant / larger if larger > TINY else 0.0)


## The largest stretch of a basis: exact when its axes are at right angles, otherwise never less
## than the true one (Gershgorin on B^T B). Densities get divided by it.
static func largest_scale(basis: Basis) -> float:
	var xy := absf(basis.x.dot(basis.y))
	var yz := absf(basis.y.dot(basis.z))
	var zx := absf(basis.z.dot(basis.x))
	var x := basis.x.length_squared() + xy + zx
	var y := basis.y.length_squared() + xy + yz
	var z := basis.z.length_squared() + yz + zx
	return sqrt(maxf(x, maxf(y, z)))


## Fewest UV units under a pixel, times F, over every rotation of the UVs and of the screen.
## `s1`, `s2`: densities in the world. `p1`, `p2`: effective distances. `anisotropy`: 1 = none.
## Multiply by the texels and divide by F, then raw_level().
static func spread(s1: float, s2: float, p1: float, p2: float, anisotropy: float) -> float:
	# The larger of two columns is at least the Frobenius norm / sqrt(2).
	var major := sqrt((s1 * s1 * p2 * p2 + s2 * s2 * p1 * p1) * 0.5)
	if anisotropy <= 1.0:
		return major
	return maxf(s2 * p2, major / anisotropy)


## The level at one point by the formula of the Vulkan specification, without approximations.
## It is the reference for the tests, not for the game. `point`, `normal`: camera space.
## `u_gradient`, `v_gradient`: texels per metre, camera space.
static func exact_level(
	point: Vector3,
	normal: Vector3,
	u_gradient: Vector3,
	v_gradient: Vector3,
	pixels_per_metre_at_1m: float,
	anisotropy: float
) -> float:
	var ray := point / -point.z
	var facing := normal.dot(ray)
	var by_pixel := -point.z / pixels_per_metre_at_1m
	var step_x := (Vector3.RIGHT - ray * (normal.x / facing)) * by_pixel
	var step_y := (Vector3.UP - ray * (normal.y / facing)) * by_pixel
	var rho_x := Vector2(u_gradient.dot(step_x), v_gradient.dot(step_x)).length()
	var rho_y := Vector2(u_gradient.dot(step_y), v_gradient.dot(step_y)).length()
	var major := maxf(rho_x, rho_y)
	if anisotropy <= 1.0:
		return raw_level(major)
	return raw_level(maxf(minf(rho_x, rho_y), major / anisotropy))


## What the viewport adds to the level of every material texture (negative = finer), as the engine
## does it: render_scene_buffers_rd.cpp, update_samplers(). FSR2 and MetalFX temporal count as TAA.
static func viewport_bias(viewport: Viewport) -> float:
	var bias := viewport.texture_mipmap_bias
	var temporal := viewport.scaling_3d_mode in [
		Viewport.SCALING_3D_MODE_FSR2, Viewport.SCALING_3D_MODE_METALFX_TEMPORAL
	]
	if viewport.use_taa or temporal:
		bias -= 0.5
	if viewport.screen_space_aa == Viewport.SCREEN_SPACE_AA_FXAA:
		bias -= 0.25
	if viewport.scaling_3d_scale < 1.0:
		bias += raw_level(viewport.scaling_3d_scale)
	return bias


## One row of four numbers per triangle with an area: area, s1, s2, index of the triangle.
## Empty when the surface has no triangles or no UVs. `weights` multiplies the UVs first.
static func triangle_table(arrays: Array, weights := Vector2.ONE) -> PackedFloat32Array:
	var table := PackedFloat32Array()
	if arrays.is_empty() or arrays[Mesh.ARRAY_TEX_UV] == null:
		return table
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order := triangle_order(arrays)
	for at in range(0, order.size() - 2, 3):
		var a := order[at]
		var b := order[at + 1]
		var c := order[at + 2]
		var density := triangle_density(
			points[a], points[b], points[c], uvs[a] * weights, uvs[b] * weights, uvs[c] * weights
		)
		if density.x >= 0.0:
			var area := (points[b] - points[a]).cross(points[c] - points[a]).length() * 0.5
			@warning_ignore("integer_division")
			table.append_array([area, density.x, density.y, float(at / 3)])
	return table


## The vertex of each corner, also for surfaces without an index.
static func triangle_order(arrays: Array) -> PackedInt32Array:
	if arrays[Mesh.ARRAY_INDEX] != null:
		return arrays[Mesh.ARRAY_INDEX]
	return PackedInt32Array(range((arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()))


## Density at a share of the area: of sqrt(s1 * s2), or of s2 when `sparsest`.
static func _percentile(mesh: Mesh, surface: int, share: float, sparsest: bool) -> float:
	if mesh is ArrayMesh:
		if (mesh as ArrayMesh).surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			return 0.0
	var table := triangle_table(mesh.surface_get_arrays(surface))
	var pairs := PackedVector2Array()
	var total := 0.0
	for at in range(0, table.size(), 4):
		var density := table[at + 2] if sparsest else sqrt(table[at + 1] * table[at + 2])
		pairs.append(Vector2(density, table[at]))
		total += table[at]
	pairs.sort()
	var passed := 0.0
	for pair in pairs:
		passed += pair.y
		if passed > total * share:
			return pair.x
	return pairs[-1].x if not pairs.is_empty() else 0.0
