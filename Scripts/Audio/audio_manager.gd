extends Node
## Quan ly am thanh: vong lap nen (co chuyen am luong) + hieu ung mot lan (2D/3D).

const DIR := "res://Assets/Audio/"

var _streams: Dictionary = {}
var _loops: Dictionary = {}     # name -> AudioStreamPlayer
var _loop_target: Dictionary = {} # name -> vol db (float)
var _loop_kill: Dictionary = {}   # name -> bool
var _loop_speed: Dictionary = {}  # name -> db/s
var _pool: Array[AudioStreamPlayer] = []
var _pool3d: Array[AudioStreamPlayer3D] = []
var _pool3d_i: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 14:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)
	for i in 10:
		var p3 := AudioStreamPlayer3D.new()
		p3.unit_size = 3.0
		p3.max_distance = 28.0
		add_child(p3)
		_pool3d.append(p3)


func _stream(sname: String, loop: bool = false) -> AudioStream:
	var key: String = sname + ("#l" if loop else "")
	if _streams.has(key):
		return _streams[key]
	var path: String = DIR + sname + ".wav"
	if not ResourceLoader.exists(path):
		push_warning("Audio khong ton tai: " + path)
		return null
	var s: AudioStream = load(path)
	if loop and s is AudioStreamWAV:
		var w: AudioStreamWAV = s.duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = roundi(w.get_length() * float(w.mix_rate))
		s = w
	_streams[key] = s
	return s


func play(sname: String, vol_db: float = 0.0, pitch: float = 1.0) -> void:
	var s := _stream(sname, false)
	if s == null:
		return
	for p in _pool:
		if not p.playing:
			p.stream = s
			p.volume_db = vol_db
			p.pitch_scale = pitch
			p.play()
			return
	var p0: AudioStreamPlayer = _pool[0]
	p0.stream = s
	p0.volume_db = vol_db
	p0.pitch_scale = pitch
	p0.play()


func play_at(sname: String, pos: Vector3, vol_db: float = 0.0, pitch: float = 1.0) -> void:
	var s := _stream(sname, false)
	if s == null:
		return
	_pool3d_i = (_pool3d_i + 1) % _pool3d.size()
	var p: AudioStreamPlayer3D = _pool3d[_pool3d_i]
	p.stream = s
	p.global_position = pos
	p.volume_db = vol_db
	p.pitch_scale = pitch
	p.play()


func loop(sname: String, vol_db: float = 0.0, fade_in: float = 0.6, pitch: float = 1.0) -> void:
	if _loops.has(sname):
		var p_ex: AudioStreamPlayer = _loops[sname]
		_loop_target[sname] = vol_db
		_loop_kill[sname] = false
		p_ex.pitch_scale = pitch
		if fade_in <= 0.0:
			p_ex.volume_db = vol_db
			_loop_speed[sname] = 60.0
		else:
			_loop_speed[sname] = maxf(absf(vol_db - p_ex.volume_db) / fade_in, 4.0)
		return
	var s := _stream(sname, true)
	if s == null:
		return
	var p := AudioStreamPlayer.new()
	p.stream = s
	p.pitch_scale = pitch
	if fade_in <= 0.0:
		p.volume_db = vol_db
		_loop_speed[sname] = 60.0
	else:
		# bat dau tu rat nho roi tang dan trong _process
		p.volume_db = -50.0
		_loop_speed[sname] = maxf(absf(vol_db - (-50.0)) / fade_in, 4.0)
	add_child(p)
	p.play()
	_loops[sname] = p
	_loop_target[sname] = vol_db
	_loop_kill[sname] = false


func set_loop_volume(sname: String, vol_db: float, fade: float = 0.5) -> void:
	if _loops.has(sname):
		var p: AudioStreamPlayer = _loops[sname]
		_loop_target[sname] = vol_db
		if fade <= 0.0:
			p.volume_db = vol_db
			_loop_speed[sname] = 60.0
		else:
			_loop_speed[sname] = maxf(absf(vol_db - p.volume_db) / fade, 4.0)


func stop_loop(sname: String, fade: float = 0.5) -> void:
	if not _loops.has(sname):
		return
	_loop_kill[sname] = true
	_loop_target[sname] = -60.0
	if fade <= 0.0:
		_loops[sname].stop()
		_loops[sname].queue_free()
		_loops.erase(sname)
		_loop_target.erase(sname)
		_loop_kill.erase(sname)
		_loop_speed.erase(sname)
	else:
		_loop_speed[sname] = maxf(absf(-60.0 - _loops[sname].volume_db) / fade, 4.0)


func stop_all_loops(fade: float = 0.5) -> void:
	for k in _loops.keys():
		stop_loop(k, fade)


func _process(delta: float) -> void:
	for k in _loops.keys():
		var p: AudioStreamPlayer = _loops[k]
		var target: float = _loop_target.get(k, 0.0)
		var cur: float = p.volume_db
		var speed: float = _loop_speed.get(k, 28.0)
		if cur < target:
			cur = minf(cur + speed * delta, target)
		else:
			cur = maxf(cur - speed * delta, target)
		p.volume_db = cur
		if _loop_kill.get(k, false) and cur <= -55.0:
			p.stop()
			p.queue_free()
			_loops.erase(k)
			_loop_target.erase(k)
			_loop_kill.erase(k)
			_loop_speed.erase(k)


func knock(times: int = 3, interval: float = 0.6, vol_db: float = -4.0, pitch: float = 1.0, pos = null) -> void:
	for i in times:
		if pos != null:
			play_at("knock", pos, vol_db, pitch)
		else:
			play("knock", vol_db, pitch)
		if i < times - 1:
			await get_tree().create_timer(interval, false).timeout
