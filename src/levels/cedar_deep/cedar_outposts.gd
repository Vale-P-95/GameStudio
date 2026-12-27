## The small nuclei hidden among the cedars (approved boards of 24/12). Each one lives in its
## own file under `data/outposts/`, so that who builds one never touches the files of another.
## A file may carry `kinds` (object catalogue), `objects`, `paths`, `trodden`, `lamps`,
## `smokes`, `puddles`, `pois` (the same shapes as in the layout), `springs` (still water as
## [x, y, z, radius]) and `earth`, `sawdust` (patches of
## ground as [x, z, full radius, soft border]). `scatter_base` says what is new since the forest was
## sown, so that the rest of it stays where it was (see ScatterHistory). Pure data, no nodes.
class_name CedarOutposts
extends RefCounted

const DIR := "res://src/levels/cedar_deep/data/outposts/"
const LISTS: Array[String] = ["objects", "trodden", "lamps", "smokes", "puddles", "pois", "springs"]
const PAINTS: Array[String] = ["earth", "sawdust"]
## Where the merged object catalogue is left, inside the layout data.
const KINDS_KEY := "outpost_kinds"


## Adds every outpost file of `dir` to the layout data, in the order of the file names.
## A file that is not a JSON object is reported and left out.
static func merge_into(data: Dictionary, dir: String = DIR) -> void:
	var files := Array(DirAccess.get_files_at(dir))
	files.sort()
	for file: String in files:
		if file.get_extension() != "json":
			continue
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(file)))
		if parsed is Dictionary:
			merge(data, parsed)
		else:
			push_warning("CedarOutposts: %s is not a JSON object" % file)


## Adds one outpost to the layout data. A path whose name is taken is reported and skipped.
static func merge(data: Dictionary, outpost: Dictionary) -> void:
	for key: String in LISTS:
		data[key] = data.get(key, []) + outpost.get(key, [])
	var yard: Dictionary = data.get("yard_paint", {})
	for key: String in PAINTS:
		yard[key] = yard.get(key, []) + outpost.get(key, [])
	data["yard_paint"] = yard
	var paths: Dictionary = data.get("paths", {})
	var added: Dictionary = outpost.get("paths", {})
	for key: String in added:
		if paths.has(key):
			push_warning("CedarOutposts: path %s already exists" % key)
			continue
		paths[key] = added[key]
	data["paths"] = paths
	var kinds: Dictionary = data.get(KINDS_KEY, {})
	kinds.merge(outpost.get("kinds", {}), true)
	data[KINDS_KEY] = kinds
	var sown: Dictionary = data.get("scatter_base", {})
	var later: Dictionary = outpost.get("scatter_base", {})
	for key: String in later:
		sown[key] = sown.get(key, []) + later[key]
	if not sown.is_empty():
		data["scatter_base"] = sown
