"""Draws the line pictures of the film as transparent 1080x1920 PNGs (no paper edge, no frame):
img/dna.png, img/mreza.png, img/niti-plave.png, img/niti-crvene.png.

Run once, before film.py:  ../../.venv/Scripts/python.exe -X utf8 elementi.py
"""
import math
import pathlib
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).parent
W, H, SS = 1080, 1920, 2  # drawn at twice the size, then reduced: smooth edges
CYAN, RED, YELLOW, WHITE = (57, 208, 255), (255, 59, 48), (255, 210, 31), (255, 255, 255)


def canvas():
    return Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))


def dot(d, x, y, r, fill):
    d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=fill)


def glowed(im, radius):
    """The picture with a soft halo of itself underneath."""
    halo = im.filter(ImageFilter.GaussianBlur(radius * SS))
    out = Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 0)), halo)
    out = Image.alpha_composite(out, halo)
    return Image.alpha_composite(out, im)


def save(im, name):
    im.resize((W, H), Image.LANCZOS).save(ROOT / "img" / name, optimize=True)
    print("wrote img/" + name)


def dna():
    """Double helix: cyan and red strands, white rungs, the back half dimmer."""
    im = canvas()
    d = ImageDraw.Draw(im)
    period, amp, cx = 560.0, 230.0, W / 2
    pts = []
    y = -20.0
    while y <= H + 20:
        th = 2 * math.pi * y / period
        pts.append((cx + amp * math.sin(th), cx - amp * math.sin(th), y, math.cos(th)))
        y += 6.0
    for k, (xa, xb, y, z) in enumerate(pts):
        if k % 28 == 0:
            d.line([(xa * SS, y * SS), (xb * SS, y * SS)], fill=(255, 255, 255, 120), width=5 * SS)
    for front in (False, True):
        for xa, xb, y, z in pts:
            for x, col, zz in ((xa, CYAN, z), (xb, RED, -z)):
                if (zz > 0) == front:
                    dot(d, x, y, 9 if front else 5, col + ((255 if front else 110),))
    return glowed(im, 14)


def mreza():
    """Dot grid, 14 x 24, with 14 yellow dots picked at random: the places for ancestors."""
    im = canvas()
    d = ImageDraw.Draw(im)
    cols, rows = 14, 24
    x0, x1, y0, y1 = 110, 970, 330, 1590
    picked = set(random.Random(11).sample(range(cols * rows), 14))
    for r in range(rows):
        for c in range(cols):
            x = x0 + (x1 - x0) * c / (cols - 1)
            y = y0 + (y1 - y0) * r / (rows - 1)
            if r * cols + c in picked:
                dot(d, x, y, 13, YELLOW + (255,))
            else:
                dot(d, x, y, 5, (255, 255, 255, 80))
    return glowed(im, 10)


def bezier(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def niti(color, seed):
    """Threads from many people at the bottom, all meeting at one node at the top."""
    im = canvas()
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    top = (W / 2, 520.0)
    for _ in range(30):
        start = (rnd.uniform(70, 1010), rnd.uniform(1150, 1830))
        ctrl = ((start[0] + top[0]) / 2 + rnd.uniform(-200, 200), (start[1] + top[1]) / 2 + rnd.uniform(-140, 140))
        path = [bezier(start, ctrl, top, k / 80) for k in range(81)]
        d.line([(x * SS, y * SS) for x, y in path], fill=color + (150,), width=4 * SS, joint="curve")
        for t in (0.3, 0.6):
            x, y = bezier(start, ctrl, top, t)
            dot(d, x, y, 7, color + (230,))
        dot(d, start[0], start[1], 13, color + (255,))
    dot(d, top[0], top[1], 30, color + (255,))
    ring = 58
    d.ellipse([(top[0] - ring) * SS, (top[1] - ring) * SS, (top[0] + ring) * SS, (top[1] + ring) * SS],
              outline=color + (255,), width=6 * SS)
    return glowed(im, 12)


if __name__ == "__main__":
    (ROOT / "img").mkdir(exist_ok=True)
    save(dna(), "dna.png")
    save(mreza(), "mreza.png")
    save(niti(CYAN, 5), "niti-plave.png")
    save(niti(RED, 9), "niti-crvene.png")
