extends Node3D
## Bosh sahna. Hozircha faqat o'yin nomi va versiyasini ko'rsatadi.

@onready var title_label: Label = $TitleLabel


func _ready() -> void:
	title_label.text = get_title()


func get_title() -> String:
	var game_name: String = ProjectSettings.get_setting("application/config/name")
	var version: String = ProjectSettings.get_setting("application/config/version")
	return "%s %s" % [game_name, version]


## Tezlikni m/s dan km/soat ga o'tkazadi va butun songa yaxlitlaydi.
func to_kmh(speed_ms: float) -> int:
	return roundi(speed_ms * 3.6)
