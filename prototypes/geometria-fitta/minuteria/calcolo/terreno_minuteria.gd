# PROTOTYPE - NOT FOR PRODUCTION
## Bakes the two maps that Minuteria reads (height and mask) from a Terrain3D, for a square window
## of land. Works on any object with the same functions: `vertex_spacing`, `data.get_height(Vector3)`,
## `data.get_control_base_id`, `data.get_control_overlay_id`, `data.get_control_blend`.
## Example:
##     var source := TerrenoMinuteria.new()
##     source.sentieri = [3]; source.prati = [0, 5]
##     source.ostacoli = trees # x, z, radius
##     var maps := source.cuoci(terrain, corner, 512, 0.125)
##     small.prepara(maps.altezza, maps.maschera, corner, 0.125, world_environment, sun)
## Main thread: Terrain3D is read a vertex at a time, not a texel.
class_name TerrenoMinuteria
extends RefCounted

## Same meaning as in LuogoProva: free ground is measured up to here (m).
const LIBERO := 2.0

## Texture ids of the terrain that are beaten earth, and those that are grass.
var sentieri: PackedInt32Array = []
var prati: PackedInt32Array = []
## Trunks (x, z, radius): cover of leaves and free distance.
var alberi: PackedVector3Array = []
## Walls, boulders, houses as discs (x, z, radius): free distance only.
var ostacoli: PackedVector3Array = []
## Metres from the bark where the litter starts to thin and where it ends.
var chioma := Vector2(1.2, 4.6)


## Heights (FORMAT_RF) and mask (RGBA8: path, grass, cover, free distance) of `side` texels a side.
func cuoci(terrain: Object, corner: Vector2, side: int, texel: float) -> Dictionary:
	var step: float = terrain.get(&"vertex_spacing")
	var data: Object = terrain.get(&"data")
	var first := Vector2i((corner / step).floor())
	var many := ceili(side * texel / step) + 2
	var heights := PackedFloat32Array()
	var paths := PackedFloat32Array()
	var grass := PackedFloat32Array()
	for y in many:
		for x in many:
			var place := Vector3((first.x + x) * step, 0.0, (first.y + y) * step)
			var high: float = data.call(&"get_height", place)
			# A hole or the end of the land: flat, and nothing grows there.
			heights.append(high if is_finite(high) else 0.0)
			var base: int = data.call(&"get_control_base_id", place)
			var over: int = data.call(&"get_control_overlay_id", place)
			var blend: float = data.call(&"get_control_blend", place)
			var there := 1.0 if is_finite(high) else 0.0
			paths.append(there * lerpf(float(base in sentieri), float(over in sentieri), blend))
			grass.append(there * lerpf(float(base in prati), float(over in prati), blend))
	var out_height := PackedFloat32Array()
	out_height.resize(side * side)
	var out_mask := PackedByteArray()
	out_mask.resize(side * side * 4)
	for y in side:
		var gz := (corner.y + y * texel) / step - first.y
		var z0 := int(gz)
		for x in side:
			var gx := (corner.x + x * texel) / step - first.x
			var x0 := int(gx)
			var a := z0 * many + x0
			var f := Vector2(gx - x0, gz - z0)
			var i := y * side + x
			out_height[i] = _blend(heights, a, many, f)
			out_mask[i * 4] = roundi(_blend(paths, a, many, f) * 255.0)
			out_mask[i * 4 + 1] = roundi(_blend(grass, a, many, f) * 255.0)
			out_mask[i * 4 + 3] = 255
	for tree in alberi:
		_stamp(out_mask, corner, side, texel, tree, true)
	for thing in ostacoli:
		_stamp(out_mask, corner, side, texel, thing, false)
	return {
		altezza = Image.create_from_data(side, side, false, Image.FORMAT_RF, out_height.to_byte_array()),
		maschera = Image.create_from_data(side, side, false, Image.FORMAT_RGBA8, out_mask)
	}


static func _blend(from: PackedFloat32Array, a: int, row: int, f: Vector2) -> float:
	return lerpf(lerpf(from[a], from[a + 1], f.x), lerpf(from[a + row], from[a + row + 1], f.x), f.y)


func _stamp(mask: PackedByteArray, corner: Vector2, side: int, texel: float, disc: Vector3, tree: bool) -> void:
	var reach := disc.z + maxf(chioma.y, LIBERO)
	var low := Vector2i(((Vector2(disc.x, disc.y) - corner - Vector2.ONE * reach) / texel).floor()).clampi(0, side)
	var high := Vector2i(((Vector2(disc.x, disc.y) - corner + Vector2.ONE * reach) / texel).ceil()).clampi(0, side)
	for y in range(low.y, high.y):
		for x in range(low.x, high.x):
			var far := (corner + Vector2(x, y) * texel).distance_to(Vector2(disc.x, disc.y))
			var i := (y * side + x) * 4
			mask[i + 3] = mini(mask[i + 3], roundi(clampf((far - disc.z) / LIBERO, 0.0, 1.0) * 255.0))
			if tree:
				mask[i + 2] = maxi(mask[i + 2], roundi((1.0 - smoothstep(chioma.x, chioma.y, far)) * 255.0))
