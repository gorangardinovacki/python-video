---
name: kolaz-collage-video
description: Make or revise a kolaz 2.5D collage explainer video from stills, built-in art and audio, following the production manual in docs/PRODUKCIJA.md. Use when the user asks for a collage or cut-paper explainer, a scenario.json for kolaz, a revision of an existing kolaz video, a vertical cut of one, or a brief for another AI service to make one.
---

# kolaz collage video

The manual is `docs/PRODUKCIJA.md` (in Serbian). The rules are `kolaz rules` (machine-readable with `--json`).
Read both before the first scenario. The tool's own reference is `CLAUDE.md` and `kolaz presets`.

## Order of work

1. **Brief.** Write down topic, audience, main message, language, platforms, target length, sources, available
   assets and audio. Separate "about 100 seconds" from "use this exact recording". Do not start a final render while
   length, scene order and the key text are still changing.
2. **Sources.** Open each source the user gives you. Separate confirmed facts, interpretation, disputed points and
   illustrative reconstructions. Never invent quotes, letters, signatures or archive documents. Label invented
   interiors as illustrative.
3. **Audio first when there is one.** `kolaz probe audio/`, then `kolaz audio analyze` if cutting on rhythm. Keep the
   original file unchanged and note its hash. If the recording already has music, do not add a second bed. Speech
   must be covered completely: check the first and last seconds.
4. **Asset plan.** Give every picture an ID (for example `M04`, `B07`). Adjacent scenes with different text must not
   share a character illustration or a background. Renaming, cropping or zooming the same file does not make it new.
   Generate or build the missing variants before the final render. Use `kolaz art list` and `kolaz art render` when
   no image exists.
5. **scenario.json.** Start from `kolaz init` or `kolaz schema --example`. Use depth planes (background 20 to 40,
   subject 0, near element -3 to -5). Give every text layer the production font (Roboto, embedded) explicitly.
6. **Check.** Run until clean:
   `kolaz validate scenario.json --production --font Roboto --json`
   Fix every error. Read the warnings; a DEPTH_PLANES warning is a real design problem, not noise.
7. **Look.** `kolaz inspect scenario.json --at T` for numbers, `kolaz still scenario.json --at T --overlay` for each
   scene start, middle and end, and the extremes of every zoom. Check faces are whole for the whole time they are
   visible, text is readable, and no empty frame shows. `kolaz sheet scenario.json --count 12` for the whole timeline.
8. **Draft, then final.** `kolaz render scenario.json --draft` for motion and timing, then `kolaz render scenario.json`.
   Check the final file with ffprobe and extract frames from the decoded MP4: opening, middle scenes, closing frame.
9. **Report** in three parts: what was measured, what was looked at, what is still open. Do not write "everything
   is checked" when only the title frame was viewed or the audio was not listened to in full.

## Rules that are easy to break

- Every text layer uses the one production font. `validate --font Roboto` checks this; it cannot check that the font
  looks right, so look at a still.
- Faces stay whole, including during zooms, pans and crossfades. Another layer or text never covers a face. No
  automatic check exists for this: review stills.
- Characters and shared illustrations are real PNG cut-outs (alpha). `kolaz probe` shows `alpha_used`.
- A vertical version is composed for 9:16 (`kolaz render --size 9:16` plus a new layout). Never stretch or
  centre-crop a horizontal film into it.
- Do not change a finished video because a rule is new. Apply the full current rule set in the next requested revision.
- Historical accuracy and claims about people: sourced, labelled, not sensational.

## Handing the job to another AI service

Use the brief in section 14 of `docs/PRODUKCIJA.md`. Attach: the manual, `kolaz rules --json`, `scenario.json`, the
asset manifest with prompts and hashes, the original audio, and an example of the wanted look. Ask for
`kolaz validate ... --production --font Roboto` to pass and for the stills and the decoded final file to be reviewed.
