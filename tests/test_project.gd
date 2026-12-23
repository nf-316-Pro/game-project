extends BaseTest
## Butun loyiha uchun umumiy tekshiruv.


## Har bir skript va sahna ochilishi kerak. Ochishda chiqqan xatolarni run_tests.gd ushlaydi.
func test_every_script_and_scene_opens() -> void:
	for path in _find_files("res://"):
		check(load(path) != null, "Fayl ochilmadi: " + path)


func _find_files(folder: String) -> Array[String]:
	var found: Array[String] = []
	for file_name in DirAccess.get_files_at(folder):
		if file_name.get_extension() in ["gd", "tscn"]:
			found.append(folder.path_join(file_name))
	for subfolder in DirAccess.get_directories_at(folder):
		# .godot kabi yashirin papkalar Godot'ning o'z kesh fayllari.
		if not subfolder.begins_with("."):
			found.append_array(_find_files(folder.path_join(subfolder)))
	return found
