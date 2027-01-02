# QuadFight – project notes for Claude

Godot 4.7 (GDScript, GL Compatibility) single-player falling-block puzzle (keep third-party game trademarks out of names, UI and code; the project is free, non-commercial and independent: see README). Web build is deployed to
GitHub Pages by `.github/workflows/deploy-web.yml` (image `barichello/godot-ci:4.7.2`,
single-threaded web export so no COOP/COEP headers are needed). Main test target: iOS Safari.

## Workflow: always merge
The owner has pre-authorized merging. When a piece of work is finished and verified, push the
dev branch, open a PR into `main` and squash-merge it right away (no need to ask first).
Never force-push. After merging, check that the "Deploy Web to GitHub Pages" run succeeded
(`mcp__github__actions_list` / `get_job_logs`) and report the live URL
`https://jfcc-github.github.io/quadFight/`. If CI fails, fix and merge again.

## Art: generate it with Python, don't hand-draw or download
All visual assets are produced by `tools/gen_assets.py` (Pillow + numpy) into `assets/`.
When the UI needs new art (icons, blocks, backgrounds, logos, badges), **add a function to
that script and re-run it** (`python3 tools/gen_assets.py`) instead of shipping ad-hoc images.
Then run `godot --headless --import` so the `.import` files exist, and commit both.

Techniques that make the output look good:
- **Supersample**: draw at 4x (`ss=4`) then `resize(..., Image.LANCZOS)` for clean anti-aliased edges.
- **Retina sizes**: viewport is 540x960 but iPhones render ~3x, so make textures ≥2x the size
  they are drawn at (blocks 60px for 30px cells, icons 128px, background 1080x1920).
- **Everything is pixel art now**: draw at art-pixel size, then upscale with NEAREST by a whole number so the game's linear filter keeps it crisp.
- **Blocks, fighters, effects, logo**: voxel models (`tools/stack.py` `Model`), baked from 40 degrees above.
- **Panels / buttons** (`make_ui()`): nine-patches at 2 texels per art pixel; button textures are grey and multiplied by the scheme's colour.
- **Backgrounds** (`make_background()`): one 270x480 dojo scene drawn with three palettes; light and shadow in flat steps.
- **Icons**: drawn as shapes on the `Icon` helper, then thresholded to 26x26 white pixels, so Godot can tint them via modulate.
- Always build a contact sheet and look at it (Read the PNG) before wiring assets in.

Fonts are Google Fonts (OFL) fetched from `raw.githubusercontent.com/google/fonts/main/ofl/...`
with their OFL.txt kept beside them in `assets/fonts/`.

## Code layout
- `scripts/style.gd` – palette, fonts, preloaded textures, style box factories, draw helpers.
  Panels and buttons are `slab_box.gd` (a StyleBox that draws a stone / wood nine-patch, or a flat chip for radius <= 12).
- `scripts/ui.gd` – node builders (label, button, icon_button, card, pop_in).
- `scripts/game.gd` – gameplay + all in-game drawing; `pieces.gd` SRS data;
  `scores.gd` / `sfx.gd` autoloads (local leaderboard; sfx synthesized in code, music = OGG loops).
- `scripts/settings.gd` (autoload) – user options saved to `user://settings.cfg`: audio on/off + volumes,
  block colour theme, background, touch layout / swapped hands, move speed, ghost piece.
  `options.gd` is the 3-tab UI (COLORS / SOUND / CONTROLS), opened from the title and pause menu.
  `touch_layout.gd` defines the on-screen button layouts (shared by the game and the options preview).
- VS CPU mode: `cpu_player.gd` (self-playing board + placement AI that plays like a person: only presses keys, with
  input lag, think time that grows with stack height, cw/ccw rotation, DAS/ARR for long shifts, noticed/unnoticed slips;
  `params(level)` = think / key / das / arr / drop / slip / blind / mistake; level 20 = top human, ~2.6 pieces/s), `vs_select.gd` (level picker), and the `vs` branches in `game.gd` (attack power 1-10
  random garbage blocks, cancelling of own incoming, garbage = board value 7 / 8th theme colour, CPU mini board,
  result overlay). Gravity is capped (level 7) in VS. Win/loss record per level lives in `Settings`.
- VS characters: `characters.gd` (12 fighters, HEROES + BEASTS pages: recipe of line-clear sizes that add up in any order, special-attack board
  operations shared by player and CPU), `char_select.gd` (after the level picker), `portrait.gd` (a fighter standing in a box: one frame of its atlas) / `fx_layer.gd` (strip animations, square frames), both
  nearest-filtered. Fighters are voxel models in `tools/stack_models.py`, baked by `tools/gen_fighters.py` (48 angles x 5 poses: stand, walk1,
  walk2, cast, hit; actions = `Portrait.act / walk_in / win / ko`) into `assets/chars/<id>.png` + `stacks.json`; `Characters.atlas(id)` loads one on demand and `tools/gen_fx.py` (`assets/fx/<char>_<cast|hit>.png`); re-run them and `godot --headless --import`.
- VS modes: LADDER (one opponent, `Main.run` level +1 per win) and TOURNAMENT (5 random other fighters, `Main.TOUR_FIGHTS`, one level
  harder each, lose once = out). `Main.start_run` / `next_fight` / `show_match` drive both; `vs_select.gd` (level stepper,
  CPU special setting: NEVER / NORMAL / AIM), `char_select.gd` (two pages of 6; step 0 you, step 1 opponent or RANDOM), `intro.gd` (versus
  intro between fights + champion screen). The tournament ends with a boss: a "dark" copy of your own fighter (id
  `dark_<fighter>`, art `assets/chars/<fighter>_dark.png` from `dark_colors()` in gen_fighters.py, `Characters.base/def/
  atlas` resolve it; it plays your theme slower/lower; same CPU level as the previous fight). CPU levels go to 20 (`CpuPlayer.MAX_LEVEL`); from level 11 it looks one piece
  ahead; `aim` + `want` make it steer toward the clears its special needs (quad recipes stay rare).
- Walking: a planted foot moves back `STRIDE` art pixels per pose (`stack_models.py`) and `portrait.gd` picks the pose from the distance walked, so
  feet do not slide at any speed; keep both numbers equal. `stack.py` `calm()` removes single-pixel light / dark noise when fighters are baked.
- The title logo is a hanging sign baked in `LOGO_FRAMES` small turns (`title.gd` sways it); the falling pieces behind it are piles of tinted
  copies (`STACK`; the shift of a rotated piece's layers stays vertical).
- PRACTICE mode (`mode == "practice"`): same flow as the ladder (level -> you -> opponent), one fight, not recorded; result card
  offers REMATCH / OPPONENT / MENU. The CPU uses hold from Lv 4 (`HOLD_FROM`) when the other piece scores clearly better.
  The VS level card shows the lifetime skill estimate. The summary screen has a landscape layout and shrinks rows to fit.
- 2 PLAYERS (`mode == "versus"`, title button only when `Settings.two_player_ok()`: no touch, or a tablet = `Settings.is_tablet()`,
  short screen side >= 600 CSS px; phones never get it). On a tablet (`game.gd` `tablet`) each half of the screen is one player: board on
  top, `TouchLayout.two_player()` buttons below (P2 names prefixed `p2:`, never snapping across halves, read by `human_player.gd` via
  `touch`), pause button between the boards. Player 2 is
  `human_player.gd` (extends CpuPlayer, driven by `p2_*` actions, same DAS/ARR / soft drop / 15 lock resets as player 1) shown as a
  big right-hand board; player 1 uses `p1_*` (`game.gd` `act` prefix). Fixed keys in `main.gd` `P1_KEYS` / `P2_KEYS` (no Ctrl/Alt/Tab:
  browser shortcuts), pads by device 0 / 1. Always the landscape layout (`Main.landscape_force`). Not recorded, no profile update.
- Specials land at the receiver's next lock even if it clears lines (`apply_specials`); a board holds one pending special at a time
  (the attacker's recipe progress waits meanwhile). `cpu.aim` only with the AIM setting.
- Fight stats: `game.gd` `st` (sent / taken / blocked attack, best combo, quads, specials, time) fills the result card of every VS fight
  and, in the tournament, `Main.run["log"]` (one entry per attempt, win or lose); `summary.gd` (`Main.show_summary`) lists them with totals
  after the last win (then the champion screen) or when eliminated.
- Skill estimate: `game.gd` records pieces, play time, key presses, reaction delay and holes created (`sk`) in every game (normal and VS);
  `skill.gd` maps them to a CPU level (speed 50 %, stacking 30 %, reaction 20 %); the lifetime profile is `Settings.profile`.
  Shown on the VS result card, the tournament summary and the normal game-over card. Needs 15+ pieces.
- Tournament continues: `Main.run["credits"]` (3 at the start, max 5); losing with credits left shows a 10 s CONTINUE?
  countdown (`game.gd` `_continue_prompt`, `Main.continue_fight` retries the same opponent). A car-smashing bonus stage
  (`bonus.gd`, art `tools/gen_car.py` -> `assets/bonus/car_0..4.png`) comes after fight `Main.BONUS_AFTER`; destroying
  the car gives +1 continue. The same stage is a hidden free-play game: tap the OPTIONS title seven times quickly
  (only from the title screen's options, `options.gd` `on_secret`).
- Landscape (phones turned sideways): `main.gd` switches the window's `content_scale_size` between 540x960 and 960x540
  (the game, title, level and fighter screens have a landscape layout and a `relayout()` that rebuilds them on rotation;
  ranking and options stay portrait, options inside a landscape screen is scaled to fit). `fullscreen.gd` is the full-screen
  button helper (iPhone Safari has no Fullscreen API: it shows an Add to Home Screen hint). `game.gd` draws its portrait
  layout through a scale+offset transform (`_layout`, `_view_xf`, `_to_screen`) and `TouchLayout.buttons(..., landscape)`
  moves the control clusters to the bottom corners; `relayout()` runs on rotation without losing the game.
- Phone vs computer: `Settings.use_touch()` (web: `pointer: coarse`; override in Options -> KEYS "controls shown in game")
  decides between the touch buttons and keyboard hints (`_draw_key_hints`). Keyboard bindings (3 slots per action) are
  `Settings.keys` / `DEFAULT_KEYS`, applied to the InputMap by `Settings.apply_keys()`. In VS the CPU panel (`cpu_rect`,
  screen coordinates, never scaled) is larger on computers / in landscape.
- SFX have two styles (`arcade`, `soft`) built lazily in `sfx.gd`; all sound names must exist in both banks.
- Optional VS rules (`Settings.rules`, OPTIONS -> RULES, all off by default): `marks` (`_draw_marks`: garbage columns are fixed in `inc_cols` when an
  attack arrives, for both boards), `comeback` (`comeback()`: 0-3 extra attack blocks for the clearly higher stack), `near` (`_near_miss()` on a lost
  result card). Chinese text uses `assets/fonts/NotoSansTC-subset.ttf` (fallback set in `style.gd`): run `tools/gen_font.py` after adding characters.
- Colour themes and backgrounds are defined ONLY in `tools/gen_assets.py` (`THEMES`, `BACKGROUNDS`).
  It writes `assets/blocks/blocks.png` (ONE atlas for all themes, so a board is one draw batch; regions in `style.gd` `_block_src`), `assets/bg_<id>.png` and `assets/themes.json`;
  `style.gd` reads the JSON at runtime. To add a theme or background, add it there and re-run the script.

## Style lab (`lab/`, published at `/quadFight/lab/`)
Test page for the sprite-stack redesign (look of html5Ninja's `/lab/`): a separate nested Godot project, the game loads nothing from it.
`tools/gen_stacks.py` holds the fighters as voxel code, bakes 48 angles x 7 poses at 40 degrees plus the voxel blocks into `lab/art/`;
`lab/lab.gd` shows them (SHOW / FIGHT / BENCH). `deploy-web.yml` exports `lab.pck`; the page reuses the game's engine (`../index.js|wasm`).

## Trial page (`lab/trial/`, published at `/quadFight/lab/trial/`)
The three ideas tried here are in the game since 2027-01-01 as optional rules. The page still shows the trial: the whole game from the branch `trial/game-tricks` (the commit is pinned in `deploy-web.yml`), so
the released game on `main` stays as it is. It saves nothing (`persistentPaths: []`), because browser storage is shared with the released game.
Move changes from that branch into `main` only after the owner has approved them.

Touch control trial: branch `trial/drag-controls`, published at `/quadFight/lab/drag/` in the same way: a "drag" touch layout (default there) and two
fixes for held buttons (pressed during a line clear, slid off and back). In the released game since 2027-01-02.

## Wet Pixels (`.claude/skills/pixel`, `/pixel`)
Third-party art tool (MIT, 0.2.0 alpha, from github.com/DeadInternetStudios/wet-pixels at 43d4108), installed at the owner's request; a dev tool, not part of
the game. `PYTHONPATH=.claude/skills/pixel/scripts python3 -B -m wet_pixels doctor`. Inspect a sheet with `import --cell W H`, then `components`,
`steady`, `proof`. Its lighting / weather stage needs Godot 4.8 (this project is on 4.7). Our art is generated: fix the generator in `tools/`, not the PNG.
Art trial: branch `trial/pixel-art`, published at `/quadFight/lab/pixels/` in the same way as the trial page above.

## Art redesign (owner approved 2026-12-22; one PR per phase)
1. Blocks, line-clear slices, speed test (done). `Style.draw_block(..., lid)` draws the lit top only when the cell above is empty.
2. The 12 fighters + dark copies as baked sprite stacks standing beside the boards (done; the owner found phase 1 fast enough on iPhone).
3. Fighter actions (walk in, cast, hit, win spin, break apart) and the special-attack effects, built from voxel props in `tools/gen_fx.py` (done).
   The result card waits `END_PAUSE` so the knock-out is seen.
4. Backgrounds (night / dusk / day), panels, buttons, title sign, icons and app icon in a stone-and-wood dojo look (done: the redesign is complete).
Speed test: `scripts/bench.gd`, opened from the title screen's OPTIONS -> COLORS.

## Music: compose it with Python too
Music is original and generated by `tools/gen_music.py` (numpy + `pip install soundfile`; encodes with ffmpeg when
available because libsndfile's Vorbis encoder segfaulted on one track) into
`assets/music/<style>.ogg` + `styles.json`; Godot loops the OGGs (`Sfx`, style chosen in Options → SOUND,
default `robot`; relaxed styles: calm, lofi, bossa, musicbox). Never copy existing songs/melodies (copyright): write original tunes "in the style of".
Songs are bars of 16th steps (`"A4:2 C5:2 r:4"`), voices are additive-synth functions (brass, guitar,
bass, pads, drums), the tail is folded onto the start for a seamless loop. We cannot listen here, so check
by rendering, then verify length / peak (<0.95 after OGG) / seam, and look at a spectrogram; ask the owner to listen.

Fighter themes: `tools/gen_themes.py` (reuses gen_music voices; `python3 tools/gen_themes.py [fighter]`) writes
`assets/music/theme_<fighter>.ogg`, one original loop per fighter. They are not in `styles.json`; `Sfx.start_music(fighter)`
plays one instead of the chosen style (used by TOURNAMENT fights, `game.gd`).

## Verifying changes
- Headless logic test: a temporary scene with a test script, run
  `godot --headless --path . res://tmp_test.tscn` (autoloads are not available with `--script`).
- Visual check: `--export-release "Web" build/web/index.html`, serve with
  `python3 -m http.server`, screenshot with Playwright (Chromium needs
  `--use-gl=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`), and look at it.

## Release (desktop + web builds, bilingual docs)
- Web PWA / offline: the Web preset has `progressive_web_app/enabled=true` (icons `assets/pwa_*.png` from `make_app_icon()`). Godot's template only
  registers its service worker when threads are missing, so `html/head_include` in `export_presets.cfg` registers `index.service.worker.js` itself and
  tops up the SW cache (`index.wasm`, `index.pck`, the page URL) after the first load. Test: serve `build/web`, load once, `context.setOffline(true)`, reload.
- Export presets in `export_presets.cfg`: `Web`, `Windows Desktop`, `Linux`, `macOS` (unsigned; ETC2/ASTC import must stay on in
  `project.godot` for the universal mac export; bundle id may not contain `_`). App icon = `make_app_icon()` in `tools/gen_assets.py`
  (`assets/icon.ico|icns|_1024.png`).
- Release is automatic: merging to `main` a change to `RELEASE_NOTES.md` (or to `release.yml`) makes the `plan` job read the version from the first
  line of `RELEASE_NOTES.md`; if that tag does not exist yet the workflow builds everything and creates the tag + release on the merged commit
  (the session's git proxy refuses tag pushes, so do not try to push tags from here). Pushing a tag `v*` by hand also works. The workflow
  `.github/workflows/release.yml`: exports all four, packs `QuadFight-<tag>-{windows-x64,macos-universal,web}.zip` +
  `linux-x86_64.tar.gz` (each with the legal docs + `licenses/`), writes `SHA256SUMS.txt` and publishes a GitHub Release whose body is
  `RELEASE_NOTES.md` + `RELEASE_NOTES.zh-TW.md`. "Run workflow" without a tag is a dry run (artifacts only).
- To release: update `CHANGELOG*`, `RELEASE_NOTES*` (version, date, downloads) and `PRIVACY*` date, the versions in `export_presets.cfg` (Windows and macOS), `THIRD_PARTY_NOTICES*` review record, then merge: the workflow creates the tag and the release itself (no tag push needed).
- Every user-facing document exists in English and Traditional Chinese (`X.md` + `X.zh-TW.md`, language switcher on the first line, 🇹🇼 in the
  title, "Made in Taiwan 🇹🇼 · 台灣製作 🇹🇼" footer; keep the official PolyForm `LICENSE` text unchanged). Update both when one changes.
- Legal: PolyForm Noncommercial 1.0.0 (since v1.0.1; v1.0.0 was MIT) + `THIRD_PARTY_NOTICES*` (Godot texts in `licenses/godot/`), `PRIVACY*` (no network code, local data only: re-check if that changes),
  "Tetris" trademark disclaimer. No third-party trademarks, art, audio or melodies.

## Shared skills (in the owner's Claude account)

Load the one that fits before starting. If a session does not have them, carry on without. They add no permission: where a skill and this file differ, this file wins, above all on merging and releasing.

- `pixel-art-pipeline`: making, changing or checking pixel art, effects, icons or pixel text.
- `web-game-tuning`: feel, difficulty, touch controls, portrait / landscape layout, frame rate, adding a new way to play.
- `game-trial-release`: before putting up a trial page, merging, releasing or reporting to the owner.

## Settled choices (do not change unless the owner asks)

- The dojo look (fighters, blocks, effects, backgrounds, interface) is approved and complete. Night dojo is the default background.
- The three optional VS rules stay separate switches, off by default and remembered. With all of them off the game plays exactly as before.
- Speed to hold, from the SPEED TEST on the owner's iPhone (v1.2.0, 2026-12-22): 57 fps average, 52 in the slowest second, 91 ms longest frame. The owner accepted this; below 55 average needs work.
- Touch: the "drag" layout is the default on touch screens (owner, 2027-01-02, after trying it on a phone), with a travel per column of `Settings.DRAG`
  [32, 26, 20] and the middle one as default; he called the distance just right. The three button layouts stay selectable. Settings files from before
  are switched to it once (`drag_seen`).
- Merging to `main` updates the live web game at once, so never mix a change the owner has not decided on into another one.
