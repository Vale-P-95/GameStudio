extends RefCounted
## Il livello di correzione: pose chiave, cambi di ritmo, rotazioni, contatti, parti nascoste.
## Formato e regole: README.md (le stesse di apply_corrections.py).

const LIMBS: PackedStringArray = ["foot_l", "foot_r", "hand_l", "hand_r"]

var frames := 1  ## fotogrammi della clip originale
var clip_name := ""
var source_file := ""
var keys: Array = []  ## [[sorgente: float, clip: int], ...] in ordine
var offsets: Array = []
var contacts: Array = []
var hidden: Array = []
var view: Dictionary = {}


func reset(total: int, name: String, file: String) -> void:
	frames = total
	clip_name = name
	source_file = file
	keys = [[0.0, 0], [float(total - 1), total - 1]]
	offsets = []
	contacts = []
	hidden = []


func warped() -> bool:
	return keys.any(func(k: Array) -> bool: return absf(k[0] - k[1]) > 1e-6)


## Ancore [sorgente, clip] complete di quelle implicite agli estremi.
func anchors() -> Array:
	var a: Array = keys.duplicate(true) if warped() else []
	var last := float(frames - 1)
	if a.is_empty():
		return [[0.0, 0], [last, frames - 1]]
	if a[0][0] > 0.0 and a[0][1] > 0:
		a.push_front([0.0, 0])
	var end: Array = a[-1]
	if end[0] < last - 1e-6:
		a.append([last, int(last) if end[1] < last else end[1] + int(round(last - end[0]))])
	return a


func out_frames() -> int:
	return int(anchors()[-1][1]) + 1


## Fotogramma sorgente (frazionario) mostrato al fotogramma `out` della clip corretta.
func source_of(out: float) -> float:
	var a := anchors()
	if out <= a[0][1]:
		return a[0][0]
	for i in range(1, a.size()):
		if out <= a[i][1]:
			return lerpf(a[i - 1][0], a[i][0], (out - a[i - 1][1]) / float(a[i][1] - a[i - 1][1]))
	return a[-1][0]


func key_at(out: int) -> int:
	for i in keys.size():
		if keys[i][1] == out:
			return i
	return -1


func add_key(out: int) -> int:
	if key_at(out) < 0:
		keys.append([snappedf(source_of(out), 0.001), out])
		keys.sort_custom(func(x: Array, y: Array) -> bool: return x[1] < y[1])
	return key_at(out)


## Cancella la posa chiave e le rotazioni legate a lei. Gli estremi restano.
func delete_key(i: int) -> bool:
	if i <= 0 or i >= keys.size() - 1:
		return false
	var src: float = keys[i][0]
	offsets = offsets.filter(func(o: Dictionary) -> bool: return absf(o.frame - src) > 0.01)
	keys.remove_at(i)
	return true


func _clamp_out(i: int, out: int) -> int:
	var low: int = keys[i - 1][1] + 1
	var high: int = keys[i + 1][1] - 1 if i + 1 < keys.size() else frames * 4
	return clampi(out, low, maxi(low, high))


## Cambio di ritmo: la posa chiave i viene mostrata al fotogramma `out`.
func retime(i: int, out: int) -> int:
	if i <= 0:
		return 0
	keys[i][1] = _clamp_out(i, out)
	return keys[i][1]


## Sposta solo il segno della posa chiave (con le sue rotazioni), senza cambiare il ritmo.
func move_marker(i: int, out: int) -> int:
	if i <= 0 or i >= keys.size() - 1:
		return keys[i][1]
	var old: float = keys[i][0]
	var target := _clamp_out(i, out)
	var src := snappedf(source_of(target), 0.001)  # la posa che si vede lì adesso
	keys[i] = [src, target]
	for o: Dictionary in offsets:
		if absf(o.frame - old) <= 0.01:
			o.frame = src
	return target


static func weight(distance: float, falloff: float) -> float:
	if distance < 1e-6:
		return 1.0
	if distance >= falloff + 1.0:
		return 0.0
	return 0.5 * (1.0 + cos(PI * distance / (falloff + 1.0)))


## Imposta (o toglie, se nulla) la rotazione di un osso alla posa sorgente `src`.
func set_offset(bone: String, src: float, quat: Quaternion, falloff: int, parent_rest: Quaternion) -> void:
	offsets = offsets.filter(func(o: Dictionary) -> bool: return o.bone != bone or absf(o.frame - src) > 0.01)
	if quat.get_angle() > 1e-4:
		offsets.append({"bone": bone, "frame": src, "falloff": falloff,
				"quat": [quat.x, quat.y, quat.z, quat.w],
				"parent_rest": [parent_rest.x, parent_rest.y, parent_rest.z, parent_rest.w]})


func offset_at(bone: String, src: float) -> Dictionary:
	for o: Dictionary in offsets:
		if o.bone == bone and absf(o.frame - src) <= 0.01:
			return o
	return {}


## Marca un intervallo (fotogrammi sorgente) in `list` (contacts o hidden).
func mark(list: Array, field: String, who: String, from: int, to: int, value: bool) -> void:
	list.append({field: who, "from": from, "to": to, "value": value})


## Valore marcato a mano per `who` al fotogramma sorgente, o `fallback`.
func marked(list: Array, field: String, who: String, src: float, fallback: bool) -> bool:
	var f := int(round(src))
	for i in range(list.size() - 1, -1, -1):
		var m: Dictionary = list[i]
		if m[field] == who and f >= m.from and f <= m.to:
			return m.value
	return fallback


## Applica rotazioni e ritmo a una clip cotta da clip_glb.bake().
func apply(clip, baked: Dictionary) -> Dictionary:
	var tracks: Dictionary = baked.tracks.duplicate(true)
	for o: Dictionary in offsets:
		var node: int = clip.names.find(o.bone)
		if node < 0:
			continue
		if not tracks.has(node):
			tracks[node] = {}
		if not tracks[node].has("r"):
			var still: Array = []
			still.resize(baked.frames)
			still.fill(clip.rest_of(node)[0])
			tracks[node]["r"] = still
		var q := Quaternion(o.quat[0], o.quat[1], o.quat[2], o.quat[3]).normalized()
		for f in int(baked.frames):
			var w := weight(absf(f - o.frame), o.falloff)
			if w > 0.0:
				tracks[node]["r"][f] = (Quaternion.IDENTITY.slerp(q, w) * tracks[node]["r"][f]).normalized()
	var total := out_frames()
	var out := {}
	for node: int in tracks:
		out[node] = {}
		for key: String in tracks[node]:
			var src_values: Array = tracks[node][key]
			var values: Array = []
			for k in total:
				var s := clampf(source_of(k), 0.0, baked.frames - 1)
				var a := int(floorf(s + 1e-6))
				var b := mini(a + 1, int(baked.frames) - 1)
				var w := clampf(s - a, 0.0, 1.0)
				if key == "r":
					values.append((src_values[a] as Quaternion).slerp(src_values[b], w))
				else:
					values.append((src_values[a] as Vector3).lerp(src_values[b], w))
			out[node][key] = values
	return {"frames": total, "tracks": out}


func to_dict() -> Dictionary:
	var warps: Array = []
	if warped():
		for k: Array in keys:
			warps.append("%s:%d" % [str(snappedf(k[0], 0.001)), k[1]])
	return {"format": "anim_studio.corrections", "version": 1, "clip": clip_name,
			"source_file": source_file, "fps": 30, "source_frames": frames,
			"keyposes": keys.map(func(k: Array) -> int: return k[1]), "warps": warps,
			"offsets": offsets.duplicate(true), "contacts": contacts.duplicate(true),
			"hidden": hidden.duplicate(true), "view": view.duplicate()}


func from_dict(d: Dictionary) -> String:
	if d.get("format", "") != "anim_studio.corrections":
		return "Non è un file di correzioni"
	if int(d.get("source_frames", frames)) != frames:
		return "Correzioni fatte su una clip di %d fotogrammi, questa ne ha %d" % [d.source_frames, frames]
	offsets = d.get("offsets", [])
	contacts = d.get("contacts", [])
	hidden = d.get("hidden", [])
	view = d.get("view", {})
	var warps: Array = []
	for w: String in d.get("warps", []):
		var p := w.split(":")
		warps.append([float(p[0]), int(p[1])])
	keys = warps.duplicate(true)
	var outs: Array = d.get("keyposes", [])
	for out: float in outs:
		if key_at(int(out)) < 0:
			var src := float(out)
			if not warps.is_empty():
				var keep := keys
				keys = warps
				src = source_of(out)
				keys = keep
			keys.append([src, int(out)])
	keys.sort_custom(func(x: Array, y: Array) -> bool: return x[1] < y[1])
	if keys.is_empty():
		keys = [[0.0, 0], [float(frames - 1), frames - 1]]
	return ""
