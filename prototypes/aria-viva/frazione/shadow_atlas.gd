# PROTOTYPE - NOT FOR PRODUCTION
## Finds the engine's directional shadow atlas and rebuilds the cascade matrices of one sun.
## The method and the matrices come from the probes (sonde/base.gd and sonde/p3_raggi.gd,
## checked there against the engine to 3e-7). Four splits, perspective camera, one sun.
extends RefCounted

const SEATS := 24

## The atlas, valid after `close`. Empty RID until then.
var atlas := RID()
var _rd: RenderingDevice
var _seats: Array[int] = []
var _first := 0
var _open := false


func _init(rd: RenderingDevice) -> void:
	_rd = rd


## Call at PRE_OPAQUE: makes the engine drop the atlas and remembers the free seats. The engine
## rebuilds it later in the same frame, on one of them.
func open() -> void:
	var setting := "rendering/lights_and_shadows/directional_shadow/"
	var side: int = ProjectSettings.get_setting(setting + "size")
	var short: bool = ProjectSettings.get_setting(setting + "16_bits")
	RenderingServer.directional_shadow_atlas_set_size(side >> 1, short)
	RenderingServer.directional_shadow_atlas_set_size(side, short)
	var made := _make(SEATS)
	_seats.clear()
	for rid in made:
		_seats.append(rid.get_id() & 0xffffffff)
	_first = made[-1].get_id() >> 32
	made.reverse()
	for rid in made:
		_rd.free_rid(rid)
	_open = true


## Call later in the same frame: looks for the new atlas among the seats.
func close() -> void:
	if not _open:
		return
	_open = false
	var mark: RID = _make(1)[0]
	var last := mark.get_id() >> 32
	_rd.free_rid(mark)
	var setting := "rendering/lights_and_shadows/directional_shadow/size"
	var side: int = ProjectSettings.get_setting(setting)
	for counter in range(_first + 1, last):
		for seat in _seats:
			var rid := rid_from_int64(counter << 32 | seat)
			if not _rd.texture_is_valid(rid):
				continue
			var form := _rd.texture_get_format(rid)
			var depth := (
				form.usage_bits & RenderingDevice.TEXTURE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT
			)
			if form.width == side and form.height == side and depth != 0:
				atlas = rid
				return


## World -> (u, v, depth) for each of the four cascades, and the split distances.
static func cascades(
	sun: DirectionalLight3D, eye: Transform3D, tan_half: Vector2, near: float, far: float
) -> Dictionary:
	var setting := "rendering/lights_and_shadows/directional_shadow/size"
	var side: float = ProjectSettings.get_setting(setting) / 2.0
	var end := minf(sun.directional_shadow_max_distance, far)
	var cuts: Array[float] = [near]
	for part: float in [
		sun.directional_shadow_split_1,
		sun.directional_shadow_split_2,
		sun.directional_shadow_split_3
	]:
		cuts.append(near + part * (end - near))
	cuts.append(end)
	var turn := sun.global_basis.orthonormalized()
	var maps: Array[Projection] = []
	for i in 4:
		var blend := i > 0 and sun.directional_shadow_blend_splits
		var from := cuts[i - 1] if blend else cuts[i]
		var ends: Array[Vector3] = []
		var middle := Vector3.ZERO
		for z: float in [from, cuts[i + 1]]:
			for x: float in [-1.0, 1.0]:
				for y: float in [-1.0, 1.0]:
					ends.append(eye * Vector3(x * z * tan_half.x, y * z * tan_half.y, -z))
					middle += ends[-1] / 8.0
		var radius := 0.0
		for corner in ends:
			radius = maxf(radius, middle.distance_to(corner))
		radius *= side / (side - 2.0)
		var low := turn.z.dot(middle) - radius
		var high := turn.z.dot(middle) + radius + sun.directional_shadow_pancake_size
		var soft := 0.0
		if sun.light_angular_distance > 0.0:
			soft = tan(deg_to_rad(sun.light_angular_distance)) * (high - low)
		var unit := (radius + soft) * 4.0 / side
		var x0 := snappedf(turn.x.dot(middle) - radius - soft, unit)
		var x1 := snappedf(turn.x.dot(middle) + radius + soft, unit)
		var y0 := snappedf(turn.y.dot(middle) - radius - soft, unit)
		var y1 := snappedf(turn.y.dot(middle) + radius + soft, unit)
		var place := Vector2(i & 1, i >> 1) * 0.5
		var kx := 0.5 / (x1 - x0)
		var ky := 0.5 / (y1 - y0)
		var kz := 1.0 / (high - low)
		maps.append(
			Projection(
				Vector4(turn.x.x * kx, turn.y.x * ky, turn.z.x * kz, 0),
				Vector4(turn.x.y * kx, turn.y.y * ky, turn.z.y * kz, 0),
				Vector4(turn.x.z * kx, turn.y.z * ky, turn.z.z * kz, 0),
				Vector4(place.x - x0 * kx, place.y - y0 * ky, 1.0 - high * kz, 1)
			)
		)
	return {"maps": maps, "splits": Vector4(cuts[1], cuts[2], cuts[3], cuts[4])}


func _make(count: int) -> Array[RID]:
	var form := RDTextureFormat.new()
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	form.width = 1
	form.height = 1
	var made: Array[RID] = []
	for i in count:
		made.append(_rd.texture_create(form, RDTextureView.new()))
	return made
