"""Debug overlay and contact sheets, drawn with Pillow on finished frames."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..core.state import FrameState

_COLORS = ["#FF3B30", "#34C759", "#0A84FF", "#FF9F0A", "#BF5AF2", "#64D2FF", "#FFD60A", "#FF375F"]


def _font(px: int):
    for name in ("consola.ttf", "DejaVuSansMono.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def _label(draw: ImageDraw.ImageDraw, xy, text: str, font, fill: str) -> None:
    l, t, r, b = draw.textbbox(xy, text, font=font)
    draw.rectangle((l - 3, t - 2, r + 3, b + 2), fill=(0, 0, 0, 190))
    draw.text(xy, text, font=font, fill=fill)


def draw_overlay(frame: np.ndarray, state: FrameState) -> np.ndarray:
    """Outline every layer and label it with id, z and blur; show camera and time."""
    img = Image.fromarray(frame).convert("RGBA")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(over)
    W, H = img.size
    px = max(11, int(min(W, H) / 52))
    font = _font(px)
    line = max(1, px // 7)
    p = state.passes[-1] if state.transition is None else state.passes[1 if state.transition.progress >= 0.5 else 0]

    # safe-area thirds and centre cross
    for f in (1 / 3, 2 / 3):
        draw.line((W * f, 0, W * f, H), fill=(255, 255, 255, 40), width=1)
        draw.line((0, H * f, W, H * f), fill=(255, 255, 255, 40), width=1)
    draw.line((W / 2 - px, H / 2, W / 2 + px, H / 2), fill=(255, 255, 255, 160), width=line)
    draw.line((W / 2, H / 2 - px, W / 2, H / 2 + px), fill=(255, 255, 255, 160), width=line)

    used: list[tuple[float, float]] = []
    for i, ls in enumerate(p.layers):
        color = _COLORS[i % len(_COLORS)]
        pts = ls.corners()
        draw.line(pts + [pts[0]], fill=color, width=line, joint="curve")
        focus = "sharp" if ls.blur_px < 0.3 else f"blur {ls.blur_px:.1f}px"
        text = f"{ls.id}  z={ls.z:g}  {focus}"
        # label at the top-left visible corner, nudged so labels do not stack
        lx = min(max(min(x for x, _ in pts), 4), W - px * 12)
        ly = min(max(min(y for _, y in pts), 4), H - px * 2)
        while any(abs(lx - ux) < px * 8 and abs(ly - uy) < px * 1.4 for ux, uy in used):
            ly += px * 1.5
        used.append((lx, ly))
        _label(draw, (lx + 4, ly + 3), text, font, color)

    cam = p.camera
    info = (f"frame {state.frame}  t={state.t:.2f}s  scene '{p.scene_id}' (+{p.local_t:.2f}s)\n"
            f"camera pos=({cam.x:.2f}, {cam.y:.2f}, {cam.z:.2f}) zoom={cam.zoom:.2f} roll={cam.roll_deg:.1f}  "
            f"focus z={cam.focus_z:g}")
    if state.transition is not None:
        info += f"\ntransition {state.transition.type} {state.transition.progress * 100:.0f}%"
    if p.hidden:
        info += "\nhidden: " + ", ".join(h.id for h in p.hidden)
    l, t, r, b = draw.multiline_textbbox((8, 8), info, font=font)
    draw.rectangle((l - 6, t - 4, r + 6, b + 6), fill=(0, 0, 0, 200))
    draw.multiline_text((8, 8), info, font=font, fill="#FFFFFF")
    return np.asarray(Image.alpha_composite(img, over).convert("RGB"))


def contact_sheet(frames: list[np.ndarray], labels: list[str], columns: int | None = None,
                  max_width: int = 2400) -> np.ndarray:
    """Tile frames into one image with a caption under each."""
    n = len(frames)
    h0, w0 = frames[0].shape[:2]
    if columns is None:
        columns = max(1, min(n, int(round(math.sqrt(n * (h0 / w0) * 1.9)))))
    rows = math.ceil(n / columns)
    gap = 12
    cell_w = min(w0, (max_width - gap * (columns + 1)) // columns)
    cell_h = int(round(cell_w * h0 / w0))
    cap = max(16, cell_w // 14)
    font = _font(max(11, cap - 5))
    sheet = Image.new("RGB", (gap + columns * (cell_w + gap), gap + rows * (cell_h + cap + gap)), "#141414")
    draw = ImageDraw.Draw(sheet)
    for i, (frame, label) in enumerate(zip(frames, labels)):
        x = gap + (i % columns) * (cell_w + gap)
        y = gap + (i // columns) * (cell_h + cap + gap)
        sheet.paste(Image.fromarray(frame).resize((cell_w, cell_h), Image.LANCZOS), (x, y))
        draw.text((x + 2, y + cell_h + 2), label, font=font, fill="#DDDDDD")
    return np.asarray(sheet)
