extends BaseTest
## Bosh sahna testlari.

const MAIN_SCENE := preload("res://scenes/main.tscn")


func test_title_shows_name_and_version() -> void:
	var game_name: String = ProjectSettings.get_setting("application/config/name")
	var main := MAIN_SCENE.instantiate()
	add_child(main)

	check_equal(main.title_label.text, game_name + " 9.9.9", "Ekrandagi sarlavha")
