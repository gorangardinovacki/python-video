"""Text layers: font lookup and rasterisation to an RGBA image (Pillow)."""
from __future__ import annotations

import difflib
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..core.errors import Issue, ScenarioError
from ..core.schema import TextSpec, parse_color

_DEFAULT_CANDIDATES = (
    "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "Helvetica.ttc", "arial.ttf",
)
_MEASURE_PX = 100


def _font_dirs() -> list[Path]:
    dirs: list[Path] = []
    if sys.platform == "win32":
        dirs.append(Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            dirs.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
    elif sys.platform == "darwin":
        dirs += [Path("/System/Library/Fonts"), Path("/Library/Fonts"), Path.home() / "Library" / "Fonts"]
    else:
        dirs += [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".fonts",
                 Path.home() / ".local" / "share" / "fonts"]
    return [d for d in dirs if d.is_dir()]


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower())


@lru_cache(maxsize=1)
def _font_index() -> dict[str, str]:
    """Normalised 'family style', 'family' and file stem -> path, for every installed font."""
    index: dict[str, str] = {}
    for d in _font_dirs():
        for f in d.rglob("*"):
            if f.suffix.lower() not in (".ttf", ".otf", ".ttc"):
                continue
            index.setdefault(_norm(f.stem), str(f))
            try:
                family, style = ImageFont.truetype(str(f), 12).getname()
            except Exception:
                continue
            index.setdefault(_norm(f"{family} {style}"), str(f))
            if style and style.lower() in ("regular", "normal", "book", "roman"):
                index.setdefault(_norm(family), str(f))
    return index


@lru_cache(maxsize=64)
def find_font(name: str | None, base_dir: str) -> str | None:
    """Path of a font file, or None for Pillow's built-in font."""
    if name is None:
        for cand in _DEFAULT_CANDIDATES:
            try:
                ImageFont.truetype(cand, 12)
                return cand
            except OSError:
                continue
        return None
    for cand in (Path(name), Path(base_dir) / name, Path(base_dir) / "fonts" / name):
        if cand.is_file():
            return str(cand)
    index = _font_index()
    key = _norm(Path(name).stem if name.lower().endswith((".ttf", ".otf", ".ttc")) else name)
    if key in index:
        return index[key]
    close = difflib.get_close_matches(key, list(index), n=4, cutoff=0.6)
    raise ScenarioError(Issue(
        "FONT_NOT_FOUND", f"Font '{name}' was not found as a file or an installed font.",
        hint=("Close matches (normalised names): " + ", ".join(close) + ". " if close else "")
        + "Give a path to a .ttf/.otf relative to the scenario, or omit 'font' for the default.",
    ))


def _load(font_path: str | None, px: int):
    if font_path is None:
        return ImageFont.load_default(size=px)
    return ImageFont.truetype(font_path, px)


def _layout(spec: TextSpec, font, px: int):
    spacing = (spec.line_spacing - 1.0) * px
    probe = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = probe.multiline_textbbox((0, 0), spec.content, font=font, spacing=spacing, align=spec.align)
    pad = spec.label.pad * px if spec.label else 0.06 * px
    w = int(round(r - l + 2 * pad))
    h = int(round(b - t + 2 * pad))
    return max(2, w), max(2, h), pad - l, pad - t, spacing


def measure_text(spec: TextSpec, base_dir: str) -> tuple[int, int]:
    font = _load(find_font(spec.font, base_dir), _MEASURE_PX)
    w, h, *_ = _layout(spec, font, _MEASURE_PX)
    return w, h


def render_text(spec: TextSpec, base_dir: str, target_h: int) -> Image.Image:
    """Rasterise so the whole block (including label padding) is about `target_h` pixels tall."""
    path = find_font(spec.font, base_dir)
    _w0, h0 = measure_text(spec, base_dir)
    px = max(6, int(round(_MEASURE_PX * target_h / h0)))
    font = _load(path, px)
    w, h, ox, oy, spacing = _layout(spec, font, px)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if spec.label:
        r, g, b = (int(round(c * 255)) for c in parse_color(spec.label.color))
        radius = spec.label.radius * px
        if radius > 0:
            draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=(r, g, b, 255))
        else:
            draw.rectangle((0, 0, w, h), fill=(r, g, b, 255))
    r, g, b = (int(round(c * 255)) for c in parse_color(spec.color))
    draw.multiline_text((ox, oy), spec.content, font=font, fill=(r, g, b, 255), spacing=spacing, align=spec.align)
    return img
