class_name ErrorLog
extends Logger
## Test paytida Godot chiqargan xatolarni yig'adi.
## Kod xato bilan to'xtab qolsa, test «o'tdi» bo'lib ko'rinmasligi uchun kerak.

var _messages: Array[String] = []
# Godot bu funksiyani bir vaqtda bir nechta oqimdan chaqirishi mumkin.
var _mutex := Mutex.new()


func _log_error(
	_function: String,
	file: String,
	line: int,
	code: String,
	rationale: String,
	_editor_notify: bool,
	error_type: int,
	_script_backtraces: Array[ScriptBacktrace]
) -> void:
	if error_type == ERROR_TYPE_WARNING:
		return
	var reason := code if rationale.is_empty() else rationale
	_mutex.lock()
	_messages.append("%s (%s:%d)" % [reason, file, line])
	_mutex.unlock()


## Yig'ilgan xatolarni qaytaradi va ro'yxatni bo'shatadi.
func take_messages() -> Array[String]:
	_mutex.lock()
	var messages := _messages
	_messages = []
	_mutex.unlock()
	return messages
