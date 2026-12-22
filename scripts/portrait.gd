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


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func set_char(id: String) -> void:
	char_id = id
	tex = Characters.atlas(id)
	queue_redraw()


func _process(_delta: float) -> void:
	var a := (LEFT if face_left else RIGHT) + roundi(sin(Time.get_ticks_msec() * 0.0016 + phase) * 1.4)
	if a != angle:
		angle = a
		queue_redraw()


func _draw() -> void:
	var f := Characters.frame(char_id)
	var fs := Vector2(f["fw"], f["fh"])
	var s := maxf(1.0, floorf(minf(size.x / FIGURE.x, size.y / FIGURE.y) * 2.0) / 2.0)
	var at := Vector2(size.x * 0.5, size.y - FOOT * s) - Vector2(f["px"], f["py"]) * s
	draw_texture_rect_region(tex, Rect2(at.round(), fs * s), Rect2(Vector2(posmod(angle, ANGLES) * fs.x, 0), fs))
