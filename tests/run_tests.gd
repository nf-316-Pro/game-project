extends Node
## tests/ papkasidagi test_*.gd fayllarini topib, ichidagi test_... funksiyalarini bajaradi.
##
## Godot'da: tests/run_tests.tscn ni oching va F6 bosing.
## Terminalda: godot --headless --path . res://tests/run_tests.tscn

const TESTS_DIR := "res://tests"

var _passed := 0
var _failed := 0
var _error_log := ErrorLog.new()


func _ready() -> void:
	OS.add_logger(_error_log)
	for file_name in DirAccess.get_files_at(TESTS_DIR):
		if file_name.begins_with("test_") and file_name.ends_with(".gd"):
			await _run_file(file_name)
	OS.remove_logger(_error_log)

	# Birorta ham test topilmasa, bu ham xato: tekshirilmagan kod yashil bo'lmasin.
	var is_ok := _failed == 0 and _passed > 0
	print("NATIJA: %s, o'tdi: %d, yiqildi: %d" % ["YASHIL" if is_ok else "QIZIL", _passed, _failed])
	get_tree().quit(0 if is_ok else 1)


func _run_file(file_name: String) -> void:
	var script: GDScript = load(TESTS_DIR.path_join(file_name))
	var test_names: Array[String] = []
	if script != null and script.can_instantiate():
		for method in script.get_script_method_list():
			if method.name.begins_with("test_"):
				test_names.append(method.name)

	if test_names.is_empty():
		_report(file_name, ["fayl ochilmadi yoki ichida test_... funksiyasi yo'q"])
	for test_name in test_names:
		await _run_test(script, file_name, test_name)


func _run_test(script: GDScript, file_name: String, test_name: String) -> void:
	var title := "%s > %s" % [file_name, test_name]
	var test := script.new() as BaseTest
	if test == null:
		_report(title, ["faylning birinchi qatori «extends BaseTest» bo'lishi kerak"])
		return

	add_child(test)
	await test.call(test_name)

	var problems := test.problems
	if test.check_count == 0:
		problems.append("ichida birorta ham check yo'q")
	problems.append_array(_error_log.take_messages())
	test.free()
	_report(title, problems)


func _report(title: String, problems: Array[String]) -> void:
	if problems.is_empty():
		_passed += 1
		print("O'TDI: ", title)
		return
	_failed += 1
	print("YIQILDI: ", title)
	for problem in problems:
		print("  - ", problem)
