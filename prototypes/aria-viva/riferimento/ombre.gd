## PROTOTYPE - NOT FOR PRODUCTION
## The shadow of the sun as the engine drew it: where its atlas is and how to read it.
## Written for Godot 4.7.2 and tied to its insides (docs/ricerche/aria-volume/03, section 3).
## Not thread-safe: use it only from the drawing callbacks.
extends RefCounted

const SEATS := 24
const ATLAS_USAGE := (
	RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	| RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT
)

var _rd: RenderingDevice
var _seats: Array[int] = []
var _first := 0


## Call before the engine makes its shadow atlas (PRE_OPAQUE of the first drawn frame).
func open(rd: RenderingDevice) -> void:
	_rd = rd
	var made: Array[RID] = []
	for i in SEATS:
		made.append(_tiny())
		_seats.append(made[-1].get_id() & 0xffffffff)
	_first = made[-1].get_id() >> 32
	made.reverse()
	for rid in made:
		rd.free_rid(rid)


## Call at POST_OPAQUE of the same frame. Returns the atlas, or an empty RID when it is not there.
## `var atlas := finder.close()`
func close() -> RID:
	var mark := _tiny()
	var last := mark.get_id() >> 32
	_rd.free_rid(mark)
	for counter in range(_first + 1, last):
		for seat in _seats:
			var rid := rid_from_int64(counter << 32 | seat)
			if not _rd.texture_is_valid(rid):
				continue
			var form := _rd.texture_get_format(rid)
			var same_side := form.width == form.height and form.width >= 1024
			if same_side and form.usage_bits == ATLAS_USAGE:
				return rid
	return RID()


## World to (u, v, depth) of the four cascades, as renderer_scene_cull.cpp makes them (one sun,
## four parts, perspective camera). `side` is the side of the atlas in points.
## Returns maps (Array[Projection]), splits and ranges (Vector4, metres).
static func cascades(
	sun: DirectionalLight3D, camera: Camera3D, aspect: float, side: float
) -> Dictionary:
	var part := side / 2.0
	var near := camera.near
	var far := minf(sun.directional_shadow_max_distance, camera.far)
	var cuts: Array[float] = [
		near,
		lerpf(near, far, sun.directional_shadow_split_1),
		lerpf(near, far, sun.directional_shadow_split_2),
		lerpf(near, far, sun.directional_shadow_split_3),
		far,
	]
	var axes := sun.global_basis.orthonormalized()
	var maps: Array[Projection] = []
	var ranges := Vector4.ZERO
	for i in 4:
		var blended := i > 0 and sun.directional_shadow_blend_splits
		var ball := _ball(camera, aspect, cuts[i - 1] if blended else cuts[i], cuts[i + 1])
		var radius := ball.w * part / (part - 2.0)
		var middle := Vector3(ball.x, ball.y, ball.z)
		var low := axes.z.dot(middle) - radius
		var high := axes.z.dot(middle) + radius + sun.directional_shadow_pancake_size
		var deep := high - low
		var wide := radius
		if sun.light_angular_distance > 0.0:
			wide += tan(deg_to_rad(sun.light_angular_distance)) * deep
		var unit := wide * 4.0 / part
		var x0 := snappedf(axes.x.dot(middle) - wide, unit)
		var x1 := snappedf(axes.x.dot(middle) + wide, unit)
		var y0 := snappedf(axes.y.dot(middle) - wide, unit)
		var y1 := snappedf(axes.y.dot(middle) + wide, unit)
		var right := axes.x * (0.5 / (x1 - x0))
		var up := axes.y * (0.5 / (y1 - y0))
		var back := axes.z / deep
		var corner := Vector2(i & 1, i >> 1) * 0.5
		var u := corner.x - x0 * 0.5 / (x1 - x0)
		var v := corner.y - y0 * 0.5 / (y1 - y0)
		maps.append(
			Projection(
				Vector4(right.x, up.x, back.x, 0.0),
				Vector4(right.y, up.y, back.y, 0.0),
				Vector4(right.z, up.z, back.z, 0.0),
				Vector4(u, v, 1.0 - high / deep, 1.0)
			)
		)
		ranges[i] = deep
	return {"maps": maps, "splits": Vector4(cuts[1], cuts[2], cuts[3], cuts[4]), "ranges": ranges}


## Middle (xyz) and radius (w) of the ball around a slice of what the camera sees.
static func _ball(camera: Camera3D, aspect: float, from: float, to: float) -> Vector4:
	var ends: Array[Vector3] = []
	var middle := Vector3.ZERO
	var tall := tan(deg_to_rad(camera.fov) * 0.5)
	for z: float in [from, to]:
		for x: float in [-1.0, 1.0]:
			for y: float in [-1.0, 1.0]:
				ends.append(
					camera.global_transform * Vector3(x * tall * aspect * z, y * tall * z, -z)
				)
				middle += ends[-1] / 8.0
	var radius := 0.0
	for end in ends:
		radius = maxf(radius, middle.distance_to(end))
	return Vector4(middle.x, middle.y, middle.z, radius)


func _tiny() -> RID:
	var form := RDTextureFormat.new()
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	form.width = 1
	form.height = 1
	return _rd.texture_create(form, RDTextureView.new())
