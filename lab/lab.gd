extends Node2D
## Style lab: the sprite-stack redesign shown before the real game changes.
## SHOW = one fighter up close, FIGHT = a scripted VS scene at the game's real sizes, BENCH = fps test of that scene.
## Art: tools/gen_stacks.py. Same drawing maths as html5Ninja's stack_lab.

enum Mode { SHOW, FIGHT }
const COLS := 10
const ROWS := 20
const CELL := 30.0
const BOARD := Vector2(120, 112)
const GARBAGE := 7
const WELL := 6                        # the open column the I piece falls into
const RIGHT := -PI / 5.0               # facing the opponent, turned to the viewer so the face shows
const LEFT := PI / 5.0
const HERO := Vector2(62, 590)         # feet: the same places as the fighter cards in the game
const FOE := Vector2(478, 590)
const BENCH := [0, 25, 100, 250]       # extra fighters on top of the full FIGHT scene
const BENCH_SECS := 4.0

var meta: Dictionary
var atlas := {}
var slices := {}
var blocks: Texture2D
var angles := 0
var elev := 0.0

var mode := Mode.SHOW
var pick := 0
var pose := 0                          # SHOW: 0 idle, 1 walk, 2 attack, 3 hurt, 4 win
var spin := true
var turn := RIGHT
var t := 0.0

var board: Array = []
var fight_t := 0.0                     # seconds into the current round of the script
var hero := 0
var foe := 1
var hero_hit := 0.0
var foe_hit := 0.0
var foe_hp := 3
var cleared := false
var slabs: Array[Dictionary] = []      # flying slices of cleared blocks
var deaths: Array[Dictionary] = []
var shots: Array[Dictionary] = []

var bench := -1
var bench_t := 0.0
var bench_n := 0
var bench_worst := 0.0
var results: Array[String] = []

var hud: Label
var buttons := {}


func _ready() -> void:
	meta = (load("res://art/stacks.json") as JSON).data
	angles = int(meta.angles)
	elev = deg_to_rad(meta.elev)
	for id: String in meta.fighters:
		atlas[id] = load("res://art/%s.png" % id)
		slices[id] = load("res://art/%s_slices.png" % id)
	blocks = load("res://art/blocks.png")
	_new_board()
	hud = Label.new()
	hud.position = Vector2(12, 8)
	hud.add_theme_font_size_override("font_size", 17)
	add_child(hud)
	var row := HBoxContainer.new()
	row.position = Vector2(12, 884)
	row.size = Vector2(516, 64)
	row.add_theme_constant_override("separation", 6)
	add_child(row)
	_button(row, "mode", func(): mode = Mode.FIGHT if mode == Mode.SHOW else Mode.SHOW)
	_button(row, "next", _next)
	_button(row, "pose", func(): pose = (pose + 1) % 5)
	_button(row, "spin", func(): spin = not spin; turn = RIGHT)
	_button(row, "break", func(): _die(meta.fighters[pick], Vector2(270, 640), 8, turn))
	_button(row, "bench", _start_bench)


func _button(row: Control, id: String, action: Callable) -> void:
	var b := Button.new()
	b.text = id.to_upper()
	b.add_theme_font_size_override("font_size", 17)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(func(): if bench < 0: action.call())
	row.add_child(b)
	buttons[id] = b


func _next() -> void:
	pick = (pick + 1) % meta.fighters.size()
	hero = pick
	foe = (pick + 1) % meta.fighters.size()
	foe_hp = 3


func _start_bench() -> void:
	mode = Mode.FIGHT
	results.clear()
	bench = 0
	_reset_bench()


func _reset_bench() -> void:
	bench_t = 0.0
	bench_n = 0
	bench_worst = 0.0


# ------------------------------------------------------------------ the scripted fight

func _new_board() -> void:
	board.clear()
	for y in ROWS:
		var line: Array = []
		for x in COLS:
			var v := -1
			if y >= ROWS - 4:
				v = -1 if x == WELL else (x / 2 + y / 2 * 3) % 7
			elif y >= ROWS - 8 and x != WELL and (x * 7 + y * 5) % 11 < y - ROWS + 10:
				v = GARBAGE if y == ROWS - 5 else (x + y) % 7
			line.append(v)
		board.append(line)


func _piece_y() -> float:
	return minf(fight_t * 4.0, 5.0) if fight_t < 1.6 else minf(5.0 + (fight_t - 1.6) * 90.0, ROWS - 4.0)


func _fight(delta: float) -> void:
	fight_t += delta
	if not cleared and fight_t >= 1.6 and _piece_y() >= ROWS - 4.0:
		cleared = true
		for y in range(ROWS - 4, ROWS):
			for x in COLS:
				_shatter(Vector2i(x, y), 0 if x == WELL else board[y][x])
				board[y][x] = -1
		hero_hit = 0.45
		for i in 5:
			shots.append({"t": -0.1 - i * 0.05, "side": 1})
	if fight_t > 2.7:
		fight_t = 0.0
		cleared = false
		_new_board()
		if foe_hp <= 0:
			foe_hp = 3
			foe = (foe + 1) % meta.fighters.size()
			if foe == hero:
				foe = (foe + 1) % meta.fighters.size()


func _shatter(c: Vector2i, kind: int) -> void:
	for k in 3:
		slabs.append({"p": BOARD + (Vector2(c) + Vector2(0.5, (k + 0.5) / 3.0)) * CELL, "kind": kind, "k": k, "a": 0.0,
			"v": Vector2((c.x - 4.5) * 40.0 + randf_range(-90, 90), randf_range(-420, -120)), "w": randf_range(-9, 9), "life": randf_range(0.45, 0.85)})


func _die(id: String, at: Vector2, sc: int, ang: float) -> void:
	deaths.append({"id": id, "at": at, "sc": sc, "ang": ang, "age": 0.0})


func _process(delta: float) -> void:
	t += delta
	if spin and mode == Mode.SHOW:
		turn += delta * 1.2
	if mode == Mode.FIGHT:
		_fight(delta)
	hero_hit = maxf(0.0, hero_hit - delta)
	foe_hit = maxf(0.0, foe_hit - delta)
	for s in slabs:
		s.life -= delta
		s.v.y += 1500.0 * delta
		s.p += s.v * delta
		s.a += s.w * delta
	slabs = slabs.filter(func(s): return s.life > 0.0)
	for d in deaths:
		d.age += delta
	deaths = deaths.filter(func(d): return d.age < 0.9)
	for s in shots:
		s.t += delta / 0.35
		if s.t >= 1.0 and foe_hit <= 0.0 and foe_hp > 0:
			foe_hit = 0.4
			foe_hp -= 1
			if foe_hp == 0:
				_die(meta.fighters[foe], FOE, 2, LEFT)
	shots = shots.filter(func(s): return s.t < 1.0)
	if bench >= 0:
		_bench(delta)
	var shown: bool = mode == Mode.SHOW
	buttons.mode.text = "FIGHT" if shown else "SHOW"
	for id in ["pose", "spin", "break"]:
		buttons[id].disabled = not shown
	hud.text = "STYLE LAB | %d fps | %s" % [Engine.get_frames_per_second(), RenderingServer.get_video_adapter_name()]
	if bench >= 0:
		hud.text += "\nBENCH: fight + %d fighters ..." % BENCH[bench]
	elif shown:
		hud.text += "\n%s | %s" % [meta.fighters[pick].to_upper(), ["idle", "walk", "attack", "hurt", "win"][pose]]
	queue_redraw()


func _bench(delta: float) -> void:
	bench_t += delta
	bench_n += 1
	bench_worst = maxf(bench_worst, delta)
	if bench_t < BENCH_SECS:
		return
	results.append("fight + %d: %.0f fps, worst frame %.0f ms" % [BENCH[bench], bench_n / bench_t, bench_worst * 1000.0])
	print(results[-1])
	bench = bench + 1 if bench + 1 < BENCH.size() else -1
	_reset_bench()


# ------------------------------------------------------------------ drawing

func _draw() -> void:
	draw_rect(Rect2(0, 0, 540, 960), Color("2b2140"))
	if mode == Mode.SHOW:
		draw_rect(Rect2(0, 480, 540, 480), Color("57536a"))
		for i in 12:
			var y := 480.0 + i * i * 3.6
			draw_line(Vector2(0, y), Vector2(540, y), Color("67637c"), 1.0)
		if deaths.is_empty():
			_fighter(meta.fighters[pick], Vector2(270, 640), 8, turn, [_breath(), _walk(), 4, 5, 6][pose])
	else:
		_draw_fight()
	for d in deaths:
		_draw_breaking(d)


func _draw_fight() -> void:
	draw_rect(Rect2(BOARD, Vector2(COLS, ROWS) * CELL).grow(6), Color("0b0a14"))
	draw_rect(Rect2(BOARD, Vector2(COLS, ROWS) * CELL), Color("1d1830"))
	for x in range(0, COLS, 2):
		draw_rect(Rect2(BOARD + Vector2(x * CELL, 0), Vector2(CELL, ROWS * CELL)), Color(1, 1, 1, 0.025))
	for y in range(ROWS - 1, -1, -1):   # bottom up: a block hides the lit top of the one below it
		for x in COLS:
			if board[y][x] >= 0:
				_block(board[y][x], BOARD + Vector2(x, y) * CELL)
	if not cleared:
		for k in range(3, -1, -1):
			draw_rect(Rect2(BOARD + Vector2(WELL, ROWS - 4 + k) * CELL, Vector2(CELL, CELL)).grow(-2), Color("35b8d8", 0.7), false, 2.0)
		for k in range(3, -1, -1):
			_block(0, BOARD + Vector2(WELL, _piece_y() + k) * CELL)
	for x in [12.0, 428.0]:
		draw_rect(Rect2(x, 480, 100, 150), Color("0b0a14"))
		draw_rect(Rect2(x + 2, 482, 96, 146), Color("57536a"))
	for i in 3:
		draw_rect(Rect2(434 + i * 30, 490, 26, 6), Color("dc4438") if i < foe_hp else Color("2b2140"))
	var bh := hero_hit / 0.45
	_fighter(meta.fighters[hero], HERO + Vector2(sin(bh * PI) * 14.0, 0), 2, RIGHT, 4 if hero_hit > 0.0 else _breath())
	if foe_hp > 0:
		_fighter(meta.fighters[foe], FOE + Vector2(foe_hit * 20.0, 0), 2, LEFT, 5 if foe_hit > 0.0 else _breath(),
			Color(4, 4, 4) if foe_hit > 0.32 else Color.WHITE)
	for s in slabs:
		draw_set_transform(s.p, s.a)
		draw_texture_rect_region(blocks, Rect2(-CELL / 2, -CELL / 6, CELL, CELL / 3), Rect2(s.kind * (meta.bw + 1), meta.bcap + s.k * 5, meta.bw, 5))
	draw_set_transform(Vector2.ZERO)
	for s in shots:
		if s.t > 0.0:
			var p := HERO.lerp(FOE, s.t) + Vector2(0, -50 - 90 * sin(PI * s.t))
			draw_texture_rect_region(blocks, Rect2(p - Vector2(8, 8), Vector2(16, 16)), Rect2(GARBAGE * (meta.bw + 1), meta.bcap, meta.bw, meta.bw))
	if bench >= 0:
		for i in BENCH[bench]:
			_fighter(meta.fighters[i % meta.fighters.size()], Vector2(20 + i * 37 % 500, 700 + i * 53 % 160), 1, t + i * 0.37, _walk(i))
	var y := 745.0
	for line in results:
		draw_string(ThemeDB.fallback_font, Vector2(16, y), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 20)
		y += 28.0


func _breath() -> int:
	return int(t * 2.2) % 2


func _walk(offset := 0) -> int:
	return [0, 2, 0, 3][(int(t * 7.0) + offset) % 4]


## One cell; the lit top sticks out above it.
func _block(kind: int, at: Vector2) -> void:
	var u: float = CELL / meta.bw
	draw_texture_rect_region(blocks, Rect2(at - Vector2(0, meta.bcap * u), Vector2(CELL, CELL + meta.bcap * u)),
		Rect2(kind * (meta.bw + 1), 0, meta.bw, meta.bw + meta.bcap))


## `at` = the ground point under the fighter.
func _fighter(id: String, at: Vector2, sc: int, ang: float, row: int, tint := Color.WHITE) -> void:
	var a := posmod(roundi(ang / TAU * angles), angles)
	draw_texture_rect_region(atlas[id], Rect2(at.round() - Vector2(meta.px, meta.py) * sc, Vector2(meta.fw, meta.fh) * sc),
		Rect2(a * meta.fw, row * meta.fh, meta.fw, meta.fh), tint)


## K.O.: the slices come apart, each flying its own way, and drop out one by one.
func _draw_breaking(d: Dictionary) -> void:
	for z in int(meta.h):
		var r := fposmod(sin(z * 12.9898) * 43758.5453, 1.0)   # fixed per slice
		if d.age > 0.35 + r * 0.55:
			continue
		var ang: float = d.ang + (r - 0.5) * 9.0 * d.age
		var fly := Vector2((r - 0.5) * 60.0 * d.age, -z * (cos(elev) + d.age * 1.6) + 70.0 * d.age * d.age * r)
		draw_set_transform_matrix(Transform2D(Vector2(cos(ang), sin(elev) * sin(ang)) * d.sc, Vector2(-sin(ang), sin(elev) * cos(ang)) * d.sc, d.at + fly * d.sc))
		draw_texture_rect_region(slices[d.id], Rect2(-meta.w / 2.0, -meta.l / 2.0, meta.w, meta.l), Rect2(z * meta.w, 0, meta.w, meta.l))
	draw_set_transform_matrix(Transform2D.IDENTITY)
