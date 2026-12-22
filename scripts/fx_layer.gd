extends Control
## Plays pixel-art strip animations (square frames side by side) anywhere on screen, nearest-neighbour filtered.

var items: Array = []


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Plays `tex` (a strip) once, or looping, into `rect`.
func play(tex: Texture2D, rect: Rect2, fps: float = 18.0, loop: bool = false) -> void:
	items.append({"tex": tex, "rect": rect, "t": 0.0, "fps": fps, "loop": loop})


func clear() -> void:
	items.clear()
	queue_redraw()


func _frames(tex: Texture2D) -> int:
	return tex.get_width() / tex.get_height()


func _process(delta: float) -> void:
	if items.is_empty():
		return
	for it in items:
		it["t"] += delta
	items = items.filter(func(it): return it["loop"] or it["t"] * it["fps"] < _frames(it["tex"]))
	queue_redraw()  # also once after the last item ended, to wipe it


func _draw() -> void:
	for it in items:
		var cell: int = it["tex"].get_height()
		var f: int = int(it["t"] * it["fps"]) % _frames(it["tex"])
		draw_texture_rect_region(it["tex"], it["rect"], Rect2(f * cell, 0, cell, cell))
