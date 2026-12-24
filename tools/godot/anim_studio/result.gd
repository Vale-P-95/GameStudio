extends RefCounted
## Riconosce i file di una "cartella risultato" e legge il report del controllo qualità.

const Npz := preload("res://npz.gd")
const LABELS := {"1_feet_still": "Piedi fermi", "2_ground": "Terreno", "3_pops": "Scatti", "4_jitter": "Tremolio",
		"5_joints": "Articolazioni", "6_similarity": "Somiglianza", "7_timing": "Tempi", "8_weight": "Peso",
		"9_grip": "Prese", "10_honesty": "Onestà"}


static func read_json(path: String) -> Variant:
	var parser := JSON.new()
	return parser.data if parser.parse(FileAccess.get_file_as_string(path)) == OK else null


static func is_report(d: Variant) -> bool:
	return d is Dictionary and d.get("items") is Dictionary and d.has("verdict")


static func _list(dir: String) -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at(dir):
		out.append(dir.path_join(f))
	return out


static func _newest(files: Array) -> String:
	var best := ""
	for f: String in files:
		if best == "" or FileAccess.get_modified_time(f) > FileAccess.get_modified_time(best):
			best = f
	return best


## {"clip", "kp2d", "video", "hints", "report", "meta"} trovati in `dir` e nelle sue sottocartelle dirette.
## Tra più candidati vince il più recente; le clip "_corretta" sono esportazioni, non sorgenti.
static func scan(dir: String) -> Dictionary:
	var base := dir.replace("\\", "/").trim_suffix("/")
	if base.get_file() == "pannello" and FileAccess.file_exists(base.path_join("sync.json")):
		base = base.get_base_dir()
	if FileAccess.file_exists(base.path_join("pannello/sync.json")):
		return _pipeline(base)
	var files := _list(dir)
	var folders: Array = []
	for d in DirAccess.get_directories_at(dir):
		folders.append(dir.path_join(d))
		if not d.ends_with(".frames"):
			files.append_array(_list(dir.path_join(d)))
	var glbs: Array = []
	var kp2d: Array = []
	var takes: Array = []
	var videos: Array = []
	var hints: Array = []
	var reports: Array = []
	var sidecars: Array = []
	for f: String in files:
		var name := f.get_file().to_lower()
		if name.ends_with(".glb") and not name.ends_with("_corretta.glb"):
			glbs.append(f)
		elif name.ends_with(".kp2d.npz"):
			kp2d.append(f)
		elif name.ends_with(".npz"):
			takes.append(f)
		elif name.ends_with(".mp4"):
			videos.append(f)
		elif name.ends_with(".hints.json"):
			hints.append(f)
		elif name.ends_with(".json") and not name.ends_with(".corrections.json"):
			var d: Variant = read_json(f)
			if is_report(d):
				reports.append(f)
			elif d is Dictionary and d.get("meta") is Dictionary:
				sidecars.append(f)
	var out := {"clip": _newest(glbs), "kp2d": _newest(kp2d), "hints": _newest(hints),
			"report": _newest(reports), "video": "", "meta": {}}
	# dal meno al più rifinito: l'ultimo scritto vince (la presa pulita porta il warp)
	takes.sort_custom(func(a: String, b: String) -> bool: return FileAccess.get_modified_time(a) < FileAccess.get_modified_time(b))
	for f: String in takes:
		out.meta.merge(Npz.take_meta(f), true)
	if out.clip != "":
		for f: String in sidecars:
			if f.get_basename() == String(out.clip).get_basename() or f.get_file() == "clip.json":
				out.meta.merge(read_json(f).meta, true)
	# i fotogrammi della presa che ha prodotto i punti 2D sono i più affidabili
	var wanted := String(out.kp2d).trim_suffix(".kp2d.npz") + ".frames"
	if out.kp2d != "" and DirAccess.dir_exists_absolute(wanted):
		out.video = wanted
	else:
		for d: String in folders:
			if d.ends_with(".frames") or d.get_file() in ["frames", "fotogrammi"]:
				out.video = d
		if out.video == "":
			out.video = _newest(videos)
	return out


## Cartella di studio.pipeline: <nome>.glb, <nome>.npz, gate.json e pannello/. "lavoro/" non serve.
static func _pipeline(dir: String) -> Dictionary:
	var panel := dir.path_join("pannello")
	var clips: Array = _list(dir).filter(func(f: String) -> bool:
		return f.to_lower().ends_with(".glb") and not f.to_lower().ends_with("_corretta.glb"))
	var clip := _newest(clips)
	var here := func(f: String) -> String: return f if FileAccess.file_exists(f) else ""
	var frames := panel.path_join("frames")
	return {"clip": clip, "character": clip, "kp2d": here.call(panel.path_join("kp2d.npz")),
			"video": frames if DirAccess.dir_exists_absolute(frames) else "",
			"hints": here.call(panel.path_join("hints.json")), "report": here.call(dir.path_join("gate.json")),
			"out": panel.path_join("correzioni"),
			"meta": Npz.take_meta(clip.get_basename() + ".npz") if clip != "" else {}}


## Righe del report: prima i fallimenti, poi i non misurabili, poi i superati.
## {"text", "tip", "status", "from", "to", "joint"}; from = -1 se il testo non indica fotogrammi.
static func rows(report: Dictionary) -> Array:
	var spans := RegEx.create_from_string("frames? (\\d+)(?:-(\\d+))?|worst \\d+:(\\d+)")
	var out: Array = []
	for status: String in ["fail", "not-measurable", "pass"]:
		for name: String in report.items:
			var item: Dictionary = report.items[name]
			if item.get("status", "") != status:
				continue
			var detail := str(item.get("detail", ""))
			var head := "%s  %s" % [{"fail": "NO", "not-measurable": "??", "pass": "ok"}[status], LABELS.get(name, name)]
			var numbers := ""
			if item.get("value") != null:
				numbers = "  %s (max %s)" % [str(snappedf(item.value, 0.001)), str(item.get("limit"))]
			var found: Array = []
			if status == "fail":
				found = spans.search_all(detail)
			if found.is_empty():
				out.append({"text": head + numbers, "tip": detail, "status": status, "from": -1, "to": -1, "name": name})
				continue
			for m: RegExMatch in found:
				var from := int(m.get_string(1) if m.get_string(1) != "" else m.get_string(3))
				var to := int(m.get_string(2)) if m.get_string(2) != "" else from
				var label := "f. %d" % from if to == from else "f. %d-%d" % [from, to]
				out.append({"text": "%s  → %s%s" % [head, label, numbers], "tip": detail, "status": status,
						"from": from, "to": to, "name": name})
	return out
