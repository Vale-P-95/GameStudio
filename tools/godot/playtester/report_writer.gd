## Writes what the playtester found in Italian, for Valerio and for the other sessions:
## `resoconto.json` for the tools, `resoconto.md` to read in a chat, `resoconto.html` with the map
## and the photos.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")

const COLORS: Array[String] = ["#b3261e", "#d9731a", "#b8960c", "#6b7a8f"]
const MAP_SIDE := 900.0
const STYLE := """
body{font:16px/1.5 Georgia,serif;background:#f4ecd8;color:#3a2e20;max-width:1100px;margin:2em auto;
padding:0 1em}h1,h2{font-weight:600}table{border-collapse:collapse;width:100%}td,th{padding:.35em
.6em;border-bottom:1px solid #cdbf9f;text-align:left;vertical-align:top}.f{border-left:6px solid;
padding:.4em 1em;margin:1.2em 0;background:#fbf6e9}.f img{max-width:100%;margin-top:.5em}
.s{font-size:.85em;color:#6d5d47}svg{background:#e9dfc4;width:100%;height:auto}
"""


## Writes the three files in `folder`. `run` holds land, facts, paths and findings.
static func write(folder: String, run: Dictionary) -> void:
	_store("%s/resoconto.json" % folder, JSON.stringify(run, "  "))
	_store("%s/resoconto.md" % folder, to_markdown(run))
	_store("%s/resoconto.html" % folder, to_html(run))


## One report out of those of the shares of a round: equal defects become one, the paths come
## together and what was walked and checked is added up. Exit code: 1 when a share is missing.
static func merge(folder: String, shares: PackedStringArray) -> int:
	var book := FindingBook.new()
	var whole := {"land": "", "totals": {}, "facts": [], "paths": {}, "findings": []}
	for share in shares:
		var text := FileAccess.get_file_as_string("%s/resoconto.json" % share)
		if text == "":
			printerr("playtester: no report in ", share)
			return 1
		var run: Dictionary = JSON.parse_string(text)
		whole["land"] = run["land"]
		(whole["paths"] as Dictionary).merge(run["paths"])
		_add_up(whole["totals"], run["totals"])
		for fact: Array in run["facts"]:
			if not (whole["facts"] as Array).has(fact):
				(whole["facts"] as Array).append(fact)
		for finding: Dictionary in run["findings"]:
			book.include(finding)
	whole["findings"] = book.ranked()
	DirAccess.make_dir_recursive_absolute(folder)
	write(folder, whole)
	print("playtester %s: %s" % [whole["land"], headline(whole)])
	return 0


static func to_markdown(run: Dictionary) -> String:
	var out := PackedStringArray()
	out.append("# Collaudo di %s\n" % run["land"])
	out.append(headline(run) + "\n")
	for fact: Array in _facts_of(run):
		out.append("- %s: %s" % [fact[0], fact[1]])
	var severity := -1
	for finding: Dictionary in run["findings"]:
		if int(finding["severity"]) != severity:
			severity = int(finding["severity"])
			out.append("\n## %s\n" % FindingBook.SEVERITY_NAMES[severity].capitalize())
			out.append("| N. | Tipo | Dove (x, y, z) | Cosa succede |\n| --- | --- | --- | --- |")
		out.append(
			(
				"| %d | %s | %s | %s |"
				% [finding["id"], finding["kind"], _place(finding), _text(finding)]
			)
		)
	return "\n".join(out) + "\n"


static func _add_up(sum: Dictionary, share: Dictionary) -> void:
	for key: String in share:
		if key == "paths":
			var names: Array = sum.get_or_add(key, [])
			names.append_array(
				(share[key] as Array).filter(func(way: String) -> bool: return not names.has(way))
			)
		else:
			sum[key] = float(sum.get(key, 0.0)) + float(share[key])


## What was done in the round, in words, and then the facts of the renderer.
static func _facts_of(run: Dictionary) -> Array:
	var out := []
	var totals: Dictionary = run.get("totals", {})
	if not totals.is_empty():
		var names: Array = totals["paths"]
		out = [
			["Sentieri percorsi nei due sensi", "%d (%s)" % [names.size(), ", ".join(names)]],
			["Strada fatta sui sentieri", "%.1f km" % totals["path_km"]],
			["Strada fatta fuori dai sentieri", "%.1f km" % totals["off_km"]],
			["Oggetti controllati", "%d" % totals["objects"]],
			["Copie non controllate, serve una scheda grafica", "%d" % totals["unseen"]],
			["Tempo di gioco", "%.0f minuti" % totals["play_minutes"]],
			["Durata del collaudo", "%.0f minuti" % totals["minutes"]],
		]
	return out + (run["facts"] as Array)


## "3 critici, 0 gravi…": the first thing to read.
static func headline(run: Dictionary) -> String:
	var counts: Array[int] = [0, 0, 0, 0]
	for finding: Dictionary in run["findings"]:
		counts[int(finding["severity"])] += 1
	return (
		"%d difetti: %d critici, %d gravi, %d medi, %d lievi."
		% [run["findings"].size(), counts[0], counts[1], counts[2], counts[3]]
	)


static func to_html(run: Dictionary) -> String:
	var out := PackedStringArray()
	out.append("<!DOCTYPE html><html lang='it'><meta charset='utf-8'>")
	out.append("<title>Collaudo di %s</title><style>%s</style>" % [run["land"], STYLE])
	out.append("<h1>Collaudo di %s</h1><p><b>%s</b></p><table>" % [run["land"], headline(run)])
	for fact: Array in _facts_of(run):
		out.append("<tr><th>%s</th><td>%s</td></tr>" % [fact[0], str(fact[1]).xml_escape()])
	out.append("</table>")
	if not (run["paths"] as Dictionary).is_empty():
		out.append("<h2>Mappa</h2>")
		out.append(_map(run))
	var severity := -1
	for finding: Dictionary in run["findings"]:
		if int(finding["severity"]) != severity:
			severity = int(finding["severity"])
			out.append("<h2>%s</h2>" % FindingBook.SEVERITY_NAMES[severity].capitalize())
		out.append(
			"<div class='f' id='d%d' style='border-color:%s'>" % [finding["id"], COLORS[severity]]
		)
		out.append("<b>%d. %s</b> " % [finding["id"], finding["kind"]])
		out.append(
			"<span class='s'>%s</span><br>%s" % [_place(finding), _text(finding).xml_escape()]
		)
		if finding.has("photo"):
			out.append("<br><img loading='lazy' src='%s'>" % finding["photo"])
		out.append("</div>")
	out.append("</html>")
	return "\n".join(out)


## The land from above: the paths in brown, the defects as numbered dots.
static func _map(run: Dictionary) -> String:
	var box := Rect2()
	var first := true
	for path: Array in run["paths"].values():
		for spot: Array in path:
			var point := Vector2(spot[0], spot[1])
			box = Rect2(point, Vector2.ZERO) if first else box.expand(point)
			first = false
	box = box.grow(30.0)
	var side := maxf(box.size.x, 1.0)
	var scale := MAP_SIDE / side
	var out := PackedStringArray()
	out.append("<svg viewBox='0 0 %.0f %.0f'>" % [MAP_SIDE, box.size.y * scale])
	for path_name: String in run["paths"]:
		var spots := PackedStringArray()
		for spot: Array in run["paths"][path_name]:
			var point := (Vector2(spot[0], spot[1]) - box.position) * scale
			spots.append("%.1f,%.1f" % [point.x, point.y])
		out.append(
			(
				(
					"<polyline points='%s' fill='none' stroke='#8a6d45' stroke-width='3'>"
					% " ".join(spots)
				)
				+ "<title>%s</title></polyline>" % path_name
			)
		)
	var dots: Array = run["findings"].duplicate()
	dots.reverse()
	for finding: Dictionary in dots:
		var at := (Vector2(finding["at"][0], finding["at"][2]) - box.position) * scale
		var color := COLORS[int(finding["severity"])]
		(
			out
			. append(
				(
					(
						"<a href='#d%d'><circle cx='%.1f' cy='%.1f' r='9' fill='%s'/>"
						% [finding["id"], at.x, at.y, color]
					)
					+ (
						"<text x='%.1f' y='%.1f' font-size='9' fill='#fff' text-anchor='middle'>%d</text></a>"
						% [at.x, at.y + 3.0, finding["id"]]
					)
				)
			)
		)
	out.append("</svg>")
	return "\n".join(out)


static func _place(finding: Dictionary) -> String:
	if finding["at"] == [0.0, 0.0, 0.0]:
		return "tutta la terra"
	return "%.0f, %.0f, %.0f" % [finding["at"][0], finding["at"][1], finding["at"][2]]


static func _text(finding: Dictionary) -> String:
	var text: String = finding["text"]
	if int(finding["count"]) > 1:
		text += " Visto %d volte." % finding["count"]
	return text


static func _store(path: String, text: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		push_error("playtester: cannot write %s" % path)
		return
	file.store_string(text)
	file.close()
