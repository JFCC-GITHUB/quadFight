extends StyleBox
## A stone or wooden slab: a pixel nine-patch (assets/ui/, 2 texels per art pixel), or a flat chip when `tex` is null, with an
## optional coloured inlay line and a stepped glow around it.

const EDGE := 12.0   # nine-patch margin in texels = screen units

var tex: Texture2D
var whole := false           # draw `tex` stretched as one picture (the round pad buttons)
var fill := Color.WHITE      # multiplies the texture, or the chip's colour
var border := Color(0, 0, 0, 0)
var inlay := 4.0             # distance of the coloured line from the edge
var glow := Color(0, 0, 0, 0)


func _draw(ci: RID, r: Rect2) -> void:
	var rs := RenderingServer
	if glow.a > 0.0:
		for i in 3:
			rs.canvas_item_add_rect(ci, r.grow(12.0 - i * 4.0), Color(glow, glow.a * 0.4))
	if tex == null:
		rs.canvas_item_add_rect(ci, r, Color(0.043, 0.04, 0.08, fill.a))
		if r.size.x > 4.0 and r.size.y > 4.0:
			var q := r.grow(-2.0)
			rs.canvas_item_add_rect(ci, q, fill)
			rs.canvas_item_add_rect(ci, Rect2(q.position, Vector2(q.size.x, 2)), Color(border, border.a * 0.8))
			rs.canvas_item_add_rect(ci, Rect2(q.position.x, q.end.y - 2, q.size.x, 2), Color(0, 0, 0, 0.35 * fill.a))
		return
	if whole:
		rs.canvas_item_add_texture_rect(ci, r, tex.get_rid(), false, fill)
		return
	rs.canvas_item_add_nine_patch(ci, r, Rect2(Vector2.ZERO, tex.get_size()), tex.get_rid(), Vector2(EDGE, EDGE), Vector2(EDGE, EDGE),
		RenderingServer.NINE_PATCH_TILE, RenderingServer.NINE_PATCH_TILE, true, fill)
	if border.a > 0.0:
		var b := r.grow(-inlay)
		for e in [Rect2(b.position, Vector2(b.size.x, 2)), Rect2(b.position.x, b.end.y - 2, b.size.x, 2),
				Rect2(b.position.x, b.position.y + 2, 2, b.size.y - 4), Rect2(b.end.x - 2, b.position.y + 2, 2, b.size.y - 4)]:
			rs.canvas_item_add_rect(ci, e, border)
