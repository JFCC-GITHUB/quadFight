extends Control
## Draws a character's pixel-art portrait with nearest-neighbour filtering (keeps the pixels crisp).
## `crop` (in 0..1 of the image) shows only part of it, e.g. the head.

const Characters := preload("res://scripts/characters.gd")

var char_id := "bastion"
var crop := Rect2(0, 0, 1, 1)
var dim := 1.0
var flip_h := false
var phase := randf() * 6.0   # so portraits on one screen do not sway in step


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func set_char(id: String) -> void:
	char_id = id
	queue_redraw()


func _process(_delta: float) -> void:
	if Characters.layers(char_id) != null:
		queue_redraw()


## Sprite stack: the figure is a pile of flat layers (back to front) shifted sideways by whole pixels in proportion to
## their depth, so a slow sway makes the head, arms and armour move against each other like a paper diorama.
func _draw_stack(lay: Texture2D) -> void:
	var n := int(lay.get_width() / 72)
	var t := Time.get_ticks_msec() / 1000.0 + phase
	var sway := sin(t * 1.4) * 2.4
	var bob := sin(t * 2.1)
	if flip_h:
		draw_set_transform(Vector2(size.x, 0), 0.0, Vector2(-1, 1))
	var tint := Color(dim, dim, dim, 1)
	for i in n:
		var d := float(i) / float(maxi(n - 1, 1)) * 2.0 - 1.0   # -1 back ... +1 front
		var dx := roundi(sway * d)
		var dy := roundi(bob * 0.7 * (d + 1.0) * 0.5)
		var src := Rect2(i * 72 + 4 + crop.position.x * 64.0 - dx, 4 + crop.position.y * 64.0 - dy, crop.size.x * 64.0, crop.size.y * 64.0)
		draw_texture_rect_region(lay, Rect2(Vector2.ZERO, size), src, tint)


func _draw() -> void:
	var stack: Texture2D = Characters.layers(char_id)
	if stack != null:
		_draw_stack(stack)
		return
	var tex: Texture2D = Characters.portrait(char_id)
	var s := tex.get_size()
	if flip_h:
		draw_set_transform(Vector2(size.x, 0), 0.0, Vector2(-1, 1))
	draw_texture_rect_region(tex, Rect2(Vector2.ZERO, size), Rect2(crop.position * s, crop.size * s), Color(dim, dim, dim, 1))
