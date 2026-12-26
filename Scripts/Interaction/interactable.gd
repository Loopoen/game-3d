extends StaticBody3D
class_name Interactable
## Vat the tuong tac: nam o layer 2, ray cua nguoi choi ban trung se hien prompt va goi cb.

var prompt: String = ""
var cb: Callable
var enabled: bool = true


func _init() -> void:
	collision_layer = 2
	collision_mask = 0


func interact() -> void:
	if enabled and cb.is_valid():
		cb.call()
