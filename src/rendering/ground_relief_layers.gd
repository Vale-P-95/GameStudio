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
@export var probes: Image:
	set(value):
		probes = value
		_sizes.clear()

## The probes as bytes, each texture at full size and then halved again and again.
var _sizes: Array[PackedByteArray] = []
var _side := 0


## The table of the shader: depth, level, swell, joints for every slot of the terrain.
func table() -> PackedVector4Array:
	var values := PackedVector4Array()
	values.resize(SLOTS)
	for i in mini(depth.size(), SLOTS):
		values[i] = Vector4(depth[i], level[i], swell[i], joints[i])
	return values


## Height (0..1) of texture `id` at `uv`, smooth between the texels. `blur`: width in uv of the
## square that the height stands for, as the mipmap of the card.
func height(id: int, uv: Vector2, blur := 0.0) -> float:
	if _sizes.is_empty():
		_unpack()
	var side := _side
	if side == 0 or id >= _sizes[0].size() / (side * side):
		return level[id] if id < level.size() else 0.0
	var size := 0
	if blur * side > 1.0:
		size = clampi(roundi(log(blur * side) / log(2.0)), 0, _sizes.size() - 1)
		side >>= size
	var bytes := _sizes[size]
	var x := uv.x * side - 0.5
	var y := uv.y * side - 0.5
	var column := floorf(x)
	var row := floorf(y)
	var part := x - column
	var left := posmod(int(column), side)
	var right := left + 1 if left + 1 < side else 0
	var high := posmod(int(row), side)
	var top := (id * side + high) * side
	var down := top + side if high + 1 < side else id * side * side
	var near := bytes[top + left] * (1.0 - part) + bytes[top + right] * part
	var far := bytes[down + left] * (1.0 - part) + bytes[down + right] * part
	return (near + (far - near) * (y - row)) / 255.0


func _unpack() -> void:
	_side = probes.get_width() if probes != null else 0
	_sizes = [PackedByteArray()]
	if _side == 0:
		return
	var whole := probes.duplicate() as Image
	whole.convert(Image.FORMAT_L8)
	for i in whole.get_height() / _side:
		var one := whole.get_region(Rect2i(0, i * _side, _side, _side))
		one.generate_mipmaps()
		var bytes := one.get_data()
		for size in one.get_mipmap_count() + 1:
			if size == _sizes.size():
				_sizes.append(PackedByteArray())
			var from := one.get_mipmap_offset(size)
			var texels := (_side >> size) * (_side >> size)
			_sizes[size].append_array(bytes.slice(from, from + texels))
