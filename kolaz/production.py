"""Production rules for finished collage videos (the manual is docs/PRODUKCIJA.md).

`RULES` is the catalogue: every rule of the manual, with its priority (MUST or SHOULD) and how it is
checked. `check()` decides the rules that can be decided from the scenario file alone. Everything else
(faces inside the frame, historical accuracy, listening to the audio) needs a person looking at stills
and the final file; the catalogue says so, so nobody mistakes a passing validate for a finished review.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Any

from .core.errors import Issue
from .core.schema import Layer, Scenario

AUTO = "kolaz validate --production"


@dataclass(frozen=True)
class Rule:
    id: str
    priority: str  # "MUST" | "SHOULD"
    text: str
    checked_by: str  # a command that decides it, or "manual"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


RULES: tuple[Rule, ...] = (
    Rule("FONT_SINGLE_FAMILY", "MUST",
         "All text uses one font family (for example Roboto), embedded in the project: titles, dates, captions and the closing call.",
         "kolaz validate --production --font <FAMILY>"),
    Rule("VARIETY_ADJACENT", "MUST",
         "When the text changes between neighbouring scenes, no illustration or background may be the same in both. "
         "Same file content (SHA-256), or the same art spec, counts as the same. Crop, zoom, blur, recolour or rename do not count as new.",
         AUTO),
    Rule("DEPTH_PLANES", "SHOULD",
         "Each scene has at least two depth planes for its picture layers (three when possible).",
         AUTO),
    Rule("AUDIO_COMPLETE", "MUST",
         "The whole approved narration is in the video; speech is not cut at the start or the end.",
         "kolaz validate (AUDIO_TRUNCATED)"),
    Rule("FINAL_FFPROBE", "MUST",
         "After the render, the final file is checked with ffprobe and decoded (size, fps, frame count, codec, audio); "
         "a 'render finished' message is not enough.",
         "kolaz render (checks the output automatically)"),
    Rule("FACES_WHOLE", "MUST",
         "Every visible face stays whole in the frame for the whole time it is visible, including zooms, pans and crossfades. "
         "Another layer or text never covers a face.",
         "manual: kolaz still --overlay at the start, middle and end of each zoom"),
    Rule("NEW_ILLUSTRATION_FOR_NEW_TEXT", "MUST",
         "A scene with different text gets a different illustration of the character and a different background; "
         "the same picture with another background does not count.",
         "manual (VARIETY_ADJACENT checks the neighbours automatically)"),
    Rule("ILLUSTRATED_BACKGROUNDS", "SHOULD",
         "Prefer illustrated cities and interiors that fit the period; use plain paper backgrounds rarely.",
         "manual"),
    Rule("CUTOUTS_HAVE_ALPHA", "MUST",
         "Characters and shared illustrations are true PNG cut-outs (real alpha). Cities and interiors stay opaque.",
         "manual: kolaz probe (alpha_used) and a check on a light and a dark background"),
    Rule("SMOOTH_MOTION", "SHOULD",
         "Motion is more pronounced than a slideshow but smooth; a stronger zoom is allowed while faces stay whole. "
         "Prefer linked camera moves and depth between layers.",
         "manual: kolaz inspect at the zoom extremes"),
    Rule("TEXT_SETTLES", "SHOULD",
         "Text enters, settles and then stays still while the camera moves behind it.",
         "manual"),
    Rule("SAFE_ZONE", "SHOULD",
         "Important text and faces stay out of the platform's overlay areas (username, caption, buttons). "
         "Check the current platform guidance; do not treat one measured zone as a permanent standard.",
         "manual"),
    Rule("ORIGINAL_AUDIO_KEPT", "MUST",
         "The approved original recording is never overwritten. Mixes and working copies have other names.",
         "manual (keep the hash of the original in the project notes)"),
    Rule("NO_DUPLICATE_MUSIC", "MUST",
         "If the recording already has music, no second music bed is added automatically. New music is quiet and has a known licence.",
         "manual"),
    Rule("NO_INVENTED_SOURCES", "MUST",
         "No invented quotes, letters, signatures, formulas or archive documents. Invented scenes are labelled as illustrative reconstructions.",
         "manual"),
    Rule("SEPARATE_VERTICAL_CUT", "MUST",
         "A vertical version is composed for its format. A horizontal film is not stretched or centre-cropped into 9:16.",
         "manual"),
)

# words that may follow a family name in a font file or installed name: 'Roboto-Bold', 'Roboto[wdth,wght]'
_STYLE_WORDS = {
    "regular", "bold", "italic", "bolditalic", "light", "medium", "black", "thin", "semibold", "extrabold",
    "extralight", "book", "normal", "oblique", "condensed", "semicondensed", "variable", "wdth", "wght",
}


def catalogue() -> list[dict[str, Any]]:
    return [r.to_dict() for r in RULES]


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _fingerprint(ly: Layer, sc: Scenario) -> str | None:
    """Identity of the picture behind a layer: file content, or the full art spec. None for text and paper."""
    if ly.kind == "image":
        p = sc.resolve_path(ly.src)  # type: ignore[arg-type]
        if not p.is_file():
            return None  # a missing file is reported by the asset checks
        return "file:" + _sha256(p)
    if ly.kind == "art":
        spec = ly.art.model_dump(mode="json") if hasattr(ly.art, "model_dump") else str(ly.art)
        return "art:" + json.dumps(spec, sort_keys=True, default=str)
    return None


def _tokens(text: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if t]


def _font_matches(font: str, family: str) -> bool:
    """'Roboto', 'Roboto-Bold.ttf' and 'assets/fonts/Roboto[wdth,wght].ttf' match 'Roboto'.
    'RobotoMono-Regular.ttf' and 'Roboto Mono' do not: another family name follows the family."""
    stem = re.sub(r"\.(ttf|otf|ttc)$", "", font.replace("\\", "/").rsplit("/", 1)[-1], flags=re.IGNORECASE)
    want, got = _tokens(family), _tokens(stem)
    return got[: len(want)] == want and all(t in _STYLE_WORDS for t in got[len(want):])


def _check_font(sc: Scenario, family: str) -> list[Issue]:
    out: list[Issue] = []
    for i, scene in enumerate(sc.scenes):
        for j, ly in enumerate(scene.layers):
            if ly.kind != "text":
                continue
            path = f"/scenes/{i}/layers/{j}/text"
            font = ly.text_spec().font
            if not font:
                out.append(Issue(
                    "FONT_NOT_SET", f"Text layer '{scene.id}/{ly.id}' has no font; Pillow's built-in default would be used.",
                    path, "error", f"Set the font to '{family}' (a file path or an installed name).",
                ))
            elif not _font_matches(font, family):
                out.append(Issue(
                    "FONT_MISMATCH", f"Text layer '{scene.id}/{ly.id}' uses '{font}'; the production font is '{family}'.",
                    path, "error", f"Use '{family}' on every text layer.",
                ))
    return out


def _check_variety(sc: Scenario) -> list[Issue]:
    out: list[Issue] = []
    scenes = []
    for scene in sc.scenes:
        texts = frozenset(ly.text_spec().content for ly in scene.layers if ly.kind == "text")
        pictures: dict[str, str] = {}
        for ly in scene.layers:
            fp = _fingerprint(ly, sc)
            if fp is not None:
                pictures.setdefault(fp, ly.id)
        scenes.append((scene.id, texts, pictures))
    for k in range(1, len(scenes)):
        (prev_id, prev_text, prev_pics), (cur_id, cur_text, cur_pics) = scenes[k - 1], scenes[k]
        if prev_text == cur_text:
            continue
        for fp in sorted(set(prev_pics) & set(cur_pics)):
            out.append(Issue(
                "VARIETY_ADJACENT",
                f"Scenes '{prev_id}' and '{cur_id}' have different text but share the picture "
                f"'{cur_pics[fp]}' (same file content or same art spec).",
                f"/scenes/{k}/layers", "error",
                "Give the second scene its own illustration and background: another pose, expression, view or period. "
                "Renaming, cropping or zooming the same file does not make it new.",
            ))
    return out


def _check_depth(sc: Scenario, minimum: int) -> list[Issue]:
    out: list[Issue] = []
    for i, scene in enumerate(sc.scenes):
        planes = {ly.z for ly in scene.layers if ly.kind != "text"}
        if len(planes) < minimum:
            out.append(Issue(
                "DEPTH_PLANES",
                f"Scene '{scene.id}' has {len(planes)} depth plane(s) for its picture layers; {minimum} are recommended.",
                f"/scenes/{i}/layers", "warning",
                "Put the background further away (z 20 to 40), the subject at z 0 and, if possible, a near element (z -3 to -5).",
            ))
    return out


def check(sc: Scenario, font: str | None = None, min_depth_planes: int = 2) -> list[Issue]:
    """Issues for the production rules that a scenario can decide. `font` turns on FONT_SINGLE_FAMILY."""
    issues: list[Issue] = []
    if font:
        issues += _check_font(sc, font)
    issues += _check_variety(sc)
    issues += _check_depth(sc, min_depth_planes)
    return issues
