## Main against a branch, with one command: starts `view_bench` in the two copies of the game in
## turn, at 1080p and at QHD, for some rounds, and writes one table with the verdict and the
## pictures side by side. Needs only Godot.
##
## Usage: godot --headless --path . --script res://tools/godot/playtester/compare_views.gd \
##   -- <main folder> <branch folder> <land> <out folder> [views=a,b] [rounds=2] \
##   [sizes=1920x1080,2560x1440]
## Exit code 0 when every view passes, 1 when one does not, 2 when a measure is missing.
extends SceneTree

const SIZES: Array[String] = ["1920x1080", "2560x1440"]
## Limit of the card for a frame, and what a branch may add in QHD where main is over it already.
const BUDGET_MS := 16.7
const QHD_MARGIN := 0.8
const DIFFERENCE_GAIN := 6.0
## A copy of the game that has not answered after this many minutes is closed.
const LIMIT_MINUTES := 20.0


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	if words.size() < 4:
		printerr("usage: -- <main folder> <branch folder> <land> <out folder> [views=] [rounds=]")
		quit(2)
		return
	var views := ""
	var rounds := 2
	var sizes: Array[String] = SIZES.duplicate()
	for word in words:
		if word.begins_with("views="):
			views = word.trim_prefix("views=")
		elif word.begins_with("rounds="):
			rounds = maxi(int(word.trim_prefix("rounds=")), 1)
		elif word.begins_with("sizes="):
			sizes.assign(word.trim_prefix("sizes=").split(",", false))
	var out := ProjectSettings.globalize_path(words[3])
	var lines := PackedStringArray(["# %s: ramo contro main\n" % words[2]])
	var passed := true
	for size in sizes:
		var sides: Array[Array] = [[], []]
		for i in rounds:
			for side in 2:
				var folder := "%s/%s/%s_%d" % [out, size, ["main", "ramo"][side], i + 1]
				var measure := _run(words[side], words[2], folder, size, views)
				if measure.is_empty():
					printerr("no measure from %s at %s" % [words[side], size])
					quit(2)
					return
				sides[side].append(measure)
		passed = _table(lines, size, sides[0], sides[1]) and passed
		_pictures("%s/%s" % [out, size], sides[1][0]["views"].keys())
	lines.append("\n**%s**" % ("PASSA" if passed else "NON PASSA"))
	var text := "\n".join(lines) + "\n"
	var file := FileAccess.open(out + "/confronto.md", FileAccess.WRITE)
	file.store_string(text)
	file.close()
	print(text)
	quit(0 if passed else 1)


func _run(game: String, land: String, folder: String, size: String, views: String) -> Dictionary:
	DirAccess.make_dir_recursive_absolute(folder)
	var words := ["--path", game, "--resolution", size, "--disable-vsync"]
	words.append_array(
		["res://tools/godot/playtester/view_bench.tscn", "--", land, folder, "size=" + size]
	)
	if views != "":
		words.append(views)
	print("measuring ", folder)
	var answer := folder + "/views.json"
	# The numbers of an older run must not stand in for these.
	if FileAccess.file_exists(answer):
		DirAccess.remove_absolute(answer)
	var game_id := OS.create_process(OS.get_executable_path(), words)
	if game_id <= 0:
		return {}
	var began := Time.get_ticks_msec()
	while OS.is_process_running(game_id):
		OS.delay_msec(500)
		if Time.get_ticks_msec() - began > LIMIT_MINUTES * 60000.0:
			printerr("closed after %d minutes: %s" % [LIMIT_MINUTES, folder])
			OS.kill(game_id)
			return {}
	if OS.get_process_exit_code(game_id) != 0 or not FileAccess.file_exists(answer):
		return {}
	var measure: Variant = JSON.parse_string(FileAccess.get_file_as_string(answer))
	if not measure is Dictionary:
		return {}
	var real: Array = measure["size"]
	if "%dx%d" % [real[0], real[1]] != size:
		printerr("asked for %s, the picture is %d x %d" % [size, real[0], real[1]])
		return {}
	return measure


func _table(lines: PackedStringArray, size: String, main: Array, branch: Array) -> bool:
	var real: Array = branch[0]["size"]
	lines.append(
		"\n## %s (immagine vera %d × %d, %s)\n" % [size, real[0], real[1], branch[0]["card"]]
	)
	lines.append(
		(
			"| Vista | main ms (p95) | ramo ms (p95) | Differenza | Rumore di main "
			+ "| Chiamate | Memoria video | Verdetto |"
		)
	)
	lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
	var passed := true
	for view: String in branch[0]["views"]:
		if not main[0]["views"].has(view):
			lines.append("| %s | non c'è | | | | | | vista nuova |" % view)
			continue
		var before := _mean(main, view, "gpu")
		var after := _mean(branch, view, "gpu")
		var times := main.map(func(m: Dictionary) -> float: return m["views"][view]["gpu"])
		var good := verdict(before, after, int(size.get_slice("x", 1)) > 1080)
		passed = passed and good
		(
			lines
			. append(
				(
					"| %s | %.2f (%.2f) | %.2f (%.2f) | %+.2f | %.2f | %d → %d | %.2f → %.2f GB | %s |"
					% [
						view,
						before,
						_mean(main, view, "gpu_p95"),
						after,
						_mean(branch, view, "gpu_p95"),
						after - before,
						float(times.max()) - float(times.min()),
						_mean(main, view, "draws"),
						_mean(branch, view, "draws"),
						_mean(main, view, "video_gb"),
						_mean(branch, view, "video_gb"),
						"passa" if good else "NON passa",
					]
				)
			)
		)
	return passed


## The rule of the measures: under the budget; in QHD, where main is over it already, no more
## than QHD_MARGIN on top of main.
static func verdict(main_ms: float, branch_ms: float, qhd: bool) -> bool:
	if branch_ms < BUDGET_MS:
		return true
	return qhd and main_ms >= BUDGET_MS and branch_ms <= main_ms + QHD_MARGIN


func _mean(rounds: Array, view: String, key: String) -> float:
	var sum := 0.0
	for measure: Dictionary in rounds:
		sum += float(measure["views"][view][key])
	return sum / rounds.size()


## For each view: main, branch, and their difference made stronger, in one picture.
func _pictures(folder: String, views: Array) -> void:
	for view: String in views:
		var before := Image.load_from_file("%s/main_1/%s.png" % [folder, view])
		var after := Image.load_from_file("%s/ramo_1/%s.png" % [folder, view])
		if before == null or after == null:
			continue
		var size := Vector2i(960, 540)
		var sheet := Image.create(size.x * 3, size.y, false, Image.FORMAT_RGB8)
		for picture: Image in [before, after]:
			picture.resize(size.x, size.y, Image.INTERPOLATE_BILINEAR)
			picture.convert(Image.FORMAT_RGB8)
		var a := before.get_data()
		var b := after.get_data()
		var gap := PackedByteArray()
		gap.resize(a.size())
		for i in a.size():
			gap[i] = mini(int(absi(a[i] - b[i]) * DIFFERENCE_GAIN), 255)
		var shown := Image.create_from_data(size.x, size.y, false, Image.FORMAT_RGB8, gap)
		var part := Rect2i(Vector2i.ZERO, size)
		sheet.blit_rect(before, part, Vector2i.ZERO)
		sheet.blit_rect(after, part, Vector2i(size.x, 0))
		sheet.blit_rect(shown, part, Vector2i(size.x * 2, 0))
		sheet.save_jpg("%s/%s_confronto.jpg" % [folder, view], 0.88)
