extends Node3D
## File duoc sap xep de dong 30 va dong 35 la dong trong (breakpoint cu trong editor khong con tac dung).
## Quan ly Chuong 1: tao nguoi choi, chay lan luot 5 canh (Room -> Road -> Hospital -> House -> End).

signal chapter_finished

const SCENES := {
	"room": "res://Scenes/Room.tscn",
	"road": "res://Scenes/Road.tscn",
	"hospital": "res://Scenes/Hospital.tscn",
	"house": "res://Scenes/House.tscn",
}

var player: Player
var current: Node3D
var running: bool = false


func begin(scene_id: String) -> void:
	running = true
	Game.chapter = self
	player = load("res://Scenes/Player.tscn").instantiate()
	player.name = "Player"
	add_child(player)
	Game.player = player
	var next: String = scene_id
	while running and next != "" and next != "end":
		if not SCENES.has(next):
			push_error("Canh khong ton tai: " + next)

			break
		Game.current_scene_id = next
		var sc: Node3D = load(SCENES[next]).instantiate()
		add_child(sc)

		current = sc
		var nxt: String = await sc.finished
		Game.set_objectives([])
		Audio.stop_all_loops(0.4)
		if current != null:
			current.queue_free()
			current = null
		await get_tree().process_frame
		await get_tree().process_frame
		next = nxt
	if running:
		running = false
		chapter_finished.emit()


func abort() -> void:
	running = false
	Audio.stop_all_loops(0.0)
	if current != null:
		current.queue_free()
		current = null
	if player != null:
		player.queue_free()
		player = null
	Game.player = null
	Game.chapter = null
