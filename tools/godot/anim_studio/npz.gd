extends RefCounted
## Lettore minimo dei file .npz di numpy (zip di .npy): numeri little endian e stringhe.
## Basta per i file di studio.motion e del lettore 2D, senza Python.


## {nome: {"shape": Array[int], "data": PackedFloat64Array | PackedStringArray}}; vuoto se illeggibile.
## `keys` limita le matrici da leggere.
static func load_file(path: String, keys: PackedStringArray = []) -> Dictionary:
	var zip := ZIPReader.new()
	var out := {}
	if not FileAccess.file_exists(path) or zip.open(path) != OK:
		return out
	for file in zip.get_files():
		var name := file.trim_suffix(".npy")
		if keys.is_empty() or name in keys:
			var array := _parse(zip.read_file(file))
			if not array.is_empty():
				out[name] = array
	zip.close()
	return out


static func _parse(b: PackedByteArray) -> Dictionary:
	if b.size() < 12 or b[0] != 0x93 or b.slice(1, 6).get_string_from_ascii() != "NUMPY":
		return {}
	var long := b[6] >= 2
	var start := 12 if long else 10
	var length := b.decode_u32(8) if long else b.decode_u16(8)
	var header := b.slice(start, start + length).get_string_from_ascii()
	var at := start + length
	var descr := header.get_slice("'descr':", 1).get_slice("'", 1)
	var shape: Array[int] = []
	var count := 1
	for part in header.get_slice("(", 1).get_slice(")", 0).split(",", false):
		if part.strip_edges() != "":
			shape.append(int(part.strip_edges()))
			count *= shape[-1]
	var fortran := header.contains("'fortran_order': True")  # numpy lo usa per viste come vis
	if descr.length() < 3:
		return {}
	var kind := descr[1]
	var width := int(descr.substr(2))
	if kind == "U":
		var texts := PackedStringArray()
		for i in count:
			var raw := b.slice(at + i * width * 4, at + (i + 1) * width * 4)
			var end := raw.size()
			while end >= 4 and raw.decode_u32(end - 4) == 0:
				end -= 4
			texts.append(raw.slice(0, end).get_string_from_utf32())
		return {"shape": shape, "data": texts}
	var data := PackedFloat64Array()
	data.resize(count)
	for i in count:
		var p := at + i * width
		match [kind, width]:
			["f", 4]: data[i] = b.decode_float(p)
			["f", 8]: data[i] = b.decode_double(p)
			["i", 4]: data[i] = b.decode_s32(p)
			["i", 8]: data[i] = b.decode_s64(p)
			["b", 1]: data[i] = b.decode_u8(p)
			_: return {}
	if fortran and shape.size() > 1:
		data = _row_major(data, shape)
	return {"shape": shape, "data": data}


static func _row_major(data: PackedFloat64Array, shape: Array[int]) -> PackedFloat64Array:
	var out := PackedFloat64Array()
	out.resize(data.size())
	for i in data.size():
		var rest := i  # indice in ordine per colonne: la prima dimensione corre più veloce
		var at := 0
		var stride := data.size()
		for d in shape:
			stride /= d
			at += (rest % d) * stride
			rest /= d
		out[i] = data[at]
	return out


## Il dizionario `meta` di un Motion, oppure {}.
static func take_meta(path: String) -> Dictionary:
	var d := load_file(path, ["meta"])
	if not d.has("meta"):
		return {}
	var meta: Variant = JSON.parse_string(d.meta.data[0])
	return meta if meta is Dictionary else {}
