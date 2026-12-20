# Window Lights – animation work

Sam's DIY Christmas pixel display in an arched centre window (Sydney). This repo holds the
phone app and the **animation library**. Chats that use this file are for **creating and
changing animations**. Don't edit the app (`app/src.htm`, `build.py`, `version.json`)
unless Sam explicitly asks; app work happens in a separate chat.

Sam is on an Android phone: keep answers short.

## Hardware

- 586 WS2812B LEDs on corflute panels; Gledopto GL-C-016WL-D (ESP32, 4 MB flash) on WLED 16, IP 192.168.2.79 (home LAN only, you can't reach it).
- WLED 2D matrix 22 wide × 32 tall, top-left start, no serpentine, mapped by `ledmap.json`.
  Grid cells with no LED are -1 in the map (arch corners, grid row 10, grid columns 10–11).
- Animations play with WLED's **Image** effect: a looping GIF, **22×32 px**, one pixel per grid cell.

## Real geometry: draw in millimetres

LED pixels are not square, and the glazing bars make uneven gaps, so draw shapes in real mm
and sample at each LED. `app/cells.json` = `{"w":22,"h":32,"cells":[[grid_index, x_mm, y_mm], …]}`
(x = 0 at the centre bar, negative left; y up from the bottom, as seen from outside).

- Pitch: 33.3 mm across, 42.9 mm between rows (pixels ~29% taller than wide).
- Centre vertical bar: covers grid columns 10–11 (~103 mm between the LED columns either side).
- Horizontal bars: the top (transom) bar is the big one, about 120 mm between LED rows 9 and 11.
  Two smaller bars in the lower rectangle, about 80 mm between rows 18/19 and 26/27.
- `gif_scripts/scenes3.py` already has arrays `X, Y` (mm) and `RY, RX` (grid row/col) for every LED,
  plus helpers `sky()`, `blob()`, `twinkle_stars()`, `frame_from(cols)`, and the pane/ledge
  coordinates. Copy its pattern for new animations.

## Colour rules (important)

Sam runs 25–50% brightness with WLED gamma, so:
- Any channel below ~70 is effectively **off**. Dark reds/greens merge into black.
- Keep backgrounds either bright enough (e.g. sky blue (15,55,175)) or truly black (0,0,0).
- Use strong contrast between subject and background; saturated colours read best.

## Making an animation

1. Write a generator (new file in `gif_scripts/`, or a function in `scenes3.py`). Build each frame as
   an array of colours per LED (`cols`, shape 586×3) from X/Y in mm, then `frame_from(cols)`.
2. Save with `save(name, frames, dur=120, colors=40)` (from `pack.py`, pulled into `scenes3.py`).
   It writes `out/<name>.gif` (the real 22×32 file) and `out/preview/<name>.gif`, an
   LED-realistic preview with gamma and real positions. **Look at the preview** (read a few frames
   as PNGs) before showing Sam.
3. Targets:
   - Length: 6–15 s per loop, and the loop should be seamless. Frame delay 80–150 ms (never under 20 ms).
   - Size: aim for **≤ 20 KB** and never over ~45 KB. The controller only has about 850 KB for all animations.
     Fewer frames, fewer colours (`colors=`), and static backgrounds keep files small.
   - File name: `lowercase_with_underscores.gif`, unique.
4. Send Sam the preview GIF to approve before publishing.

## Publishing to the Library (what makes it appear in the app)

1. Copy the approved GIF into `library/` (and `gifs/`, the archive).
2. Give it a display name: add it to `NAMES` in `make_library.py`, or edit `"n"` in `library/library.json`.
3. Run `python3 make_library.py`, which refreshes `library/library.json` (names + sizes).
4. Commit and push to `main`:
   `git -c user.name="claudeWasHere" -c user.email="claudeWasHere@users.noreply.github.com" commit -m "Library: …"`
   then `git push origin HEAD:main`.
5. Tell Sam: open the app → 📚 Library. New ones can be tapped to add.
   **Changed** ones show "↻ Update available"; tapping replaces the file on the controller.
   If it's in the show, Sam should **Save show** again so the show's timing matches.

Changing an existing animation: keep the same file name, so the app offers it as an update.
Removing one from the Library: delete it from `library/` and run `make_library.py` (it stays on the
controller until Sam removes it in the app).

## Other files

- `gifs/`: archive of every generated GIF, including old previews (`*_preview.gif`, not for the controller).
- `ledmap.json`, `layout.json`, `gen.py`: LED map and layout generator. Don't change them unless the hardware changes.
- `mock/srv.py`: mock WLED server, used for app testing.
- `CHANGELOG.md`, `version.json`: app releases (app chat only).
