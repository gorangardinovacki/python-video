"""Cheap facts about input files: image size and alpha, audio duration."""
from __future__ import annotations

import difflib
from pathlib import Path
from typing import Any

from PIL import Image

from ..core.errors import Issue
from ..core.schema import Layer, Scenario, layer_aspect

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif"}
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aif", ".aiff"}


def probe_image(path: Path | str, check_alpha: bool = True) -> dict[str, Any]:
    p = Path(path)
    with Image.open(p) as im:
        w, h = im.size
        if im.getexif().get(0x0112) in (5, 6, 7, 8):  # rotated by EXIF orientation
            w, h = h, w
        has_alpha = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
        info: dict[str, Any] = {
            "path": str(p), "kind": "image", "width": w, "height": h,
            "aspect": round(w / h, 4), "format": im.format, "has_alpha": has_alpha,
        }
        if has_alpha and check_alpha:
            lo, hi = im.convert("RGBA").getchannel("A").getextrema()
            info["alpha_used"] = lo < 250
            if not info["alpha_used"]:
                info["note"] = "has an alpha channel but is fully opaque: it will be treated as a rectangular photo"
        elif not has_alpha:
            info["note"] = "no alpha: drawn as a rectangular photo cut-out (paper edge around the rectangle)"
    return info


def probe_audio(path: Path | str) -> dict[str, Any]:
    from ..tools import ffprobe

    data = ffprobe(path)
    stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if stream is None:
        raise ValueError("no audio stream")
    duration = float(stream.get("duration") or data.get("format", {}).get("duration") or 0.0)
    return {
        "path": str(path), "kind": "audio", "duration": round(duration, 4),
        "sample_rate": int(stream.get("sample_rate", 0)), "channels": int(stream.get("channels", 0)),
        "codec": stream.get("codec_name"),
    }


def probe(paths: list[str | Path]) -> list[dict[str, Any]]:
    """Probe files; directories are expanded (non-recursive)."""
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in IMAGE_EXT | AUDIO_EXT)
        else:
            files.append(p)
    out: list[dict[str, Any]] = []
    for f in files:
        if not f.exists():
            out.append({"path": str(f), "error": "file not found"})
            continue
        try:
            ext = f.suffix.lower()
            out.append(probe_image(f) if ext in IMAGE_EXT else probe_audio(f))
        except Exception as e:  # unreadable or unsupported
            out.append({"path": str(f), "error": f"{type(e).__name__}: {e}"})
    return out


def missing_file_issue(code: str, what: str, rel: str, resolved: Path, path: str) -> Issue:
    siblings = [f.name for f in resolved.parent.iterdir()] if resolved.parent.is_dir() else []
    close = difflib.get_close_matches(resolved.name, siblings, n=3, cutoff=0.5)
    hint = f"Looked for {resolved}. "
    if close:
        hint += f"Files with similar names in that folder: {close}."
    elif not resolved.parent.is_dir():
        hint += f"The folder {resolved.parent} does not exist. Paths are relative to the scenario file."
    else:
        hint += "Paths are relative to the scenario file."
    patch = None
    if close:
        patch = {"op": "replace", "path": path, "value": str(Path(rel).parent / close[0]).replace("\\", "/")}
    return Issue(code, f"{what} '{rel}' was not found.", path, hint=hint, suggested_patch=patch)


def measure_layers(scenario: Scenario) -> tuple[dict[str, float], dict[str, dict[str, Any]], list[Issue]]:
    """Aspect ratio of every layer, source image sizes, and issues for missing/unreadable files."""
    from .text import measure_text

    aspects: dict[str, float] = {}
    sources: dict[str, dict[str, Any]] = {}
    issues: list[Issue] = []
    out = scenario.output
    for i, sc in enumerate(scenario.scenes):
        for j, ly in enumerate(sc.layers):
            key, path = f"{sc.id}/{ly.id}", f"/scenes/{i}/layers/{j}"
            try:
                aspects[key] = _aspect(ly, scenario, key, path, sources, issues, out.width / out.height)
            except Exception as e:
                from ..core.errors import ScenarioError

                if isinstance(e, ScenarioError):
                    for iss in e.issues:
                        iss.path = iss.path or f"{path}/text/font"
                    issues += e.issues
                else:
                    issues.append(Issue("ASSET_UNREADABLE", f"Layer '{ly.id}': {type(e).__name__}: {e}", path))
                aspects[key] = 1.0
    return aspects, sources, issues


def _aspect(ly: Layer, scenario: Scenario, key, path, sources, issues, frame_aspect: float) -> float:
    from .text import measure_text

    if ly.kind == "image":
        p = scenario.resolve_path(ly.src)  # type: ignore[arg-type]
        if not p.is_file():
            issues.append(missing_file_issue("ASSET_NOT_FOUND", "Image", ly.src, p, f"{path}/src"))  # type: ignore[arg-type]
            return 1.0
        info = probe_image(p, check_alpha=False)
        sources[key] = info
        return info["width"] / info["height"]
    if ly.kind == "text":
        w, h = measure_text(ly.text_spec(), str(scenario.base_dir))
        return w / h
    if ly.kind == "art":
        return layer_aspect(ly, frame_aspect)
    if ly.screen_width is not None and ly.screen_height is not None:
        return ly.screen_width / ly.screen_height
    return frame_aspect
