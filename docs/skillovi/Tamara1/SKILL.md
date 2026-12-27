---
name: Tamara1
description: House style for the "Tamara1" vertical (1080x1920) text-reveal video — burgundy/champagne palette, Cinzel Decorative Bold type, stacked Serbian lines that fly in from the camera and drop into place. Use when making or editing a video in this style, or when the user says "Tamara1", "isti stil", or "kao vertical-reveal".
---

# Tamara1 — vertical text-reveal style

Reference implementation: `my-video/vertical-reveal.html` (project at `c:\Users\Goran\Documents\Video Editing\my-video`).
Render output goes to `my-video/renders/`.

## Canvas
- Size: **1080 × 1920** (9:16 vertical). `<meta name="viewport" content="width=1080, height=1920">`, `html, body, #root` all 1080×1920, `overflow: hidden`.
- Root div: `data-composition-id="vertical-reveal" data-start="0" data-duration="15" data-width="1080" data-height="1920" data-fps="60"`.
- Duration: **15 s**, fps **60**.
- Language: `lang="sr"` (Serbian Latin text, keep š, č, ć, ž, đ).

## Colors (tokens on :root)
- `--burgundy: #5E0000` — background (`html, body, #root`).
- `--champagne: #FBE1B0` — all text color.

## Typography
- Font: **Cinzel Decorative, weight 700**.
  - Google Fonts link: `https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&display=swap`
  - CSS: `font-family: "Cinzel Decorative", Georgia, serif;`
  - Preload: `document.fonts.load('700 106px "Cinzel Decorative"')` before `build()`.
- `letter-spacing: -1px`, `line-height: 1.15`, `text-align: center`, `white-space: nowrap`, `left: 0; width: 1080px`.
- Each line is absolutely positioned at `top = y` with `transform-origin: 50% 50%`.

## Lines (current sizes, after shrinking for Cinzel's width)
| id | text | size px | y | start s | letter stagger s | dur s | extras |
|---|---|---|---|---|---|---|---|
| l1 | Pronadji sebe | 92 | 540 | 0.6 | 0.11 | 0.38 | pauseAt 8, pauseLen 0.12 |
| l2 | u lavirintu | 78 | 680 | 2.3 | 0.10 | 0.45 | — |
| l3 | partnerskih odnosa | 76 | 810 | 4.0 | 0.095 | 0.42 | pauseAt 11, pauseLen 0.15 |
| l4 | i prepoznaj | 78 | 960 | 6.3 | 0.10 | 0.40 | pauseAt 1, pauseLen 0.12, firstDur 0.55 |
| l5 | znake | 78 | 1090 | 8.0 | 0.14 | 0.40 | — |
| l6 | uspešne veze | 104 | 1250 | 9.1 | 0.165 | 0.60 | pauseAt 7, pauseLen 0.20, ease "expo.out" |

Hold the finished sentence until **15.0 s** (`tl.set({}, {}, 15)`).

## Letter animation ("fly out of camera, shrink, rotate, drop into place")
Per letter `k` (spaces not counted), time `t = start + k*stag` (+ `pauseLen` if `k >= pauseAt`):
- Opacity 0 → 1 over `dur * 0.5`, `sine.out`.
- Scale `big` → 1, rotation `rot` → 0, y `-140` → 0 over `dur`, ease `back.out(1.2)` (or line's `ease`).
  - `big = 3.2 + ((k*13) % 5) * 0.2` (3.2–4.0×)
  - `rot = ((k*47) % 60) - 30` (−30…29°)
  - Deterministic: never use `Math.random()`.
- No blur, no per-letter filter.

Structure: each line is split into `.word` spans containing `.ch` spans; spaces are text nodes between words. Register `window.__timelines["vertical-reveal"] = gsap.timeline({ paused: true })`.

## Workflow
1. Edit the composition, keep the values above unless the user asks to change them.
2. Render: `cd my-video && npx --yes hyperframes@0.9.100 render -c vertical-reveal.html -o renders/vertical-reveal_cinzel.mp4`
   (Snapshot by composition id fails for this file — use `snapshot --at <s>` only for the root `index.html`.)
3. Confirm output file and tell the user the path.

## Notes
- Cinzel Decorative is a display face: lowercase Serbian text shows as caps/small caps; check š/č/ž glyph fallback when reviewing.
- Shrinking the sizes was needed for Cinzel's width; if the font changes, re-check that no line nears the 1080 px edges.
