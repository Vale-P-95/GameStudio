## Listens to every error and warning of the engine and of the scripts while the playtester runs.
## The engine may call it from any thread: the lines wait here until the walk picks them up.
extends Logger

var _lines: Array[Dictionary] = []
var _lock := Mutex.new()


func _log_error(
	function: String,
	file: String,
	line: int,
	code: String,
	rationale: String,
	_editor_notify: bool,
	error_type: int,
	backtraces: Array[ScriptBacktrace]
) -> void:
	var where := "%s:%d (%s)" % [file, line, function]
	for trace in backtraces:
		if trace.get_frame_count() > 0:
			var script := trace.get_frame_file(0).trim_prefix("res://")
			where = "%s:%d (%s)" % [script, trace.get_frame_line(0), trace.get_frame_function(0)]
			break
	_lock.lock()
	(
		_lines
		. append(
			{
				"text": rationale if rationale != "" else code,
				"from": where,
				"warning": error_type == ERROR_TYPE_WARNING,
			}
		)
	)
	_lock.unlock()


## The errors heard since the last call.
func take() -> Array[Dictionary]:
	_lock.lock()
	var out := _lines
	_lines = []
	_lock.unlock()
	return out
