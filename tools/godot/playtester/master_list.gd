## One list of the defects of the whole game out of the reports of the single rounds: the worst
## first, the same defect told once with all its places. Writes `elenco.json`, `elenco.md` and
## `elenco.html`, a single file with the photos inside.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const ReportWriter := preload("res://tools/godot/playtester/report_writer.gd")

## Places written out for a defect that repeats; the others stay in the report of the land.
const PLACES := 6
## Photos on the page for a defect that repeats.
const PHOTOS := 2
const LAND_NAMES := {
	"stillmere": "Stillmere",
	"cedar_deep": "Cedar Deep",
	"hollow_plains": "Hollow Plains",
	"eight_vales": "Eight Vales",
	"scrivenhold": "Scrivenhold",
	"narrows": "The Narrows",
	"floe": "Floe",
	"sentina": "La Sentina",
	"gear": "Wren, armi e oggetti",
	"creatures": "Creature",
}


## Reads `resoconto.json` in every folder and writes the list in `out`. Exit code: 1 when a
## report is missing, because a list with a hole looks like a game without defects.
static func write(out: String, folders: PackedStringArray) -> int:
	var runs: Array[Dictionary] = []
	for folder in folders:
		var run: Variant = JSON.parse_string(
			FileAccess.get_file_as_string(folder.path_join("resoconto.json"))
		)
		if not run is Dictionary:
			printerr("playtester: no report in ", folder)
			return 1
		run["folder"] = folder
		runs.append(run)
	var rows := rows_of(runs)
	DirAccess.make_dir_recursive_absolute(out)
	_store(out.path_join("elenco.json"), JSON.stringify(rows, "  "))
	_store(out.path_join("elenco.md"), to_markdown(rows, runs))
	_store(out.path_join("elenco.html"), to_html(rows, runs))
	print("playtester: ", headline(rows))
	return 0


## The rows of the list, numbered from 1 in "id". Defects of the same kind about the same thing
## are one row for each land; those that belong to no place are one row for the whole game.
static func rows_of(runs: Array[Dictionary]) -> Array[Dictionary]:
	var rows: Dictionary[String, Dictionary] = {}
	for run in runs:
		for finding: Dictionary in run["findings"]:
			var everywhere: bool = _nowhere(finding)
			var key := "%s|%s|%d" % [finding["kind"], finding["subject"], finding["severity"]]
			if not everywhere:
				key = "%s|%s" % [run["land"], key]
			if not rows.has(key):
				rows[key] = {
					"kind": finding["kind"],
					"severity": int(finding["severity"]),
					"subject": finding["subject"],
					"text": finding["text"],
					"lands": [],
					"places": [],
					"photos": [],
					"count": 0,
				}
			var row := rows[key]
			if not row["lands"].has(run["land"]):
				row["lands"].append(run["land"])
			row["count"] += int(finding["count"])
			if not everywhere:
				row["places"].append(finding["at"])
			if finding.has("photo"):
				row["photos"].append(String(run["folder"]).path_join(finding["photo"]))
	var out: Array[Dictionary] = rows.values()
	out.sort_custom(_worse)
	for i in out.size():
		out[i]["id"] = i + 1
	return out


## "12 difetti diversi: 1 critici, …": the first thing to read.
static func headline(rows: Array[Dictionary]) -> String:
	var counts: Array[int] = [0, 0, 0, 0]
	for row in rows:
		counts[row["severity"]] += 1
	return (
		"%d difetti diversi: %d critici, %d gravi, %d medi, %d lievi."
		% [rows.size(), counts[0], counts[1], counts[2], counts[3]]
	)


static func to_markdown(rows: Array[Dictionary], runs: Array[Dictionary]) -> String:
	var out := PackedStringArray(["# Elenco unico dei difetti\n", headline(rows) + "\n"])
	out.append("Controllati: %s.\n" % _checked(runs))
	var severity := -1
	for row in rows:
		if row["severity"] != severity:
			severity = row["severity"]
			out.append("\n## %s\n" % FindingBook.SEVERITY_NAMES[severity].capitalize())
			out.append("| N. | Dove | Tipo | Cosa succede | Posizioni (x, y, z) |")
			out.append("| --- | --- | --- | --- | --- |")
		var cells := [
			row["id"], _lands(row), row["kind"], _cell(row["text"] + _times(row)), _places(row)
		]
		out.append("| %d | %s | %s | %s | %s |" % cells)
	return "\n".join(out) + "\n"


static func to_html(rows: Array[Dictionary], runs: Array[Dictionary]) -> String:
	var out := PackedStringArray(["<!DOCTYPE html><html lang='it'><meta charset='utf-8'>"])
	out.append("<meta name='viewport' content='width=device-width'>")
	out.append("<title>Elenco unico dei difetti</title><style>%s</style>" % ReportWriter.STYLE)
	out.append("<h1>Elenco unico dei difetti</h1><p><b>%s</b></p>" % headline(rows))
	out.append("<p>Controllati: %s.</p>" % _checked(runs).xml_escape())
	var severity := -1
	for row in rows:
		if row["severity"] != severity:
			severity = row["severity"]
			out.append("<h2>%s</h2>" % FindingBook.SEVERITY_NAMES[severity].capitalize())
		out.append("<div class='f' style='border-color:%s'>" % ReportWriter.COLORS[severity])
		out.append("<b>%d. %s, %s</b><br>" % [row["id"], _lands(row), row["kind"]])
		out.append(String(row["text"] + _times(row)).xml_escape())
		out.append("<br><span class='s'>%s</span>" % _places(row))
		for photo: String in row["photos"].slice(0, PHOTOS):
			var picture := FileAccess.get_file_as_bytes(photo)
			if not picture.is_empty():
				var inside := Marshalls.raw_to_base64(picture)
				out.append("<br><img alt='' src='data:image/jpeg;base64,%s'>" % inside)
		out.append("</div>")
	return "\n".join(out) + "</html>\n"


static func _nowhere(finding: Dictionary) -> bool:
	return (
		FindingBook.ANYWHERE.has(finding["kind"])
		or Vector3(finding["at"][0], finding["at"][1], finding["at"][2]) == Vector3.ZERO
	)


static func _worse(a: Dictionary, b: Dictionary) -> bool:
	if a["severity"] != b["severity"]:
		return a["severity"] < b["severity"]
	if a["count"] != b["count"]:
		return a["count"] > b["count"]
	return a["kind"] + a["subject"] < b["kind"] + b["subject"]


static func _checked(runs: Array[Dictionary]) -> String:
	var names: Array[String] = []
	for run in runs:
		var known := _name_of(run["land"])
		if not names.has(known):
			names.append(known)
	return ", ".join(names)


static func _lands(row: Dictionary) -> String:
	return ", ".join(row["lands"].map(_name_of))


static func _name_of(land: String) -> String:
	return LAND_NAMES.get(land, land)


static func _times(row: Dictionary) -> String:
	return " Visto %d volte." % row["count"] if row["count"] > 1 else ""


static func _places(row: Dictionary) -> String:
	var spots: Array = row["places"]
	if spots.is_empty():
		return "nessun posto preciso"
	var out: Array = spots.slice(0, PLACES).map(
		func(at: Array) -> String: return "(%.0f, %.0f, %.0f)" % at
	)
	if spots.size() > PLACES:
		out.append("e altri %d" % (spots.size() - PLACES))
	return "; ".join(out)


## A text that cannot break the row of a table.
static func _cell(text: String) -> String:
	return text.replace("|", "/").replace("\n", " ")


static func _store(path: String, text: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		push_error("playtester: cannot write %s" % path)
		return
	file.store_string(text)
	file.close()
