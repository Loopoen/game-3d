extends Node
## Khoi dong game: menu chinh, bat dau / choi tiep, tam dung, ket chuong.

var chapter: Node3D = null
var in_game: bool = false
var paused: bool = false

# --- cong cu thu nghiem (chay voi: godot --path . -- --scene=room --shot=/tmp/a.png --wait=8)
var _dev_shot: String = ""
var _dev_wait: float = 8.0
var _dev_t: float = 0.0
var _dev_auto: bool = false
var _dev_auto_t: float = 0.0
var _dev_teleport: PackedStringArray = PackedStringArray()
var _dev_actions: PackedStringArray = PackedStringArray()
var _dev_action_t: float = 0.0
var _dev_done: bool = false


func _ready() -> void:
	Game.main = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().paused = false
	Game.ui = UIRoot.new()
	Game.ui.name = "UI"
	add_child(Game.ui)
	Game.set_mouse_captured(false)
	# Vao thang Canh 1 (khong co trang menu mo dau)
	var start_id: String = "room"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scene="):
			start_id = a.substr(8)
	# Canh tu goi Main khi bi chay le (F6 tren Room.tscn / Road.tscn)
	if Game.direct_scene != "":
		start_id = Game.direct_scene
		Game.direct_scene = ""
	start_new_game(start_id)
	# Tien ich thu nghiem: godot --path . -- --scene=hospital
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			_dev_shot = a.substr(7)
		elif a.begins_with("--wait="):
			_dev_wait = float(a.substr(7))
		elif a == "--auto":
			_dev_auto = true
		elif a.begins_with("--tp="):
			_dev_teleport = a.substr(5).split(",")
		elif a.begins_with("--acts="):
			_dev_actions = a.substr(7).split(",")
			print("DEV acts: ", _dev_actions.size())


func _send_key(kc: int, pressed: bool) -> void:
	var ev := InputEventKey.new()
	ev.keycode = kc
	ev.physical_keycode = kc
	ev.pressed = pressed
	Input.parse_input_event(ev)


func _press_action(aname: String) -> void:
	# dung phim that de mo phong nguoi choi
	var kc: int = KEY_SPACE
	if aname == "interact":
		kc = KEY_E
	elif aname == "flip":
		kc = KEY_Q
	elif aname == "pause":
		kc = KEY_ESCAPE
	_send_key(kc, true)
	await get_tree().process_frame
	_send_key(kc, false)


func _process(delta: float) -> void:
	if (_dev_shot == "" and _dev_actions.is_empty()) or _dev_done:
		return
	_dev_t += delta
	if _dev_auto:
		_dev_auto_t += delta
		if _dev_auto_t > 0.45:
			_dev_auto_t = 0.0
			_press_action("advance")
	if _dev_t < _dev_wait:
		if int(_dev_t * 1.0) != int((_dev_t - delta) * 1.0):
			_dev_trace("wait t=%.1f paused=%s busy=%s fps=%d" % [_dev_t, str(get_tree().paused), str(Game.busy), int(Engine.get_frames_per_second())])
		return
	if not _dev_actions.is_empty():
		_dev_action_t += delta
		if _dev_action_t > 0.7:
			_dev_action_t = 0.0
			var a: String = _dev_actions[0]
			_dev_trace("act %s | paused=%s busy=%s pmode=%s prompt=%s hit=%s pos=%s" % [a.substr(0, 24), str(get_tree().paused), str(Game.busy), (Game.player.mode if Game.player != null else "-"), (Game.player.focus_prompt if Game.player != null else "-"), (Game.player.dbg_hit if Game.player != null else "-"), (str(Game.player.global_position) if Game.player != null else "-")])
			if a == "wait":
				pass
			elif a == "interact":
				_press_action("interact")
			elif a == "advance":
				_press_action("advance")
			elif a == "flip":
				_press_action("flip")
			elif a.begins_with("shot:"):
				var img2 := get_viewport().get_texture().get_image()
				img2.save_png(a.substr(5))
				print("ACT SHOT ", a.substr(5))
			elif a.begins_with("tp:"):
				var v := a.substr(3).split(":")
				_teleport(v)
			elif a.begins_with("lookat:"):
				var v3 := a.substr(7).split(":")
				if Game.player != null:
					var tgt := Vector3(float(v3[0]), float(v3[2]), -float(v3[1]))
					var from: Vector3 = Game.player.camera.global_position
					var d: Vector3 = tgt - from
					var yaw := atan2(-d.x, -d.z)
					var pitch := atan2(d.y, Vector2(d.x, d.z).length())
					Game.player.mode = "walk"
					Game.player.set_view(yaw, pitch)
			elif a.begins_with("key:"):
				var k := int(a.substr(4))
				var ev := InputEventKey.new()
				ev.keycode = k
				ev.physical_keycode = k
				ev.pressed = true
				Input.parse_input_event(ev)
			elif a.begins_with("anim:"):
				var v2 := a.substr(5).split(":")
				if Game.player != null:
					Game.player.set_view(deg_to_rad(float(v2[0])), deg_to_rad(float(v2[1])))
			elif a.begins_with("flag:"):
				var v4 := a.substr(5).split(":")
				if v4.size() >= 2:
					Game.set_flag(v4[0], v4[1] == "1")
			elif a == "cheat:alldone":
				Game.set_flag("call_done")
				for f in ["has_wallet", "has_money", "has_idcard", "has_phone"]:
					Game.set_flag(f)
				Game.set_objectives([["wallet", "Lấy ví", true], ["idcard", "Lấy giấy tờ tùy thân", true], ["money", "Lấy tiền mặt", true], ["phone", "Lấy điện thoại", true], ["door", "Đóng cửa phòng trọ", false]])
			_dev_actions.remove_at(0)
		return
	_dev_done = true
	if _dev_shot != "":
		var img := get_viewport().get_texture().get_image()
		img.save_png(_dev_shot)
		print("DEV SHOT ", _dev_shot)
	print("DEV DONE")
	get_tree().quit()


func _teleport(v: PackedStringArray) -> void:
	if Game.player == null or v.size() < 4:
		return
	Game.player.global_position = Vector3(float(v[0]), float(v[1]), float(v[2]))
	Game.player.set_mode("walk")
	Game.player.set_view(deg_to_rad(float(v[3])), deg_to_rad(float(v[4])) if v.size() > 4 else 0.0)


func _show_menu() -> void:
	in_game = false
	paused = false
	Game.ui.set_fade(0.0)
	Game.ui.set_hud_enabled(false)
	Game.ui.hide_end()
	Game.ui.hide_pause()
	Game.ui.show_main_menu(Game.has_save(), _new_game, _continue_game, _quit_game)
	Game.set_mouse_captured(false)


func _new_game() -> void:
	Game.clear_save()
	start_new_game("room")


func _continue_game() -> void:
	var d: Dictionary = Game.read_save()
	if d.is_empty():
		start_new_game("room")
		return
	start_new_game(String(d.get("scene", "room")), d.get("flags", {}))


func start_new_game(scene_id: String, saved_flags = null) -> void:
	get_tree().paused = false
	paused = false
	Game.ui.set_fade(1.0)
	Game.ui.hide_main_menu()
	Game.ui.hide_pause()
	Game.ui.hide_end()
	if chapter != null:
		chapter.abort()
		chapter.queue_free()
		chapter = null
	Game.reset_progress()
	if saved_flags is Dictionary:
		for k in saved_flags.keys():
			Game.flags[k] = saved_flags[k]
	Game.ui.set_hud_enabled(true)
	chapter = load("res://Scenes/Chapter1.tscn").instantiate()
	add_child(chapter)
	chapter.chapter_finished.connect(_on_chapter_finished)
	Game.set_mouse_captured(true)
	in_game = true
	chapter.begin(scene_id)


func _on_chapter_finished() -> void:
	in_game = false
	Game.save_progress("end", true)
	Game.set_mouse_captured(false)
	Game.ui.show_end(start_new_game.bind("room"), _quit_game)


func _to_menu() -> void:
	get_tree().paused = false
	paused = false
	if chapter != null:
		chapter.abort()
		chapter.queue_free()
		chapter = null
	Game.ui.hide_end()
	Game.ui.hide_pause()
	Game.ui.set_hud_enabled(false)
	Game.ui.paper.visible = false
	Game.ui.phone.visible = false
	Game.ui.dialogue.active = false
	Game.ui.dialogue.panel.visible = false
	Game.ui.dialogue.narration_label.visible = false
	Game.busy = false
	_show_menu()


func _quit_game() -> void:
	get_tree().quit()


func _toggle_pause() -> void:
	if paused:
		_resume()
	else:
		paused = true
		get_tree().paused = true
		Game.set_mouse_captured(false)
		Game.ui.show_pause(_resume, _restart)


func _restart() -> void:
	paused = false
	get_tree().paused = false
	Game.ui.hide_pause()
	Game.clear_save()
	start_new_game("room")


func _resume() -> void:
	paused = false
	get_tree().paused = false
	Game.ui.hide_pause()
	Game.set_mouse_captured(true)


func _unhandled_input(event: InputEvent) -> void:
	if _dev_mode():
		return
	if event.is_action_pressed("pause") and in_game and chapter != null and chapter.running and not Game.busy:
		_toggle_pause()
		get_viewport().set_input_as_handled()


func _dev_trace(line: String) -> void:
	var lf := FileAccess.open("/tmp/devtrace.log", FileAccess.READ_WRITE)
	if lf == null:
		lf = FileAccess.open("/tmp/devtrace.log", FileAccess.WRITE)
	lf.seek_end()
	lf.store_line(line)
	lf.close()


func _dev_mode() -> bool:
	return _dev_shot != "" or not _dev_actions.is_empty()
