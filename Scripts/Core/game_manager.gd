extends Node
## GameManager (autoload "Game"): trang thai chuong, nhiem vu, luu game, cac ham tien ich cho canh.

const SAVE_PATH := "user://save.json"

var chapter: Node = null
var main: Node = null
var player: Player = null
var ui = null            # UIRoot
var busy: bool = false   # dang co hoi thoai / overlay chiem quyen dieu khien

var flags: Dictionary = {}
var objectives: Array = []   # [{id, text, done}]
var current_scene_id: String = "room"
var direct_scene: String = ""   # chay le canh (F6) -> Main vao thang canh nay
var _saved_modal: String = ""


func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()


func _setup_input() -> void:
	_add_action("move_forward", [KEY_W, KEY_UP])
	_add_action("move_back", [KEY_S, KEY_DOWN])
	_add_action("move_left", [KEY_A, KEY_LEFT])
	_add_action("move_right", [KEY_D, KEY_RIGHT])
	_add_action("interact", [KEY_E])
	_add_action("advance", [KEY_E, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER])
	_add_action("pause", [KEY_ESCAPE])
	_add_action("flip", [KEY_Q])


func _add_action(aname: String, keys: Array) -> void:
	if not InputMap.has_action(aname):
		InputMap.add_action(aname)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(aname, ev)


# ---------------------------------------------------------------- trang thai
func reset_progress() -> void:
	flags.clear()
	objectives.clear()
	current_scene_id = "room"
	if ui != null:
		ui.hud.set_objectives([])


func set_flag(aname: String, value = true) -> void:
	flags[aname] = value


func get_flag(aname: String, default = false):
	return flags.get(aname, default)


func set_objectives(list: Array) -> void:
	objectives.clear()
	for it in list:
		var done := false
		if it.size() > 2:
			done = bool(it[2])
		objectives.append({"id": String(it[0]), "text": String(it[1]), "done": done})
	if ui != null:
		ui.hud.set_objectives(objectives)


func complete_objective(id: String) -> void:
	for o in objectives:
		if o.id == id and not o.done:
			o.done = true
			Audio.play("ui_tick", -14.0)
			if ui != null:
				ui.hud.set_objectives(objectives)
				ui.toast("Nhiệm vụ hoàn thành: " + o.text, 2.2)
			return


func all_objectives_done(except_id: String = "") -> bool:
	if objectives.is_empty():
		return false
	for o in objectives:
		if o.id == except_id:
			continue
		if not o.done:
			return false
	return true


# ---------------------------------------------------------------- luu game
func save_progress(scene_id: String, completed: bool = false) -> void:
	var data := {"scene": scene_id, "completed": completed, "flags": flags, "version": 1}
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(data))


func read_save() -> Dictionary:
	if not FileAccess.file_exists(SAVE_PATH):
		return {}
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return {}
	var parsed = JSON.parse_string(f.get_as_text())
	if parsed is Dictionary:
		return parsed
	return {}


func has_save() -> bool:
	var d := read_save()
	return d.has("scene") and not bool(d.get("completed", false))


func clear_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))


# ---------------------------------------------------------------- tien ich UI
func set_mouse_captured(cap: bool) -> void:
	if cap:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	else:
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


func _begin_modal(mode_name: String) -> String:
	# tra ve mode truoc do cua nguoi choi
	var prev: String = "walk"
	if player != null:
		prev = player.mode
		player.set_mode("locked")
	busy = true
	set_mouse_captured(false)
	_saved_modal = prev
	return prev


func _end_modal(prev: String) -> void:
	busy = false
	if player != null:
		player.set_mode(prev)
	if prev == "walk" or prev == "look" or prev == "dialogue":
		set_mouse_captured(true)
	else:
		set_mouse_captured(false)


func talk(lines: Array) -> void:
	## Hoi thoai: khoa di chuyen, van nhin duoc xung quanh.
	var prev: String = "walk"
	if player != null:
		prev = player.mode
		player.set_mode("dialogue")
	busy = true
	await ui.dialogue.play(lines)
	busy = false
	if player != null:
		player.set_mode(prev)


func narrate(text: String, dur: float = 5.0, wait_input: bool = true) -> void:
	busy = true
	await ui.dialogue.narrate(text, dur, wait_input)
	busy = false


func title_card(time_text: String, place_text: String, dur: float = 3.8, on_black: bool = true) -> void:
	await ui.show_card(time_text, place_text, dur, on_black)


func fade_out(dur: float = 1.0) -> void:
	await ui.fade_to(1.0, dur)


func fade_in(dur: float = 1.0) -> void:
	await ui.fade_to(0.0, dur)


func toast(text: String, dur: float = 2.6) -> void:
	ui.toast(text, dur)


func paper(title: String, pages: Array, captions: Array = [], options: Dictionary = {}) -> void:
	var prev := _begin_modal("paper")
	await ui.paper.open(title, pages, captions, options)
	_end_modal(prev)


func wallet(has_money: bool, has_id: bool) -> Dictionary:
	var prev := _begin_modal("wallet")
	var res: Dictionary = await ui.paper.open_wallet(has_money, has_id)
	_end_modal(prev)
	return res


func sign_deed() -> void:
	var prev := _begin_modal("sign")
	await ui.paper.sign_interactive()
	_end_modal(prev)


func phone_message(sender: String, time_text: String, lines: Array) -> void:
	var prev := _begin_modal("phone")
	await ui.phone.show_message(sender, time_text, lines)
	_end_modal(prev)


func phone_incoming(caller: String, time_text: String = "23:40", right_text: String = "Pin 77%") -> void:
	var prev := _begin_modal("phone")
	await ui.phone.show_incoming(caller, time_text, right_text)
	_end_modal(prev)


func phone_old_phone() -> Dictionary:
	var prev := _begin_modal("phone")
	var res: Dictionary = await ui.phone.open_old_phone()
	_end_modal(prev)
	return res


func wait(sec: float) -> void:
	await get_tree().create_timer(sec, false).timeout
