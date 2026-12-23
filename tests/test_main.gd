extends BaseTest
## Bosh sahna testlari.

const MAIN_SCENE := preload("res://scenes/main.tscn")


func test_title_shows_name_and_version() -> void:
	var game_name: String = ProjectSettings.get_setting("application/config/name")
	var version: String = ProjectSettings.get_setting("application/config/version")
	var main := MAIN_SCENE.instantiate()
	add_child(main)

	check_equal(main.title_label.text, game_name + " " + version, "Ekrandagi sarlavha")


func test_stopped_car_speed_is_zero() -> void:
	var main := MAIN_SCENE.instantiate()
	add_child(main)

	check_equal(main.to_kmh(0.0), 0, "To'xtab turgan mashina tezligi")
