extends Control
## Shows a fighter standing in this box (feet at the bottom): one frame of its baked sprite stack, whole or half art pixels.

const Characters := preload("res://scripts/characters.gd")

const ANGLES := 48
const RIGHT := 43        # facing right, turned a little to the viewer so the face shows
const LEFT := 5
const FIGURE := Vector2(36, 48)   # art pixels a figure needs; hats and weapons may stick out
const FOOT := 8.0        # art pixels from the ground point to the bottom of the shadow

var char_id := "bastion"
var face_left := false
var tex: Texture2D
var angle := RIGHT
var phase := randf() * 6.0   # so fighters on one screen do not sway in step

enum { STAND, WALK1, WALK2, CAST, HIT }   # rows of the atlas
const STEPS := [STAND, WALK1, STAND, WALK2]
const STRIDE := 4.0      # art pixels walked per frame of STEPS = how far a planted foot moves back (stack_models.py)
const SIDE := 5          # walking is seen from the side: this many angle steps away from the standing view
const FX := 64.0         # art pixels of a cast strip frame; its ground is at y = 52
const KO_TIME := 0.9

var slices: Texture2D
var pose := STAND
var pose_t := 0.0        # time left in this pose
var flash := 0.0         # white flash after a hit
var walk := 0.0          # way left while walking in, box pixels
var walk_speed := 0.0
var turn := 0.0          # victory turn: angle steps left
var ko_t := -1.0         # >= 0: knocked out, the slices fly apart


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func set_char(id: String) -> void:
	char_id = id
	tex = Characters.atlas(id)
	slices = Characters.atlas(id, "_slices")
	queue_redraw()


## Holds a pose for a moment. A short one never cuts a longer one of the same kind.
func act(p: int, secs: float) -> void:
	if p == pose and secs < pose_t:
		return
	pose = p
	pose_t = secs
	if p == HIT:
		flash = 0.09


## Walks in from `dist` pixels outside. The legs follow the distance, so the feet do not slide at any speed.
func walk_in(secs: float, dist: float) -> void:
	walk = dist
	walk_speed = dist / secs


func win() -> void:
	act(STAND, 0.0)
	turn = ANGLES


func ko() -> void:
	ko_t = 0.0
	queue_redraw()


## Whole or half art pixels, as large as fits.
func _scale() -> float:
	return maxf(1.0, floorf(minf(size.x / FIGURE.x, size.y / FIGURE.y) * 2.0) / 2.0)


## The ground point under the feet, in this box.
func _feet() -> Vector2:
	return Vector2(size.x * 0.5, size.y - FOOT * _scale())


## Where a cast strip goes (coordinates of the parent), at the fighter's own pixel size.
func fx_rect() -> Rect2:
	var s := _scale()
	return Rect2(position + _feet() - Vector2(32, 52) * s, Vector2(FX, FX) * s)


func _process(delta: float) -> void:
	if ko_t >= 0.0:
		ko_t += delta
		if ko_t < KO_TIME + 0.1:   # once more after the end, to wipe it
			queue_redraw()
		return
	var busy := walk > 0.0 or flash > 0.0
	walk = maxf(0.0, walk - delta * walk_speed)
	flash = maxf(0.0, flash - delta)
	turn = maxf(0.0, turn - delta * 55.0)
	var p := pose
	pose_t -= delta
	if pose_t <= 0.0:
		pose = STAND
	var a := (LEFT if face_left else RIGHT) + int(turn)
	if walk > 0.0:
		a += roundi(minf(walk / (STRIDE * 3.0 * _scale()), 1.0) * SIDE) * (1 if face_left else -1)
	elif pose == STAND and not busy and turn == 0.0:
		a += roundi(sin(Time.get_ticks_msec() * 0.0016 + phase) * 1.4)
	if a != angle or p != pose or busy or pose_t > 0.0:
		angle = a
		queue_redraw()


func _draw() -> void:
	if ko_t >= 0.0:
		_draw_ko()
		return
	var f := Characters.frame(char_id)
	var fs := Vector2(f["fw"], f["fh"])
	var s := _scale()
	var at := _feet() - Vector2(f["px"], f["py"]) * s
	at.x += walk * (1.0 if face_left else -1.0)
	var row: int = STEPS[int(walk / (STRIDE * s)) % 4] if walk > 0.0 else pose
	draw_texture_rect_region(tex, Rect2(at.round(), fs * s), Rect2(Vector2(posmod(angle, ANGLES), row) * fs, fs),
		Color(4, 4, 4) if flash > 0.0 else Color.WHITE)


## The slices come apart, each turning and flying its own way; they drop out one by one instead of fading.
func _draw_ko() -> void:
	var f := Characters.frame(char_id)
	var s := _scale()
	var cell := Vector2(f["w"], f["l"])
	for z in int(f["h"]):
		var r := fposmod(sin(z * 12.9898) * 43758.5453, 1.0)   # fixed per slice
		if ko_t > 0.35 + r * 0.55:
			continue
		var a := TAU * angle / ANGLES + (r - 0.5) * 9.0 * ko_t
		var o := _feet() + s * Vector2((r - 0.5) * 60.0 * ko_t, 70.0 * ko_t * ko_t * r - z * (0.766 + ko_t * 1.6))
		draw_set_transform_matrix(Transform2D(Vector2(cos(a), 0.643 * sin(a)) * s, Vector2(-sin(a), 0.643 * cos(a)) * s, o))
		draw_texture_rect_region(slices, Rect2(-cell * 0.5, cell), Rect2(Vector2(z * cell.x, 0), cell))
