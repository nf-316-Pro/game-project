extends Control
## Topshiriqlar ekrani. Topshiriqlarni JSON fayldan o'qib, ro'yxat qilib ko'rsatadi.

const FILE_PATH := "res://data/topshiriqlar.json"

@onready var list: VBoxContainer = $Scroll/List


func _ready() -> void:
	for mission in load_missions():
		var label := Label.new()
		label.text = get_mission_text(mission)
		list.add_child(label)


## JSON faylni o'qib, topshiriqlar ro'yxatini qaytaradi. Fayl buzuq bo'lsa, ro'yxat bo'sh bo'ladi.
func load_missions() -> Array:
	var text := FileAccess.get_file_as_string(FILE_PATH)
	var data: Variant = JSON.parse_string(text)
	if data is Array:
		return data
	push_error("Topshiriqlar o'qilmadi: " + FILE_PATH)
	return []


## Bitta topshiriqning ekranda ko'rinadigan matni.
func get_mission_text(mission: Dictionary) -> String:
	# JSON'dagi sonlar kasr bo'lib keladi (300.0), int() ularni butun songa aylantiradi.
	var seconds := int(mission.get("vaqt_soniya", 0))
	var reward := int(mission.get("mukofot_som", 0))
	return "%s\nVaqt: %d soniya\nMukofot: %d so'm" % [mission["nomi"], seconds, reward]
