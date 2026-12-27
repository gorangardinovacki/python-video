---
name: Goran1
description: House style "Goran1" for vertical (1080x1920) text-reveal videos — navy background, champagne Roboto Black type, one word per line with the main words larger, letters fly in from the camera and drop into place. Use when the user says "Goran1", "isti stil kao pobeda", or asks for a video in this style.
---

# Goran1 — navy / Roboto Black vertical text-reveal

Reference implementation: `my-video/tamara1-pobeda.html` (project at `c:\Users\Goran\Documents\Video Editing\my-video`).
Render output goes to `my-video/renders/`. Copy that file as the starting point for a new composition, change the id and the LINES block.

## Canvas
- Size: **1080 × 1920** (9:16). `<meta name="viewport" content="width=1080, height=1920">`; `html, body, #root` all 1080×1920, `overflow: hidden`.
- Root div: `data-composition-id="<unique-id>" data-start="0" data-duration="15" data-width="1080" data-height="1920" data-fps="60"`.
- Duration **15 s**, fps **60**. Language `lang="sr"` (keep š, č, ć, ž, đ).

## Colors (tokens on :root)
- `--navy: #0B1A3A` — background (`html, body, #root`).
- `--champagne: #FBE1B0` — all text.

## Typography
- Font: **Roboto, weight 900 (Black)**.
  - Google Fonts: `https://fonts.googleapis.com/css2?family=Roboto:wght@900&display=swap`
  - CSS: `font-family: "Roboto", Arial, sans-serif; font-weight: 900;`
  - Preload: `document.fonts.load('900 150px "Roboto"')` before `build()`.
- `letter-spacing: -1px`, `line-height: 1.15`, `text-align: center`, `white-space: nowrap`, `left: 0; width: 1080px`, absolute at `top = y`, `transform-origin: 50% 50%`.

## Layout: one word per line
Each word gets its own line. Main words ("key" words) are a notch bigger than the supporting ones.
Reference (Pobeda je jedina opcija):

| id | text | size px | y | start s | letter stagger s | dur s | ease |
|---|---|---|---|---|---|---|---|
| l1 | Pobeda | 200 | 600 | 0.6 | 0.12 | 0.45 | default |
| l2 | je | 170 | 850 | 2.2 | 0.12 | 0.45 | default |
| l3 | jedina | 200 | 1100 | 3.6 | 0.12 | 0.45 | default |
| l4 | opcija | 170 | 1350 | 5.2 | 0.12 | 0.50 | expo.out |

Spacing ~250 px between line tops. Starts step ~1.4–1.6 s. No pauses. Hold the finished frame until **15.0 s** (`tl.set({}, {}, 15)`).
When writing new text: keep every word ≤ ~6 letters at 200 px to stay inside 1080 px with margin; check the longest line visually.

## Letter animation ("fly out of camera, shrink, rotate, drop into place")
For letter index `k` (spaces not counted), `t = start + k*stag`:
- Opacity 0 → 1 over `dur * 0.5`, `sine.out`.
- `scale` `big` → 1, `rotation` `rot` → 0, `y` `-140` → 0 over `dur`, ease `back.out(1.2)` (or the line's `ease`).
  - `big = 3.2 + ((k*13) % 5) * 0.2`
  - `rot = ((k*47) % 60) - 30`
  - Deterministic — never `Math.random()`.
- No blur, no per-letter filter.

Structure: `.line` → `.word` spans → `.ch` spans; spaces are text nodes between words. Register `window.__timelines["<id>"] = gsap.timeline({ paused: true })`.

## Workflow
1. Copy `tamara1-pobeda.html` to a new file, rename the composition id in all three places (`data-composition-id`, `__timelines` key, and the file name).
2. Edit the LINES block for the new text.
3. Render: `cd my-video && npx --yes hyperframes@0.9.100 render -c <file>.html -o renders/<file>.mp4`
   (Snapshot by composition id doesn't work for these files; use `snapshot --at <s>` only on root `index.html`.)
4. Tell the user the output path. Note that visual frames were not checked unless they were.
