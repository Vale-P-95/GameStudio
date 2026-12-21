## The playtest stopwatch of the first quarter hour (I-96;
## design/levels/stillmere/onboarding-15-minuti.md, section 7). Notes when
## the tester writes the first line, lands the first parry, is first beaten
## and catalogues, and how long each fight lasts from the first lock-on to
## the creature yielding. Writes a JSON file after every event and shows a
## small clock. On only with the `--playtest` user argument.
class_name PlaytestStopwatch
extends CanvasLayer

## Folder for the session files. Injected in tests.
@export var folder: String = "user://playtest"
## Shows the mm:ss clock in the corner.
@export var show_clock := true

## Event name to seconds since the start (first time only).
var events: Dictionary[String, float] = {}
## Fights: creature id to {"start": s, "end": s}.
var fights: Dictionary[String, Dictionary] = {}
var elapsed := 0.0

var _file: String
var _clock: Label


## True if this run was started with `--playtest`.
static func requested() -> bool:
	return OS.get_cmdline_user_args().has("--playtest")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 30
	_file = folder.path_join("session_%d.json" % int(Time.get_unix_time_from_system()))
	Events.page_line_unlocked.connect(_on_page_line)
	Events.creature_catalogued.connect(_on_catalogued)
	Events.creature_yielded.connect(_on_yielded)
	Events.lock_on_changed.connect(_on_lock_on)
	GameSession.onboarding.first_parry.connect(mark.bind("first_parry"))
	GameSession.onboarding.first_defeat.connect(mark.bind("first_defeat"))
	if show_clock:
		_clock = Label.new()
		_clock.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		_clock.position += Vector2(-110, 12)
		_clock.add_theme_color_override("font_color", UiPalette.GRAPHITE)
		add_child(_clock)


func _process(delta: float) -> void:
	if get_tree().paused:
		return
	elapsed += delta
	if _clock != null:
		_clock.text = "%02d:%02d" % [int(elapsed) / 60, int(elapsed) % 60]


## Notes `event_name` the first time it happens and saves.
func mark(event_name: String) -> void:
	if events.has(event_name):
		return
	events[event_name] = snappedf(elapsed, 0.1)
	save()


## Seconds a fight lasted, or -1 if it has not ended.
func fight_time(creature_id: String) -> float:
	var fight: Dictionary = fights.get(creature_id, {})
	if not fight.has("end"):
		return -1.0
	return float(fight["end"]) - float(fight["start"])


## Writes the session file. Returns the file error.
func save() -> Error:
	DirAccess.make_dir_recursive_absolute(folder)
	var file := FileAccess.open(_file, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"events": events, "fights": fights}, "\t"))
	return OK


## Path of this session's file.
func file_path() -> String:
	return _file


func _on_page_line(_creature_id: StringName, _line_id: StringName) -> void:
	mark("first_page_line")


func _on_catalogued(_creature_id: StringName) -> void:
	mark("first_catalogue")


func _on_lock_on(target: Node3D) -> void:
	var data: CreatureData = target.get("data") if target != null else null
	if data == null or fights.has(String(data.id)):
		return
	fights[String(data.id)] = {"start": snappedf(elapsed, 0.1)}


func _on_yielded(creature_id: StringName) -> void:
	var fight: Dictionary = fights.get(String(creature_id), {})
	if fight.is_empty() or fight.has("end"):
		return
	fight["end"] = snappedf(elapsed, 0.1)
	save()
