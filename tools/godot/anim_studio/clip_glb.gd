extends RefCounted
## Legge e riscrive le animazioni di un GLB a livello binario (senza importarlo in Godot).
## Ogni clip viene "cotta" a 30 fotogrammi al secondo: {nodo: {"r": [Quaternion], "t": [Vector3], "s": [Vector3]}}.

const FPS := 30.0
const PATHS := {"rotation": "r", "translation": "t", "scale": "s"}

var path := ""
var json: Dictionary = {}
var bin := PackedByteArray()
var names: PackedStringArray = []
var parents: PackedInt32Array = []


## Carica un GLB; restituisce un messaggio d'errore oppure "".
func load_file(file: String) -> String:
	var f := FileAccess.open(file, FileAccess.READ)
	if f == null:
		return "Impossibile aprire %s" % file
	if f.get_32() != 0x46546C67:
		return "Non è un file GLB: %s" % file
	f.get_32()
	var total := f.get_32()
	while f.get_position() < total:
		var length := f.get_32()
		var kind := f.get_32()
		var data := f.get_buffer(length)
		if kind == 0x4E4F534A:
			json = JSON.parse_string(data.get_string_from_utf8())
		elif kind == 0x004E4942:
			bin = data
	path = file
	names.clear()
	parents.clear()
	for node: Dictionary in json.get("nodes", []):
		names.append(node.get("name", "node%d" % names.size()))
		parents.append(-1)
	for i in names.size():
		for child in json.nodes[i].get("children", []):
			parents[int(child)] = i
	return "" if json.has("animations") else "Il GLB non contiene animazioni: %s" % file


func animation_names() -> PackedStringArray:
	var out: PackedStringArray = []
	for a: Dictionary in json.get("animations", []):
		out.append(a.get("name", "anim%d" % out.size()))
	return out


## Trasformazione a riposo di un nodo: [Quaternion, Vector3 posizione, Vector3 scala].
func rest_of(node: int) -> Array:
	var n: Dictionary = json.nodes[node]
	var r: Array = n.get("rotation", [0, 0, 0, 1])
	var t: Array = n.get("translation", [0, 0, 0])
	var s: Array = n.get("scale", [1, 1, 1])
	return [Quaternion(r[0], r[1], r[2], r[3]).normalized(), Vector3(t[0], t[1], t[2]), Vector3(s[0], s[1], s[2])]


## Orientamento mondo a riposo di un nodo (serve a portare le correzioni sul file Motion).
func world_rest(node: int) -> Quaternion:
	var q := Quaternion.IDENTITY
	while node >= 0:
		q = (rest_of(node)[0] as Quaternion) * q
		node = parents[node]
	return q.normalized()


func _floats(index: int) -> PackedFloat32Array:
	var acc: Dictionary = json.accessors[index]
	var view: Dictionary = json.bufferViews[int(acc.bufferView)]
	var width: int = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc.type]
	var ctype := int(acc.componentType)
	var size: int = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5126: 4}[ctype]
	var stride := int(view.get("byteStride", width * size))
	var start := int(view.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
	var out := PackedFloat32Array()
	out.resize(int(acc.count) * width)
	for i in int(acc.count):
		for c in width:
			var at := start + i * stride + c * size
			var v := 0.0
			match ctype:
				5126: v = bin.decode_float(at)
				5120: v = maxf(bin.decode_s8(at) / 127.0, -1.0)
				5121: v = bin.decode_u8(at) / 255.0
				5122: v = maxf(bin.decode_s16(at) / 32767.0, -1.0)
				5123: v = bin.decode_u16(at) / 65535.0
			out[i * width + c] = v
	return out


func _value(values: PackedFloat32Array, key: int, path_key: String, cubic: bool) -> Variant:
	var width := 4 if path_key == "r" else 3
	var at := key * width * (3 if cubic else 1) + (width if cubic else 0)
	if path_key == "r":
		return Quaternion(values[at], values[at + 1], values[at + 2], values[at + 3]).normalized()
	return Vector3(values[at], values[at + 1], values[at + 2])


## Cuoce la clip `anim` a 30 fps. Restituisce {"frames": int, "tracks": {nodo: {...}}}.
func bake(anim: int) -> Dictionary:
	var a: Dictionary = json.animations[anim]
	var duration := 0.0
	for s: Dictionary in a.samplers:
		var times := _floats(int(s.input))
		duration = maxf(duration, times[times.size() - 1])
	var frames := int(round(duration * FPS)) + 1
	var tracks := {}
	for channel: Dictionary in a.channels:
		if not PATHS.has(channel.target.path):
			continue
		var node := int(channel.target.node)
		var key: String = PATHS[channel.target.path]
		var sampler: Dictionary = a.samplers[int(channel.sampler)]
		var times := _floats(int(sampler.input))
		var values := _floats(int(sampler.output))
		var mode: String = sampler.get("interpolation", "LINEAR")
		var cubic := mode == "CUBICSPLINE"
		var baked: Array = []
		var k := 0
		for f in frames:
			var t := f / FPS
			while k + 1 < times.size() and times[k + 1] <= t + 1e-5:
				k += 1
			var v: Variant = _value(values, k, key, cubic)
			if mode != "STEP" and k + 1 < times.size() and t > times[k]:
				var w := clampf((t - times[k]) / (times[k + 1] - times[k]), 0.0, 1.0)
				var next: Variant = _value(values, k + 1, key, cubic)
				v = (v as Quaternion).slerp(next, w) if key == "r" else (v as Vector3).lerp(next, w)
			baked.append(v)
		if not tracks.has(node):
			tracks[node] = {}
		tracks[node][key] = baked
	return {"frames": frames, "tracks": tracks}


## Scrive una copia del GLB in cui la clip `anim` è sostituita dai dati di `baked`.
func save_with(file: String, anim: int, baked: Dictionary) -> String:
	var out_json: Dictionary = json.duplicate(true)
	var out_bin := bin.duplicate()
	var frames: int = baked.frames
	var times := PackedFloat32Array()
	for f in frames:
		times.append(f / FPS)
	var add := func(values: PackedFloat32Array, type: String, width: int) -> int:
		while out_bin.size() % 4:
			out_bin.append(0)
		var bytes := values.to_byte_array()
		out_json.bufferViews.append({"buffer": 0, "byteOffset": out_bin.size(), "byteLength": bytes.size()})
		out_bin.append_array(bytes)
		var acc := {"bufferView": out_json.bufferViews.size() - 1, "componentType": 5126,
				"count": values.size() / width, "type": type}
		if type == "SCALAR":
			acc["min"] = [values[0]]
			acc["max"] = [values[values.size() - 1]]
		out_json.accessors.append(acc)
		return out_json.accessors.size() - 1
	var input: int = add.call(times, "SCALAR", 1)
	var channels: Array = []
	var samplers: Array = []
	var a: Dictionary = out_json.animations[anim]
	for channel: Dictionary in a.channels:  # canali non TRS (morph): restano come sono
		if not PATHS.has(channel.target.path):
			samplers.append(a.samplers[int(channel.sampler)])
			channels.append({"sampler": samplers.size() - 1, "target": channel.target})
	for node: int in baked.tracks:
		for path_name: String in PATHS:
			var key: String = PATHS[path_name]
			if not baked.tracks[node].has(key):
				continue
			var values := PackedFloat32Array()
			for v: Variant in baked.tracks[node][key]:
				if key == "r":
					values.append_array([v.x, v.y, v.z, v.w])
				else:
					values.append_array([v.x, v.y, v.z])
			var output: int = add.call(values, "VEC4" if key == "r" else "VEC3", 4 if key == "r" else 3)
			samplers.append({"input": input, "output": output, "interpolation": "LINEAR"})
			channels.append({"sampler": samplers.size() - 1, "target": {"node": node, "path": path_name}})
	a.channels = channels
	a.samplers = samplers
	while out_bin.size() % 4:
		out_bin.append(0)
	out_json.buffers[0].byteLength = out_bin.size()
	var text := JSON.stringify(_ints(out_json), "", false).to_utf8_buffer()
	while text.size() % 4:
		text.append(32)
	var f := FileAccess.open(file, FileAccess.WRITE)
	if f == null:
		return "Impossibile scrivere %s" % file
	f.store_32(0x46546C67)
	f.store_32(2)
	f.store_32(12 + 8 + text.size() + 8 + out_bin.size())
	f.store_32(text.size())
	f.store_32(0x4E4F534A)
	f.store_buffer(text)
	f.store_32(out_bin.size())
	f.store_32(0x004E4942)
	f.store_buffer(out_bin)
	return ""


## Il parser JSON di Godot rende tutto float: gli indici glTF devono tornare interi.
static func _ints(v: Variant) -> Variant:
	if v is float and v == floorf(v) and absf(v) < 1e15:
		return int(v)
	if v is Dictionary:
		var d := {}
		for k: Variant in v:
			d[k] = _ints(v[k])
		return d
	if v is Array:
		return (v as Array).map(_ints)
	return v
