# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Physical cache on the GPU: one texture array per map, one layer per page.
## Why an array and not one large picture: RenderingDevice.texture_update cannot write a region, but it
## writes one whole layer, with its mips, in one call. No staging texture and no texture_copy per page.
## Runs on the main thread (the thread that owns the main RenderingDevice).
## Example: `var pool := VtPool.new(layout, 1024, formats); pool.write(slot, record)`

const VtLayout := preload("res://vt_layout.gd")

var layout: VtLayout
var slots: int
var textures: Array[Texture2DArrayRD] = []  ## One per map; hand them to the materials once.
var _formats: PackedInt32Array
var _rids: Array[RID] = []
var _rd := RenderingServer.get_rendering_device()


## `formats`: RenderingDevice.DATA_FORMAT_BC7_UNORM_BLOCK or DATA_FORMAT_BC5_UNORM_BLOCK for each map.
func _init(layout_: VtLayout, slots_: int, formats: PackedInt32Array) -> void:
	layout = layout_
	slots = mini(slots_, max_slots())
	_formats = formats
	for format in formats:
		_rids.append(_create(format, slots))
		var texture := Texture2DArrayRD.new()
		texture.texture_rd_rid = _rids[-1]
		textures.append(texture)


## The table keeps 12 bits for the slot; cards often stop earlier (2048 layers on many of them).
static func max_slots() -> int:
	var device := RenderingServer.get_rendering_device()
	if device == null:
		return 4096  # --headless checks.
	return mini(4096, device.limit_get(RenderingDevice.LIMIT_MAX_TEXTURE_ARRAY_LAYERS))


## Writes one record of the page file into a slot.
func write(slot: int, record: PackedByteArray) -> void:
	var bytes := layout.tile_bytes()
	for map in _rids.size():
		_rd.texture_update(_rids[map], slot, record.slice(map * bytes, (map + 1) * bytes))


## Changes the number of slots and keeps the pages held in the first ones.
func resize(slots_: int) -> void:
	slots_ = mini(slots_, max_slots())
	for map in _rids.size():
		var bigger := _create(_formats[map], slots_)
		for slot in mini(slots, slots_):
			for mip in layout.mips:
				var side := layout.tile_side(mip)
				_rd.texture_copy(
					_rids[map], bigger, Vector3.ZERO, Vector3.ZERO, Vector3(side, side, 1), mip, mip, slot, slot
				)
		textures[map].texture_rd_rid = bigger
		_rd.free_rid(_rids[map])
		_rids[map] = bigger
	slots = slots_


func memory_bytes() -> int:
	return slots * layout.tile_bytes() * _rids.size()


## Bytes held by one slot of one map, read back from the card (checks only: it stalls).
func read_back(map: int, slot: int) -> PackedByteArray:
	return _rd.texture_get_data(_rids[map], slot)


func free_all() -> void:
	for map in _rids.size():
		textures[map].texture_rd_rid = RID()
		_rd.free_rid(_rids[map])
	_rids.clear()


func _create(format: int, layers: int) -> RID:
	var description := RDTextureFormat.new()
	description.format = format as RenderingDevice.DataFormat
	description.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
	description.width = layout.tile_side()
	description.height = layout.tile_side()
	description.array_layers = layers
	description.mipmaps = layout.mips
	description.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	return _rd.texture_create(description, RDTextureView.new())
