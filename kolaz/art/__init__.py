"""Built-in illustrations: simple, parametric, drawn in code.

    from kolaz.art import render, save, catalog, describe, sheet

    img = render("balloon", height=900)                              # uint8 HxWx4, straight alpha
    img = render({"kind": "skyline", "seed": 4}, height=600, palette="night")
    img = render("building", height=800, floors=12, columns=3, roof="tank")
    save(img, "img/tower.png")                                       # then use it as a layer `src`

In a scenario nothing has to be rendered by hand: a layer with
`"art": {"kind": "balloon"}` is drawn at exactly the size the video needs.

`catalog()` lists every kind, `describe(kind)` its parameters, `sheet()` draws
them all into one picture. The parameter models live in `kolaz.core.art`, the
drawing code in `kolaz.art.shapes`, the drawing surface in `kolaz.art.canvas`.
"""
from __future__ import annotations

import difflib
import math
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np

from ..core.art import (ART_KINDS, PALETTES, ArtBase, PaletteSpec, art_aspect, catalog, describe, make_spec,
                        resolve_palette)
from ..core.errors import Issue, ScenarioError
from .canvas import Canvas
from .shapes import DRAWERS

MAX_SIDE = 8192
SUPERSAMPLE_BELOW = 1000  # px of height under which a drawing is supersampled
SUPERSAMPLE_PIXELS = 16_000_000  # cap on the supersampled canvas


def _palette(ref: Any) -> dict[str, str]:
    if ref is None or isinstance(ref, (str, PaletteSpec)):
        if isinstance(ref, str) and ref not in PALETTES:
            close = difflib.get_close_matches(ref, list(PALETTES), n=1, cutoff=0.5)
            raise ScenarioError(Issue("ART_UNKNOWN_PALETTE", f"Unknown palette '{ref}'.",
                                      hint=(f"Did you mean '{close[0]}'? " if close else "") + f"Palettes: {', '.join(PALETTES)}."))
        return resolve_palette(ref)
    return resolve_palette(_validated(PaletteSpec, ref))


def _validated(model, data):
    from pydantic import ValidationError

    from ..core.schema import issues_from_validation

    try:
        return model.model_validate(data)
    except ValidationError as e:
        raise ScenarioError(issues_from_validation(e, data, model)) from None


def spec_of(spec: Any, **params: Any) -> ArtBase:
    """Kind name, dict or model (+ keyword parameters) -> validated spec. Raises ScenarioError with hints."""
    if isinstance(spec, ArtBase) and not params:
        return spec
    data = spec.model_dump() if isinstance(spec, ArtBase) else ({"kind": spec} if isinstance(spec, str) else dict(spec))
    data.update(params)
    kind = data.get("kind")
    if kind not in ART_KINDS:
        close = difflib.get_close_matches(str(kind), list(ART_KINDS), n=3, cutoff=0.5)
        raise ScenarioError(Issue("ART_UNKNOWN_KIND", f"Unknown art kind {kind!r}.",
                                  hint=(f"Did you mean {', '.join(repr(c) for c in close)}? " if close else "")
                                  + f"Kinds: {', '.join(ART_KINDS)}."))
    return _validated(ART_KINDS[kind], data)


def render_spec(spec: ArtBase, width: int, height: int, palette: Any = None) -> np.ndarray:
    """Draw a validated spec at an exact pixel size. `palette` is the default (the scenario's); the spec's own wins."""
    # Small pictures are drawn larger and averaged down, so thin details (windows, ropes) keep their true
    # weight at draft and thumbnail sizes; large ones are drawn directly.
    ss = max(1, min(4, math.ceil(SUPERSAMPLE_BELOW / max(1, height)), int(math.sqrt(SUPERSAMPLE_PIXELS / (width * height)))))
    cv = Canvas(width * ss, height * ss, _palette(spec.palette or palette), spec.seed, spec.jitter)
    cv.w = width / height  # exact proportions, whatever the rounding of the pixel size
    if spec.flip:
        with cv.view(flip_x=True, box=(cv.w, 1.0)):
            DRAWERS[spec.kind](cv, spec)  # type: ignore[attr-defined]
    else:
        DRAWERS[spec.kind](cv, spec)  # type: ignore[attr-defined]
    return cv.finish(spec.texture, (width, height))


def render(spec: Any, height: Optional[int] = None, width: Optional[int] = None, palette: Any = None,
           **params: Any) -> np.ndarray:
    """Kind name, dict or model -> uint8 RGBA image (straight alpha).

    Give `height` or `width` in pixels (default: height 512); the other side follows from the shape's
    proportions. Kinds with a flexible aspect accept both. Extra keyword arguments are shape parameters.
    """
    sp = spec_of(spec, **params)
    both = width / height if (width and height and sp.FLEXIBLE) else None
    aspect = art_aspect(sp, both)
    if height is None and width is None:
        height = 512
    if height is None:
        height = max(1, round(width / aspect))  # type: ignore[operator]
    if width is None or both is None:
        width = max(1, round(height * aspect))
    if max(width, height) > MAX_SIDE:
        raise ScenarioError(Issue("ART_TOO_LARGE", f"Requested {width}x{height} px; the limit is {MAX_SIDE} px a side."))
    return render_spec(sp, int(width), int(height), palette)


def save(img: np.ndarray, path: Path | str) -> Path:
    from PIL import Image

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(p)
    return p


def on_paper(img: np.ndarray, background: str = "#EFE9DD", shadow: bool = True) -> np.ndarray:
    """Flatten an RGBA drawing onto a plain background with a soft shadow, as a quick preview (uint8 RGB)."""
    import cv2

    from .canvas import rgb255

    h, w = img.shape[:2]
    a = img[..., 3:4].astype(np.float32) / 255.0
    out = np.empty((h, w, 3), np.float32)
    out[...] = rgb255(background)
    if shadow:
        soft = max(1.0, h / 70)
        dy, dx = int(round(soft * 1.2)), int(round(soft * 0.8))
        sh = cv2.GaussianBlur(a[..., 0], (0, 0), soft)
        sh = np.pad(sh, ((dy, 0), (dx, 0)))[:h, :w]
        out *= 1.0 - 0.3 * sh[..., None]
    return np.rint(out * (1.0 - a) + img[..., :3].astype(np.float32) * a).astype(np.uint8)


def sheet(kinds: Optional[Sequence[Any]] = None, palette: Any = None, cell: int = 300, columns: Optional[int] = None,
          seed: Optional[int] = None, background: str = "#EFE9DD") -> np.ndarray:
    """One picture of many illustrations with their names: the quickest way to see what is available.

    `kinds`: kind names or full specs (default: every kind). Returns uint8 RGB.
    """
    from PIL import Image, ImageDraw, ImageFont

    items = list(kinds) if kinds else list(ART_KINDS)
    specs = []
    for it in items:
        if isinstance(it, str) and ART_KINDS.get(it) is not None and any(f.is_required() for f in ART_KINDS[it].model_fields.values()):
            it = describe(it)["example_layer"]["art"]
        sp = spec_of(it)
        specs.append(sp.model_copy(update={"seed": seed}) if seed is not None else sp)
    n = len(specs)
    columns = columns or max(1, min(n, round((n * 1.5) ** 0.5)))
    rows = -(-n // columns)
    gap, cap = max(6, cell // 30), max(16, cell // 11)
    out = Image.new("RGB", (gap + columns * (cell + gap), gap + rows * (cell + cap + gap)), (20, 20, 20))
    draw = ImageDraw.Draw(out)
    try:
        font = ImageFont.load_default(size=max(11, cap - 6))
    except TypeError:  # older Pillow
        font = ImageFont.load_default()
    inner = cell - 2 * max(8, cell // 12)
    for i, sp in enumerate(specs):
        aspect = art_aspect(sp)
        w, h = (inner, max(8, round(inner / aspect))) if aspect >= 1 else (max(8, round(inner * aspect)), inner)
        tile = np.empty((cell, cell, 4), np.uint8)
        tile[...] = (0, 0, 0, 0)
        y0, x0 = (cell - h) // 2, (cell - w) // 2
        tile[y0 : y0 + h, x0 : x0 + w] = render_spec(sp, w, h, palette)
        x, y = gap + (i % columns) * (cell + gap), gap + (i // columns) * (cell + cap + gap)
        out.paste(Image.fromarray(on_paper(tile, background)), (x, y))
        label = sp.kind + (f" ({sp.name})" if sp.kind == "icon" else "")  # type: ignore[attr-defined]
        draw.text((x + 3, y + cell + 2), label, font=font, fill=(225, 225, 225))
    return np.asarray(out)


__all__ = ["ART_KINDS", "Canvas", "DRAWERS", "catalog", "describe", "make_spec", "on_paper", "render", "render_spec",
           "save", "sheet", "spec_of"]
