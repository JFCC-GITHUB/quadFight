extends RefCounted
## Visual style: palette, fonts, textures and drawing helpers.

const FONT_DISPLAY := preload("res://assets/fonts/RussoOne-Regular.ttf")
const FONT_BOLD := preload("res://assets/fonts/Rajdhani-Bold.ttf")
const FONT_SEMI := preload("res://assets/fonts/Rajdhani-SemiBold.ttf")

const FONT_ZH := preload("res://assets/fonts/NotoSansTC-subset.ttf")  # only the characters the game uses

const LOGO := preload("res://assets/logo.png")
const SlabBox := preload("res://scripts/slab_box.gd")
const ICONS := {
	"fullscreen": preload("res://assets/icons/fullscreen.png"),
	"fullscreen_exit": preload("res://assets/icons/fullscreen_exit.png"),
	"left": preload("res://assets/icons/left.png"),
	"right": preload("res://assets/icons/right.png"),
	"up": preload("res://assets/icons/up.png"),
	"down": preload("res://assets/icons/down.png"),
	"drop": preload("res://assets/icons/drop.png"),
	"rotate": preload("res://assets/icons/rotate.png"),
	"rotate_ccw": preload("res://assets/icons/rotate_ccw.png"),
	"hold": preload("res://assets/icons/hold.png"),
	"pause": preload("res://assets/icons/pause.png"),
	"play": preload("res://assets/icons/play.png"),
	"sound_on": preload("res://assets/icons/sound_on.png"),
	"sound_off": preload("res://assets/icons/sound_off.png"),
	"music_on": preload("res://assets/icons/music_on.png"),
	"music_off": preload("res://assets/icons/music_off.png"),
	"trophy": preload("res://assets/icons/trophy.png"),
	"home": preload("res://assets/icons/home.png"),
	"retry": preload("res://assets/icons/retry.png"),
	"gear": preload("res://assets/icons/gear.png"),
	"swords": preload("res://assets/icons/swords.png"),
}
const KNOB := preload("res://assets/icons/knob.png")

const LOGO_FRAMES := 7   # the sign turned from left to right, side by side
const UI := {
	"panel": preload("res://assets/ui/panel.png"), "board": preload("res://assets/ui/board.png"),
	"stone": preload("res://assets/ui/stone.png"), "stone_down": preload("res://assets/ui/stone_down.png"),
	"wood": preload("res://assets/ui/wood.png"), "wood_down": preload("res://assets/ui/wood_down.png"),
	"round": preload("res://assets/ui/round.png"), "round_down": preload("res://assets/ui/round_down.png"),
}

# Palette
const TEXT := Color("f7f0e0")
const MUTED := Color("bdb0c4")
const GOLD := Color("f7c83c")
const CYAN := Color("8fd4f0")
const PANEL := Color(0, 0, 0, 0.85)
const PANEL_BORDER := Color(0, 0, 0, 0)
const MEDALS := [Color("ffd34d"), Color("d5def0"), Color("e3955f")]

# Button colour schemes: [face, material]
const BTN_PRIMARY := [Color("d2453a"), "wood"]     # red lacquer
const BTN_ACCENT := [Color("a86f40"), "wood"]
const BTN_GLASS := [Color("6d6782"), "stone"]
# SNES pad colours: dark D-pad, red A / yellow B / blue X / green Y.
const BTN_DPAD := [Color("6d6782"), "stone"]
const BTN_SNES_A := [Color("d8443c"), "wood"]
const BTN_SNES_B := [Color("f2c230"), "wood"]
const BTN_SNES_X := [Color("4668c0"), "wood"]
const BTN_SNES_Y := [Color("6cb844"), "wood"]
const BTN_DANGER := [Color("8e2f3c"), "wood"]

static func _static_init() -> void:
	for f: FontFile in [FONT_DISPLAY, FONT_BOLD, FONT_SEMI]:
		f.fallbacks = [FONT_ZH]


static var _label_font: FontVariation
static var _data := {}
static var _row_cache := {}  # theme id -> row in the block atlas
static var _bg_cache := {}
static var _color_cache := {}


## Theme / background lists come from assets/themes.json (written by tools/gen_assets.py).
static func data() -> Dictionary:
	if _data.is_empty():
		var f := FileAccess.open("res://assets/themes.json", FileAccess.READ)
		_data = JSON.parse_string(f.get_as_text())
	return _data


static func music_styles() -> Array:
	if not _data.has("music"):
		var f := FileAccess.open("res://assets/music/styles.json", FileAccess.READ)
		_data["music"] = JSON.parse_string(f.get_as_text())["styles"]
	return _data["music"]


static func theme_list() -> Array:
	return data()["themes"]


static func background_list() -> Array:
	return data()["backgrounds"]


static func theme_colors(theme_id: String) -> Array:
	if _color_cache.has(theme_id):
		return _color_cache[theme_id]
	for t in theme_list():
		if t["id"] == theme_id:
			var cols: Array = []
			for h in t["colors"]:
				cols.append(Color(h))
			_color_cache[theme_id] = cols
			return cols
	return theme_colors(theme_list()[0]["id"])


static func piece_color(kind: int) -> Color:
	return theme_colors(Settings.theme)[kind]


const BLOCKS := preload("res://assets/blocks/blocks.png")  # layout: see make_blocks() in tools/gen_assets.py


## Part of the block atlas; x, y, w, h in art pixels (4 texels each) inside the cell of this theme and kind.
static func _block_src(theme_id: String, kind: int, y: int, w: int, h: int) -> Rect2:
	if _row_cache.is_empty():
		for i in theme_list().size():
			_row_cache[theme_list()[i]["id"]] = i
	return Rect2(kind * 17 * 4, (_row_cache.get(theme_id, 0) * 34 + y) * 4, w * 4, h * 4)


static func block_texture(theme_id: String, kind: int) -> Texture2D:
	var t := AtlasTexture.new()
	t.atlas = BLOCKS
	t.region = _block_src(theme_id, kind, 5, 15, 15)
	return t


static func bg_texture() -> Texture2D:
	var id: String = Settings.background
	if not _bg_cache.has(id):
		_bg_cache[id] = load("res://assets/bg_%s.png" % id)
	return _bg_cache[id]


## Draws the background cropped to cover `sz` (so a landscape screen is not stretched).
static func draw_bg(ci: CanvasItem, sz: Vector2) -> void:
	var tex := bg_texture()
	var ts := tex.get_size()
	var src := sz / maxf(sz.x / ts.x, sz.y / ts.y)
	ci.draw_texture_rect_region(tex, Rect2(Vector2.ZERO, sz), Rect2((ts - src) / 2.0, src))


## Letter-spaced small caps font for captions.
static func caption_font() -> Font:
	if _label_font == null:
		_label_font = FontVariation.new()
		_label_font.base_font = FONT_BOLD
		_label_font.spacing_glyph = 3
	return _label_font


## Large panels (radius over 12) are dark stone slabs whatever `bg` is (its alpha decides how solid they look); small ones are
## flat chips filled with `bg`. `border` = coloured inlay.
static func panel_box(bg: Color = PANEL, radius: int = 16, border: Color = PANEL_BORDER,
		glow: Color = Color(0, 0, 0, 0)) -> StyleBox:
	var s := SlabBox.new()
	s.border = border
	s.glow = glow
	if radius > 12:
		s.tex = UI["panel"]
		s.fill = Color(1, 1, 1, lerpf(0.6, 1.0, bg.a))
	else:
		s.fill = bg
	return s


## The wooden frame around a playing field.
static func board_box(inlay: Color, glow: Color) -> StyleBox:
	var s := SlabBox.new()
	s.tex = UI["board"]
	s.border = inlay
	s.inlay = 8.0
	s.glow = glow
	return s


## Pressable slab: painted wood or stone with a dark foot that disappears when pressed. Radius 30+ = a round pad button.
static func button_box(scheme: Array, pressed: bool, radius: int = 18) -> StyleBox:
	var s := SlabBox.new()
	s.whole = radius >= 30
	s.tex = UI[("round" if s.whole else scheme[1]) + ("_down" if pressed else "")]
	s.fill = scheme[0].lightened(0.12) if pressed else scheme[0]
	s.content_margin_bottom = 2.0 if pressed else 8.0
	s.content_margin_top = 4.0 if pressed else 0.0
	return s


static func slider_box(fill: Color) -> StyleBox:
	var s := panel_box(fill, 6)
	s.content_margin_top = 8
	s.content_margin_bottom = 8
	return s


## `lid`: also draw the lit top, which sticks out a third of a cell upwards (only when the cell above is empty).
static func draw_block(ci: CanvasItem, kind: int, rect: Rect2, alpha: float = 1.0, shade: float = 1.0, lid: bool = false) -> void:
	var src := _block_src(Settings.theme, kind, 5, 15, 15)
	if rect.size.x < 15.0:
		src = _block_src(Settings.theme, kind, 21, 5, 5)
	elif lid:
		src = _block_src(Settings.theme, kind, 0, 15, 20)
		rect = Rect2(rect.position.x, rect.position.y - rect.size.y / 3.0, rect.size.x, rect.size.y * 4.0 / 3.0)
	ci.draw_texture_rect_region(BLOCKS, rect, src, Color(shade, shade, shade, alpha))


## One slice of a block, for the line-clear effect.
static func draw_slab(ci: CanvasItem, kind: int, rect: Rect2) -> void:
	ci.draw_texture_rect_region(BLOCKS, rect, _block_src(Settings.theme, kind, 27, 13, 6))


static func draw_ghost(ci: CanvasItem, kind: int, rect: Rect2) -> void:
	var c: Color = piece_color(kind)
	ci.draw_rect(rect.grow(-2), Color(c, 0.12))
	ci.draw_rect(rect.grow(-3), Color(c, 0.6), false, 2.0)


## Draws a piece (rotation 0) centred on `center`.
static func draw_piece_centered(ci: CanvasItem, cells: Array, kind: int, center: Vector2,
		cell: float, alpha: float = 1.0) -> void:
	var lo := Vector2(99, 99)
	var hi := Vector2(-99, -99)
	for c in cells:
		lo = Vector2(minf(lo.x, c.x), minf(lo.y, c.y))
		hi = Vector2(maxf(hi.x, c.x), maxf(hi.y, c.y))
	var origin := center - (hi - lo + Vector2.ONE) * cell * 0.5 - lo * cell
	for c in cells:
		draw_block(ci, kind, Rect2(origin + Vector2(c) * cell, Vector2(cell, cell)), alpha, 1.0, not cells.has(c + Vector2i.UP))


static func text(ci: CanvasItem, font: Font, pos: Vector2, s: String, size: int,
		color: Color = TEXT, align: int = HORIZONTAL_ALIGNMENT_LEFT, width: float = -1,
		outline: int = 0, outline_color: Color = Color(0.03, 0.02, 0.1, 0.9)) -> void:
	if outline > 0:
		ci.draw_string_outline(font, pos, s, align, width, size, outline, outline_color)
	ci.draw_string(font, pos, s, align, width, size, color)


static func draw_icon(ci: CanvasItem, icon: String, center: Vector2, size: float,
		color: Color = TEXT) -> void:
	ci.draw_texture_rect(ICONS[icon], Rect2(center - Vector2(size, size) * 0.5, Vector2(size, size)), false, color)
