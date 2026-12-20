Window Lights project (github.com/claudeWasHere/window-lights)

app/src.htm        - app source; run build.py to make lights.htm/live.htm (fills __CELLS__ and __VER__, bumps version.json)
app/lights.htm     - built app (upload to controller /edit)
app/live_src.htm   - live view page source (same __CELLS__ build) -> live.htm
app/cells.json     - LED cell list: [grid index, x mm, y mm] in true window positions (outside view)
ledmap.json        - WLED ledmap, 22x32 grid, 586 LEDs (compact, no spaces - WLED 16 needs that)
layout.json/gen.py - layout generator
gif_scripts/       - Python generators (pack.py has helpers + LED-realistic preview; scenes3.py draws in real mm)
gifs/              - all generated GIFs (22x32)
mock/srv.py        - mock WLED server for testing the app (port 8765, serves files from /tmp/mock)

Self-update: lights.htm checks version.json on GitHub each time it opens on the controller.
If the version is newer it downloads app/lights.htm + app/live.htm, uploads them to the
controller via /upload, then reloads. To release: edit src, run build.py, commit + push.

Library: library/*.gif + library/library.json (run make_library.py after adding GIFs).
The app's Library sheet lists these from GitHub; adding one downloads it to the controller,
removing least-recently-played animations (never ones used in presets/shows/schedule) if space is short.
"Remove from window" in an animation's menu deletes its file from the controller.
