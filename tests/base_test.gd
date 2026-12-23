class_name BaseTest
extends Node
## Hamma testlar shu klassdan meros oladi (extends BaseTest).
## Test funksiyasining nomi test_ bilan boshlanadi va ichida kamida bitta check bo'ladi.

var check_count := 0
var problems: Array[String] = []


## Shart bajarilmasa, test yiqiladi va message ko'rsatiladi.
func check(condition: bool, message: String) -> void:
	check_count += 1
	if not condition:
		problems.append(message)


## Ikki qiymat teng bo'lmasa, test yiqiladi va ikkalasi ham ko'rsatiladi.
func check_equal(actual: Variant, expected: Variant, message: String) -> void:
	check(actual == expected, "%s: kutilgan <%s>, chiqqan <%s>" % [message, expected, actual])
