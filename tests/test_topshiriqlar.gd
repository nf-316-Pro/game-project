extends BaseTest
## Topshiriqlar ekrani testlari.

const MISSIONS_SCENE := preload("res://scenes/topshiriqlar.tscn")


func test_json_has_three_missions() -> void:
	var screen := MISSIONS_SCENE.instantiate()
	add_child(screen)
	var missions: Array = screen.load_missions()

	check_equal(missions.size(), 3, "Topshiriqlar soni")
	check_equal(missions[0]["nomi"], "Taksi missiyasi", "Birinchi topshiriq nomi")


func test_screen_shows_every_mission() -> void:
	var screen := MISSIONS_SCENE.instantiate()
	add_child(screen)

	check_equal(screen.list.get_child_count(), 3, "Ekrandagi topshiriqlar soni")
	check_equal(
		screen.list.get_child(0).text,
		"Taksi missiyasi\nVaqt: 300 soniya\nMukofot: 50000 so'm",
		"Birinchi topshiriq matni"
	)
