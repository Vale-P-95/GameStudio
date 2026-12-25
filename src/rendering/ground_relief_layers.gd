class_name GroundReliefLayers
extends Resource
## What GroundRelief needs to know of the textures of a land, one entry per Terrain3D texture, in
## the same order. The height itself is the alpha of the albedo texture (1 = nearest to the eye).
## Baked by tools/relief/bake_ground_relief.py; see "Rilievo vero delle superfici" in
## docs/TECNICHE.md.

const SLOTS := 32

## Metres between height 0 and height 1. 0 keeps the texture flat.
@export var depth := PackedFloat32Array()
## The height (0..1) that sits on the smooth ground, where feet and objects stand.
@export var level := PackedFloat32Array()
## Share of the hollows painted by TerrainQuality that becomes real.
@export var swell := PackedFloat32Array()
## 1 for slabs and cobbles: a joint is cut where two turns of the texture meet.
@export var joints := PackedFloat32Array()
## Horizons towards 0, 45, 90, 135 degrees, as sqrt(tangent / 2). Linear, one slice per texture.
@export var low: TextureLayered
## Horizons towards 180, 225, 270, 315 degrees.
@export var high: TextureLayered
## Small copies of the heights in one column, first texture on top: feet and objects read them.
@export var probes: Image


## The table of the shader: depth, level, swell, joints for every slot of the terrain.
func table() -> PackedVector4Array:
	var values := PackedVector4Array()
	values.resize(SLOTS)
	for i in mini(depth.size(), SLOTS):
		values[i] = Vector4(depth[i], level[i], swell[i], joints[i])
	return values


## Height (0..1) of texture `id` at `uv`, smooth between the texels.
func height(id: int, uv: Vector2) -> float:
	if probes == null or (id + 1) * probes.get_width() > probes.get_height():
		return level[id] if id < level.size() else 0.0
	var side := probes.get_width()
	var top := id * side
	var at := uv * side - Vector2(0.5, 0.5)
	var from := at.floor()
	var part := at - from
	var x := posmod(int(from.x), side)
	var y := posmod(int(from.y), side)
	var right := (x + 1) % side
	var down := (y + 1) % side
	return lerpf(
		lerpf(probes.get_pixel(x, top + y).r, probes.get_pixel(right, top + y).r, part.x),
		lerpf(probes.get_pixel(x, top + down).r, probes.get_pixel(right, top + down).r, part.x),
		part.y
	)
