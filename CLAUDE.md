# kolaz

2.5D collage explainer videos from still images (PNG/JPG), built-in illustrations and audio (WAV/MP3), described by
one JSON scenario.
Library first: the CLI and the MCP server are thin wrappers over the same Python functions, and every stage
(audio analysis, validation, frame evaluation, rendering, encoding) is usable on its own.

## Running it

The project has its own virtual environment. On Windows:

```
.venv\Scripts\kolaz.exe <command>          # or: .venv\Scripts\python.exe -m kolaz <command>
.venv\Scripts\python.exe -m pytest -q      # 119 tests, about 10 s
```

Setup on a new machine: `python -m venv .venv`, then `pip install -e .[all]`. Needs `ffmpeg`/`ffprobe` on PATH.
`kolaz doctor` checks all of it (it opens each encoder for real, not just lists them).

## Work loop for making a video

```
kolaz probe img/ audio/                         # what do I have: sizes, alpha, durations
kolaz audio analyze audio/music.mp3             # tempo and beat times, if cutting on rhythm
kolaz art list                                  # built-in illustrations, when there is no image for something
(write scenario.json next to the assets; `kolaz schema --example` is a working starting point)
kolaz validate scenario.json                    # fix every error; hints and patches are given
kolaz inspect scenario.json --at 3.2            # numbers: camera, layer boxes, blur, why a layer is hidden
kolaz still scenario.json --at 3.2 --overlay    # LOOK at a frame; overlay shows layer ids, z, blur
kolaz sheet scenario.json --count 12            # contact sheet of the whole timeline
kolaz render scenario.json --draft              # half size, fast: check motion and timing
kolaz render scenario.json                      # final file + mixed audio + ffprobe check
```

Always look at a `still`/`sheet` before a full render. Outputs go to `build/` beside the scenario
(stills, sheets, drafts, audio mix, reports); the final video goes to `output.path`.

Conventions on every command:
- `--json` prints exactly one JSON document on stdout; progress and logs go to stderr.
- Exit codes: 0 ok, 1 scenario problem (fix the scenario), 2 bad command line, 3 environment (ffmpeg, encoder, GPU), 4 internal.
- Errors are `{code, path (JSON pointer), message, hint, suggested_patch}`. All problems are reported at once.
- `--at` takes seconds or a time expression; with `--scene ID` it is relative to that scene (`--at 50% --scene intro`).
- `--size 16:9|9:16|1:1|4:5|4k|WxH` renders the same scenario in another format. `--from/--to` render a range.

## Scenario essentials

Run `kolaz presets` for the full cheat sheet and `kolaz schema` for every field. The rules that matter most:

- **Screen units.** 1.0 = half the frame's short side, origin at the centre, x right, **y up**.
  9:16 spans x −1..1, y −1.78..1.78; 16:9 spans x −1.78..1.78, y −1..1.
- **Depth `z`.** 0 = subject plane, positive = further away, negative = closer. The camera rests at `z = -camera.distance` (−10).
  Typical: background 20–40, far 8–15, subject 0, near −3, foreground −5.
- **Layout is what the rest camera sees.** `pos` and `screen_height`/`screen_width` are compensated for z, so changing a
  layer's z never changes the opening composition; it changes parallax and blur once the camera moves.
- **`anchor`** (`bottom`, `top`, `top_left`, …) measures `pos` from a frame edge. Use it for skylines, captions and
  foreground so one scenario works in several aspect ratios.
- **Layer source:** exactly one of `src` (image), `text` (string or object with `font`, `color`, `label`), `color` (paper shape),
  `art` (built-in illustration, see below).
  PNG with alpha = cut-out. JPG = rectangular photo cut-out. `fit: "cover"` = background sized for the whole camera path.
- **Camera:** `move` presets (`push_in`, `pan_right`, …) or `keyframes` with `pos [x,y,z]`, `zoom`, `roll_deg`, `focus_on`.
  A property animates only between keyframes that set it. Moving `pos[2]` towards the scene (dolly) gives parallax; `zoom` does not.
- **Depth of field:** `camera.dof.aperture` (0 = off, 0.02 gentle, 0.05 strong). `focus_on: "<layer id>"` keeps that layer
  sharp; changing it between keyframes is a rack focus. Layers too close to the camera blur faster than far ones.
- **Collage look:** `style.paper_edge`, `style.shadow`, `style.grain`, `style.stop_motion_fps` (layers step at 12 fps, camera stays smooth);
  per layer `enter`/`exit` presets, `wiggle`, `keyframes`, `beat_pulse`; per scene `transition_in` (`paper_wipe`, `push`, `wipe`, `dip`, `crossfade`).
- **Time expressions:** `2.5`, `"50%"`, `"scene.end-0.5"`, `"beat:8"`, `"scene.beat:2"`, `"marker:name"`, `"word:camera"`, `"audio.end"`.
  Beats need `"analyze": ["beats"]` on the track; words need `"transcript"` (JSON list of `{word, start, end}`). Indices are 0-based.
- **Scenes** play back to back. Give each a `duration`, or an `end` (a GLOBAL time). The last scene defaults to `audio.end`.
- **Audio:** tracks are mixed, padded/trimmed to the exact video length; `duck: {under: "vo"}` lowers music under speech.

`examples/demo/scenario.json` uses most features (regenerate its inputs with `python examples/make_demo_assets.py`).
`examples/art/scenario.json` is a three-scene video made only of built-in illustrations: it needs no input files.

## Built-in illustrations (`art`)

Simple cut-paper drawings generated in code, so a video can be made with no image files at all:

```
"layers": [
  {"id": "sky",     "art": {"kind": "sky", "sun": [0.7, 0.4]},  "z": 30, "fit": "cover"},
  {"id": "city",    "art": {"kind": "skyline", "seed": 3},      "z": 3,  "anchor": "bottom", "pos": [0, 0.4], "screen_width": 3.0},
  {"id": "balloon", "art": "balloon",                           "z": 0,  "pos": [0.3, 0.6], "screen_height": 0.7}
]
```

```
kolaz art list                      # the 31 kinds, one line each
kolaz art show building             # parameters, defaults, a ready-to-paste layer
kolaz art sheet [--palette night]   # LOOK: one picture of all kinds (build/art/sheet.png); --kinds a,b,c for some
kolaz art render building --set floors=12 --set roof=tank -o img/tower.png   # export a transparent PNG
kolaz art palettes                  # palettes and colour tokens
```

- **Kinds:** sky, sun, moon, stars, cloud, hills, mountains, tree, leaves · building, skyline, house · balloon, plane, car,
  boat, rocket, birds, person, portrait · arrow, speech_bubble, burst, star, icon (16 pictograms), bars, pie ·
  scrap, tape, shape · drawing.
- **Drawn at the size the video needs**, per render: an art layer is as sharp at 4K as in a draft, and never triggers
  LOW_RES_ASSET. The same spec is the same drawing at every size (all randomness comes from `seed`).
- **Colours are tokens:** `ink`, `paper`, `light`, `wood`, `c1`..`c5`, `sky1`..`sky3`, `land1`, `land2`, or `#RRGGBB`.
  Tokens follow `style.palette` (`sunset`, `day`, `night`, `pastel`, `retro`, `mono`, or
  `{"base": "day", "colors": ["#0057B8", "#FFD700"]}` for brand colours); `palette` on one art overrides it.
- **Every kind has** `seed` (variation), `texture` (paper mottle), `jitter` (hand-cut imperfection), `flip`.
- **Size:** `screen_height` or `screen_width`; the other side follows the shape. Flexible kinds (sky, hills, skyline,
  cloud, arrow, bars, scrap, shape, ...) also take `aspect`, both sizes, or `fit: "cover"`.
- **Paper edge and shadow** come from `style` like for any cut-out; sky, stars, birds have neither by default, tape no edge.
- **Not in the library?** `"kind": "drawing"` is a small SVG: a `viewbox` and `items` (rect, circle, ellipse, polygon,
  line, path with `M L H V C S Q T Z`), each with `fill`, `stroke`, `opacity`, `rotate`, `erase`. Text stays a `text` layer
  placed over the art (same z, listed after it).

## Using the parts from Python

```python
from kolaz import load_scenario, resolve, evaluate, inspect, render_frame, render_video, validate

report = validate("scenario.json")            # dict: ok, errors, warnings, summary (never raises for scenario problems)
tl     = resolve("scenario.json")             # Timeline (raises ScenarioError with all issues); scale=0.5, size=(w, h)
state  = evaluate(tl, t=3.2)                  # FrameState: plain data for one frame, no GPU, about 0.03 ms
img    = render_frame(tl, t=3.2, overlay=True)   # uint8 HxWx3
report = render_video("scenario.json", draft=True)

from kolaz.art import render, save, sheet     # built-in illustrations: render("balloon", height=900, stripes=7) -> RGBA
from kolaz.audio import analyze               # tempo, beats, onsets of any audio file
from kolaz.encode import VideoWriter          # frames + audio -> mp4 (bt709, yuv420p, faststart)
from kolaz.core import camera, dof            # the projection / parallax / circle-of-confusion maths
```

## Code map

```
kolaz/core/      schema.py (pydantic models = the JSON Schema)   timeline.py (time expressions -> frames)
                 camera.py, dof.py (maths)   evaluate.py (frame -> FrameState)   validate.py   errors.py
                 art.py (parameters of every illustration, palettes, aspect ratios: data only)
kolaz/art/       canvas.py (antialiased drawing surface in units)   shapes.py (one drawer per kind)   __init__.py (render, sheet)
kolaz/assets/    probe.py   text.py (fonts, text raster)   prepare.py (resize, linear premultiply, edge + shadow bake)
kolaz/audio/     analyze.py (decode, beat tracking)   mix.py (gain, fades, ducking)
kolaz/render/    base.py (protocol, transitions, grain)   cpu.py (reference)   gl.py (ModernGL)   overlay.py
kolaz/encode/    video.py (ffmpeg pipe, quality check)
kolaz/pipeline.py   public API used by cli.py and mcp_server.py
```

Rules that keep it composable:
- Dependencies point downwards only. `core` imports nothing but pydantic: no numpy, cv2, GPU or ffmpeg.
- `evaluate()` is a pure function of the frame number. Never add state that accumulates between frames.
- `FrameState` is the seam: evaluators produce it, renderers only draw it. Both renderers must draw the same thing;
  anything that must match exactly (transition masks, grain, blur grid) lives in `render/base.py` or `core/dof.py`.
  `tests/test_pipeline.py::test_gl_and_cpu_renderers_agree` enforces this.
- Wrappers hold no logic. A feature goes into `pipeline.py` or below, then gets a CLI flag and an MCP argument.
- User-facing problems are `Issue`s with a path and a hint, raised as `ScenarioError` (exit 1) or `EnvError` (exit 3).

Where to add things: a layer animation preset → `LayerRuntime._enter/_exit` in `core/evaluate.py` plus the `Anim.preset`
literal in `core/schema.py`; a transition → `transition_plan()` in `render/base.py` plus `Transition.type`; a camera move →
`_move_tracks()` in `core/timeline.py`. Describe new presets in `PRESETS` in `cli.py`.

A new illustration → a model in `core/art.py` (`kind`, `SUMMARY`, parameters; list it in `_MODELS`) plus a
`@draws("<kind>")` function in `art/shapes.py`. The schema, validation, `kolaz art list/show/sheet`, the MCP tools and
`tests/test_art.py` pick it up from the registry. Drawers use only `Canvas` methods and `cv.rng`, in units where the
picture is 1.0 high (y down), so they stay resolution independent. Then run `kolaz art sheet --kinds <kind>` and LOOK.

## MCP server

`kolaz mcp` serves the same pipeline over stdio (needs `mcp>=2`). Tools: `get_reference`, `list_art`, `render_art`
(returns the image), `probe_assets`, `analyze_audio`,
`validate_scenario`, `inspect_frame`, `render_still` and `render_sheet` (return the image), `render_video` (background job),
`job_status`, `doctor`. Register it in a client with: `claude mcp add kolaz -- <path>\.venv\Scripts\python.exe -m kolaz mcp`.

## Limits

- No background removal: cut-outs must be PNGs with alpha.
- Built-in art is flat cut-paper style only. There is no SVG import; `drawing` paths have no arc command (`A`).
- No speech recognition: `word:` expressions need a transcript JSON produced elsewhere.
- Layers are flat and face the camera. Pan/tilt are camera translation plus `roll_deg`; there is no 3D rotation of a layer.
- Blur is Gaussian (no disc/bokeh kernel).
- No per-scene render cache: a change re-renders the requested range. Use `--draft` and `--from/--to` while iterating.
- Encoding is the bottleneck, not drawing: about 25 fps at 1080x1920 and 6 fps at 4K with libx264 on this machine.
  The CPU renderer (`--renderer cpu`) is a slow reference, a few frames per second at 1080p.
- `h264_nvenc`/`hevc_nvenc` need an NVIDIA driver new enough for the installed ffmpeg; `kolaz doctor` says whether they work.
