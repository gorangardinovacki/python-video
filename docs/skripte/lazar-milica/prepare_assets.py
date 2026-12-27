"""Cleans the delivered cut-outs into img/ (originals in incoming/ stay untouched)."""
import pathlib
import shutil
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = pathlib.Path(__file__).parent
OUT = HERE / "img"


def clean(src, dst):
    """Only lifts the body from about 99 % to full opacity; edges and colours stay as delivered."""
    im = Image.open(src).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: min(255, round(v * 255 / 250))))
    im.save(dst, compress_level=3)


def extend_sky(src, dst, ratio=9 / 16, sky=0.165):
    """Full-width picture in 9:16: only the plain sky above the cross is stretched."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    need, cut = round(w / ratio), int(h * sky)
    top = im.crop((0, 0, w, cut)).resize((w, cut + need - h), Image.BICUBIC)
    out = Image.new("RGB", (w, need))
    out.paste(top, (0, 0))
    out.paste(im.crop((0, cut, w, h)), (0, cut + need - h))
    out.save(dst)


def job(args):
    kind, src, dst = args
    {"cut": clean, "sky": extend_sky, "copy": shutil.copyfile}[kind](src, dst)


if __name__ == "__main__":
    inc = HERE / "incoming"
    jobs = [("cut", p, OUT / p.name) for d in ("img", "dodatak") for p in sorted((inc / d).glob("[LP]*.png"))]
    jobs += [("copy", p, OUT / p.name) for p in sorted((inc / "img").glob("B*.png")) if not p.name.startswith("B07")]
    name = "B07-ljubostinja-ilustracija.png"
    jobs.append(("sky", inc / "dodatak" / name, OUT / name))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(job, jobs))
    print(len(jobs), "files")
