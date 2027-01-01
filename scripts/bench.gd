extends "res://scripts/game.gd"
## Speed test (Options -> COLORS on the title screen): the VS screen at its heaviest, both boards full and a quad breaking
## apart every second while a level-20 computer thinks. Nothing is recorded.

const SECS := 10

var brain: RefCounted
var frames: Array = []   # frame times in ms
var warm := 1.0          # the fade-in and the first loads are not measured
var next_load := 0.0
var last_us := 0


func _ready() -> void:
	super()
	brain = CpuPlayer.new(20)


func _input(_event: InputEvent) -> void:
	pass  # nobody plays; the result card has a button


func _toggle_pause() -> void:
	pass


func _process(delta: float) -> void:
	if overlay != null:
		return
	var now := Time.get_ticks_usec()
	var ms := (now - last_us) / 1000.0
	last_us = now
	warm -= delta
	if warm <= 0.0:
		frames.append(ms)
	time += delta
	next_load -= delta
	if next_load <= 0.0:
		next_load = 1.0
		_load()
	if not brain.alive:
		brain = CpuPlayer.new(20)
	brain.step(minf(delta, 1.0 / 30.0))
	_update_effects(delta)
	queue_redraw()
	if warm <= -SECS:
		_result()


func _load() -> void:
	for b in [board, cpu.board]:
		for y in range(3, ROWS):
			for x in COLS:
				b[y][x] = randi() % 8
	_begin_clear([16, 17, 18, 19])
	clear_rows = []   # keep the rows: the full board and the flying slices are drawn together
	state = State.PLAYING
	inc_cols = range(COLS) if Settings.rules["marks"] else []   # a full row of landing marks when that rule is on
	incoming = inc_cols.size()
	_play_fx(Characters.fx_hit(char_id), Rect2(BOARD_POS.x, BOARD_POS.y + ROWS * CELL - 262.0, 300, 300), 18.0)
	player_portrait.act(Portrait.HIT, 0.5)


## [average fps, fps of the slowest second, longest frame in ms]
static func summary(ms: Array) -> Array:
	var total := 0.0
	var bin := 0.0
	var n := 0
	var low := INF
	for m in ms:
		total += m
		bin += m
		n += 1
		if bin >= 1000.0:
			low = minf(low, n * 1000.0 / bin)
			bin = 0.0
			n = 0
	var avg := ms.size() * 1000.0 / total
	return [avg, minf(low, avg), ms.max()]


func _result() -> void:
	var r := summary(frames)
	print("SPEED TEST avg %.1f fps, slowest second %.1f fps, longest frame %.1f ms" % r)
	overlay = Control.new()
	overlay.size = size
	add_child(overlay)
	var at := size * 0.5 - Vector2(200, 170)
	UI.card(overlay, Rect2(at, Vector2(400, 340)))
	UI.label(overlay, "SPEED TEST", Rect2(at + Vector2(0, 20), Vector2(400, 30)), 18, Style.MUTED)
	UI.label(overlay, "%d FPS" % roundi(r[0]), Rect2(at + Vector2(0, 60), Vector2(400, 70)), 54,
		Style.CYAN if r[0] >= 55.0 else Style.GOLD, HORIZONTAL_ALIGNMENT_CENTER, Style.FONT_DISPLAY)
	UI.label(overlay, "SLOWEST SECOND  %d FPS" % roundi(r[1]), Rect2(at + Vector2(0, 144), Vector2(400, 30)), 20)
	UI.label(overlay, "LONGEST FRAME  %d ms" % roundi(r[2]), Rect2(at + Vector2(0, 178), Vector2(400, 30)), 20)
	UI.button(overlay, "BACK", Rect2(at + Vector2(80, 240), Vector2(240, 70)), func(): main.show_title(), 28, Style.BTN_PRIMARY, "left")


func relayout() -> void:
	if overlay != null:
		overlay.position = (size - overlay.size) * 0.5
	super()
