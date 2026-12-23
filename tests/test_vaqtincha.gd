extends BaseTest
## Vaqtinchalik fayl: CI xatoni ushlashini ko'rsatish uchun.


func test_error_after_check_is_caught() -> void:
	check(true, "bu o'tadi")
	var label: Label = null
	label.show()


func badName() -> void:
	pass
