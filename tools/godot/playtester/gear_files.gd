## The written side of what Wren wears and carries: do the catalogues load, does everything they
## name exist, has it words in both languages, and does the game ever give it to her?
## Reads files only. The worn side is in gear_survey.gd, which goes on from here.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const ErrorEar := preload("res://tools/godot/playtester/error_ear.gd")
const SOURCE := "res://src"
## The furniture of the houses says here what can be taken from it.
const ASSETS := "res://assets"
const RESOURCES := "res://src/resources/"
const STARTING_STATS := RESOURCES + "player/player_stats.tres"
## Folder of each catalogue, what a row of it is called in the report, and whether the game shows
## the name of its things: those of the clothes and the blows are only for who makes the game.
const CATALOGUES: Array[Array] = [
	["equipment/outfits", "abito", false],
	["equipment/accessories", "accessorio", false],
	["equipment/wear", "usura del cappotto", false],
	["weapons", "arma", true],
	["weapons/regional", "arma regionale", true],
	["weapons/families", "famiglia di armi", false],
	["weapons/moves", "mossa", false],
	["weapons/parts", "parte d'arma", true],
	["weapons/grafts", "innesto", false],
	["ammo", "munizione", true],
	["tools", "strumento rapido", true],
	["consumables", "consumabile", true],
	["materials", "materiale", true],
]
## Catalogues whose things are also given by their id alone. The ids of the others ("water",
## "blade") are common words: those things count only when a file names their path.
const GIVEN_BY_ID: Array[String] = [
	"weapons",
	"weapons/regional",
	"weapons/parts",
	"weapons/grafts",
	"ammo",
	"consumables",
	"materials"
]
const LANGUAGES: Array[String] = ["en", "it"]
## A name that is a key and not words of its own: shown raw when nobody translated it.
const KEY_PATTERN := "^[A-Z0-9_]+(\\.[A-Z0-9_]+)+$"
## Written at the top of a file that Git LFS never downloaded.
const POINTER_MARK := "version https://git-lfs"
const TEXT_FILES: Array[String] = ["gd", "tscn", "tres", "json", "dialogue"]
const DATA_FILES: Array[String] = ["tscn", "json"]
const TEXT_ASSETS: Array[String] = ["gd", "tscn", "tres", "gdshader", "gdshaderinc"]
## Never seen by the player: the screen to try clothes on and the test grounds.
const WORKSHOPS: Array[String] = ["/customization/", "/test_range/"]
## The first land: the bench only offers the recipes of this one.
const BENCH_LAND := 1

## How many things of each kind were looked at.
var totals := {}

var _book: FindingBook
var _ear := ErrorEar.new()
## Catalogue folder -> {file path: resource}.
var _catalogues := {}
var _seen_files := {}
var _keys := RegEx.create_from_string(KEY_PATTERN)
## The thing under test, for the errors heard meanwhile.
var _now := ""
var _given := {}


func _init(book: FindingBook) -> void:
	_book = book


## All that needs no player.
func read_files() -> void:
	_check_class_names()
	_load_catalogues()
	_given = _things_given()
	_check_names()
	_check_links()
	_check_recipes()
	_check_sounds()
	_report_not_given()


# ---- What is written in the files ----


## Two scripts with one class_name: the game may take either, and often opens with neither.
func _check_class_names() -> void:
	var owners := {}
	var named := RegEx.create_from_string("(?m)^class_name\\s+(\\w+)")
	for path in _files_under(SOURCE, ["gd"]):
		var found := named.search(FileAccess.get_file_as_string(path))
		if found == null:
			continue
		_count("classi")
		var id := found.get_string(1)
		if owners.has(id):
			_say(
				"classe doppia",
				FindingBook.Severity.CRITICAL,
				id,
				"Due script hanno lo stesso nome %s: %s e %s." % [id, owners[id], path]
			)
		else:
			owners[id] = path


func _load_catalogues() -> void:
	for row: Array in CATALOGUES:
		var folder := RESOURCES + String(row[0])
		var things := {}
		var ids := {}
		for file in DirAccess.get_files_at(folder):
			if file.get_extension() != "tres":
				continue
			var path := folder.path_join(file)
			_now = path
			_count(row[1])
			_check_files_of(path, path)
			var thing := load(path)
			if thing == null or thing.get_script() == null:
				_say(
					"non si carica",
					FindingBook.Severity.SERIOUS,
					path,
					"%s non si carica." % _called(path)
				)
				continue
			things[path] = thing
			var id := _id_of(thing, path)
			if ids.has(id):
				_say(
					"identificativo doppio",
					FindingBook.Severity.SERIOUS,
					path,
					"%s e %s hanno lo stesso identificativo %s." % [path, ids[id], id]
				)
			ids[id] = path
		_catalogues[row[0]] = things
	_hear()


## Every file that `path` uses, down to the pictures: there, and really downloaded.
func _check_files_of(path: String, user: String) -> void:
	if _seen_files.has(path):
		return
	_seen_files[path] = true
	_count("file collegati")
	if not ResourceLoader.exists(path):
		_say(
			"file mancante",
			FindingBook.Severity.SERIOUS,
			path,
			"%s usa un file che non c'è: %s." % [_called(user), path]
		)
		return
	if not TEXT_ASSETS.has(path.get_extension()) and _is_pointer(path):
		_say(
			"file mai scaricato",
			FindingBook.Severity.SERIOUS,
			path,
			"%s usa %s, che è solo un segnaposto di Git LFS." % [_called(user), path]
		)
	if path.get_extension() == "gd":
		return
	for link in ResourceLoader.get_dependencies(path):
		var target := link.get_slice("::", link.get_slice_count("::") - 1)
		if target.begins_with("res://"):
			_check_files_of(target, user)


static func _is_pointer(path: String) -> bool:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return false
	return file.get_buffer(POINTER_MARK.length()).get_string_from_ascii() == POINTER_MARK


## Names without words. Only of what the player can get, and only where the game shows them.
func _check_names() -> void:
	for row: Array in CATALOGUES:
		var untold := {}
		for path: String in _catalogues[row[0]]:
			var thing: Resource = _catalogues[row[0]][path]
			var text := _name_of(thing)
			_count("nomi")
			var is_key := _keys.search(text) != null
			if not is_key and (not row[2] or not _given.has(path)):
				continue
			if text == "":
				_say(
					"senza nome",
					FindingBook.Severity.MEDIUM,
					path,
					"%s non ha un nome." % _called(path)
				)
				continue
			if not _given.has(path):
				_say_raw_key(path, text)
				continue
			for language in _languages_without(text):
				untold.get_or_add(language, []).append(text)
		for language: String in untold:
			_say(
				"nome non tradotto",
				FindingBook.Severity.MEDIUM,
				"%s, %s" % [row[1], language],
				(
					"Nomi senza testo in «%s» (%s, %d): %s."
					% [language, row[1], untold[language].size(), ", ".join(untold[language])]
				)
			)


## A name nobody wrote, of a thing that Wren cannot have yet: it waits for the day she can.
func _say_raw_key(path: String, text: String) -> void:
	var missing := _languages_without(text)
	if not missing.is_empty():
		_say(
			"nome non tradotto",
			FindingBook.Severity.MINOR,
			path,
			(
				"%s, oggi non ottenibile, si chiamerebbe «%s»: manca il testo in %s."
				% [_called(path), text, ", ".join(missing)]
			)
		)


## The languages where `text` would be shown as it is written in the file. English words are
## their own English translation; a key is a translation in no language.
func _languages_without(text: String) -> Array[String]:
	var out: Array[String] = []
	var is_key := _keys.search(text) != null
	for language in LANGUAGES:
		if language == "en" and not is_key:
			continue
		var told := _translated(text, language)
		if told == "" or (is_key and told == text):
			out.append(language)
	return out


static func _translated(text: String, language: String) -> String:
	for page in TranslationServer.find_translations(language, false):
		var told := String(page.get_message(text))
		if told != "":
			return told
	return ""


## Ids that one thing names of another: recipes, charges of the tools, shots, goods, bundles.
func _check_links() -> void:
	var items := ItemCatalog.new()
	for tool: QuickToolData in _catalogues["tools"].values():
		_check_item(items.get_consumable(tool.consumable_id), tool.id, tool.consumable_id)
	for ammo: SlingAmmoData in _catalogues["ammo"].values():
		# A bow keeps its own count of the shots: only the pouch of the sling asks the stores.
		if ammo.is_limited() and not _is_for_bow(ammo):
			_check_item(items.get_consumable(ammo.consumable_id), ammo.id, ammo.consumable_id)
	for item: ConsumableData in _catalogues["consumables"].values():
		for id: StringName in item.recipe:
			_check_item(items.get_material(id), item.id, id)
	for weapon: Weapon in _all_weapons():
		var wrong := weapon.validate()
		if not wrong.is_empty():
			_say(
				"arma montata male",
				FindingBook.Severity.SERIOUS,
				weapon.resource_path,
				"%s: %s." % [weapon.display_name, ", ".join(wrong)]
			)
	for land: String in WeaponFindsData.table()["lands"]:
		for id: String in WeaponFindsData.land(land).get("bundle", {}):
			_check_item(items.get_material(StringName(id)), "dono di " + land, id)
		for id in WeaponFindsData.sources(land):
			_check_item(WeaponFindsData.weapon(id), "armi di " + land, id)


func _is_for_bow(ammo: SlingAmmoData) -> bool:
	return _catalogues["weapons/families"].values().any(
		func(family: WeaponFamily) -> bool: return family.ammo.has(ammo)
	)


func _check_item(found: Resource, user: String, id: String) -> void:
	_count("collegamenti")
	if found == null:
		_say(
			"collegamento rotto",
			FindingBook.Severity.SERIOUS,
			"%s, %s" % [user, id],
			"«%s» nomina «%s», che non esiste." % [user, id]
		)


## Things of the bench that ask for a material nobody ever finds.
func _check_recipes() -> void:
	for path: String in _catalogues["consumables"]:
		var item: ConsumableData = _catalogues["consumables"][path]
		if item.recipe.is_empty() or item.land > BENCH_LAND:
			continue
		_count("ricette del banco")
		var lost := item.recipe.keys().filter(
			func(id: StringName) -> bool:
				return not _given.has(RESOURCES + "materials/%s.tres" % id)
		)
		if not lost.is_empty():
			_say(
				"ricetta impossibile",
				FindingBook.Severity.MEDIUM,
				path,
				(
					"Il banco propone %s, ma nel gioco non si trova: %s."
					% [_called(path), ", ".join(lost)]
				)
			)


## The sounds of Wren's hands, weapons and finds.
func _check_sounds() -> void:
	for sound: StringName in PlayerSounds.TAKES:
		for i in PlayerSounds.TAKES[sound]:
			_check_sound(PlayerSounds.DIR % [sound, i + 1])
	for moments: Dictionary in PlayerSounds.WEAPON_SOUNDS.values():
		for sound: StringName in moments.values():
			_check_sound((PlayerSounds.WEAPON_DIR % sound) % 1)
	for kind: String in Gathering.TAKES:
		for i in Gathering.TAKES[kind]:
			_check_sound(Gathering.PICK_SOUND % [kind, i + 1])


func _check_sound(path: String) -> void:
	_count("suoni")
	var stream: AudioStream = null
	if ResourceLoader.exists(path) and not _is_pointer(path):
		stream = load(path) as AudioStream
	if stream == null or stream.get_length() <= 0.0:
		_say(
			"suono mancante",
			FindingBook.Severity.SERIOUS,
			path,
			"Il suono %s manca o è vuoto." % path
		)


# ---- What the player can get ----


## Paths of the things that something in the game gives: named by a scene, a script or a table,
## made at the bench, filled at a rest, or part of a thing that is given.
func _things_given() -> Dictionary:
	var words := ""
	for path in _files_under(SOURCE, TEXT_FILES) + _files_under(ASSETS, DATA_FILES):
		if WORKSHOPS.any(func(part: String) -> bool: return path.contains(part)):
			continue
		if not (path.begins_with(RESOURCES) and path.get_extension() == "tres"):
			words += FileAccess.get_file_as_string(path)
	var out := {}
	# Wren starts with what is in her stats.
	_follow(STARTING_STATS, out)
	for folder: String in _catalogues:
		for path: String in _catalogues[folder]:
			var thing: Resource = _catalogues[folder][path]
			var id := _id_of(thing, path)
			var file := path.get_file().get_basename()
			var by_id := words.contains('"%s"' % id) or words.contains('"%s"' % file)
			var named := words.contains(path) or (by_id and GIVEN_BY_ID.has(folder))
			# The belt offers every tool of its folder.
			if named or folder == "tools" or _is_made(thing):
				_follow(path, out)
	return out


static func _is_made(thing: Resource) -> bool:
	var item := thing as ConsumableData
	if item == null:
		return false
	if item.refill == ConsumableData.Refill.FREE_AT_REST:
		return true
	return not item.recipe.is_empty() and item.land <= BENCH_LAND


static func _follow(path: String, into: Dictionary) -> void:
	if into.has(path):
		return
	into[path] = true
	for link in ResourceLoader.get_dependencies(path):
		var target := link.get_slice("::", link.get_slice_count("::") - 1)
		if target.begins_with(RESOURCES) and target.get_extension() == "tres":
			_follow(target, into)


## One line for all of it: made, but out of reach.
func _report_not_given() -> void:
	var parts: PackedStringArray = []
	var all := 0
	for row: Array in CATALOGUES:
		var names: Array = (
			_catalogues[row[0]]
			. keys()
			. filter(func(path: String) -> bool: return not _given.has(path))
			. map(func(path: String) -> String: return path.get_file().get_basename())
		)
		if not names.is_empty():
			parts.append("%s (%d): %s" % [row[1], names.size(), ", ".join(names)])
			all += names.size()
	totals["non ottenibili"] = all
	if all > 0:
		_say(
			"mai dato al giocatore",
			FindingBook.Severity.MINOR,
			"tutti",
			(
				"%d cose fatte che nessuna scena, negozio, ricetta o ritrovamento dà a Wren. %s."
				% [all, "; ".join(parts)]
			)
		)


# ---- Small tools ----


## The things are tried on a bare floor: their place says nothing, so each is said once.
func _say(kind: String, severity: FindingBook.Severity, subject: String, text: String) -> void:
	_book.add(kind, severity, Vector3.ZERO, subject, text, {}, true)


## The errors heard since the last call, with the first thing that was being tried. What they
## break to the eye has a line of its own; those of things out of reach can wait.
func _hear() -> void:
	for line in _ear.take():
		if line["warning"]:
			continue
		var words: String = line["text"].strip_edges()
		var is_rare := _now.begins_with(RESOURCES) and not _given.has(_now)
		_say(
			"errore nel registro",
			FindingBook.Severity.MINOR if is_rare else FindingBook.Severity.MEDIUM,
			"%s, %s" % [words, line["from"]],
			"%s, da %s, sentito provando %s." % [words, line["from"], _called(_now)]
		)


func _count(kind: String) -> void:
	totals[kind] = totals.get(kind, 0) + 1


## How the report calls the thing of `path`: its file, without folders.
static func _called(path: String) -> String:
	return "«%s»" % path.get_file().get_basename() if path.begins_with("res://") else "«%s»" % path


static func _id_of(thing: Resource, path: String) -> StringName:
	var id: Variant = thing.get(&"id")
	return id if id is StringName and id != &"" else StringName(path.get_file().get_basename())


static func _name_of(thing: Resource) -> String:
	if thing is SlingAmmoData:
		return (thing as SlingAmmoData).name_key
	var text: Variant = thing.get(&"display_name")
	return text if text is String else ""


static func _json(path: String) -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return data if data is Dictionary else {}


static func _files_under(folder: String, kinds: Array) -> PackedStringArray:
	var out: PackedStringArray = []
	for file in DirAccess.get_files_at(folder):
		if kinds.has(file.get_extension()):
			out.append(folder.path_join(file))
	for inner in DirAccess.get_directories_at(folder):
		out.append_array(_files_under(folder.path_join(inner), kinds))
	return out


func _all_weapons() -> Array:
	return _catalogues["weapons"].values() + _catalogues["weapons/regional"].values()
