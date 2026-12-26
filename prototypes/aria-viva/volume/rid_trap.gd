## PROTOTYPE - NOT FOR PRODUCTION
## Finds the textures the engine creates between open() and close(). A RID is
## (global counter << 32 | free seat) and free seats are reused last-freed first, so creating and
## freeing tiny textures tells which seats and counters the engine will use next.
extends RefCounted

const SEATS := 24

var _rd: RenderingDevice
var _seats: Array[int] = []
var _first := 0


func _init(device: RenderingDevice) -> void:
	_rd = device


## Call before the engine creates what is wanted.
func open() -> void:
	_seats.clear()
	var made := _make(SEATS)
	for rid in made:
		_seats.append(rid.get_id() & 0xffffffff)
	_first = made[-1].get_id() >> 32
	made.reverse()
	for rid in made:
		_rd.free_rid(rid)


## Returns the textures created since open(), in creation order.
func close() -> Array[RID]:
	var mark := _make(1)[0]
	var last := mark.get_id() >> 32
	_rd.free_rid(mark)
	var found: Array[RID] = []
	for counter in range(_first + 1, last):
		for seat in _seats:
			var rid := rid_from_int64(counter << 32 | seat)
			if _rd.texture_is_valid(rid):
				found.append(rid)
	return found


func _make(count: int) -> Array[RID]:
	var form := RDTextureFormat.new()
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	form.width = 1
	form.height = 1
	var made: Array[RID] = []
	for i in count:
		made.append(_rd.texture_create(form, RDTextureView.new()))
	return made
