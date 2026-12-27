"""Osvezava kopije skripti i tekstova u docs/skripte/ iz foldera projekti/ (i skillove u docs/skillovi/).
Pokretanje iz korena repozitorijuma:   python docs/skripte/osvezi.py
Kopira samo male tekstualne fajlove (.py .json .txt .md .sh .srt) i font. Ne kopira slike, zvuk, video, build/, out/ (osim
objave), generisane scenario*.json vece od 100 KB, logove ni .env. Postojece kopije prepisuje; nista drugo ne brise."""
import pathlib, shutil, sys

K = pathlib.Path(__file__).resolve().parent            # docs/skripte
R = K.parents[1]                                        # koren repozitorijuma
P = R / "projekti"
TEKST = {".py", ".json", ".txt", ".md", ".sh", ".srt"}
PRESKOCI = {"build", "__pycache__", "img", "img-v2", "ref", "izvor", "izvori", "incoming", "source", "source-v3", "assets",
            "klipovi", "proba", "node_modules"}
MAX = 100_000                                           # veci .json je generisan (scenario) i ne prenosi se


def uzmi(f: pathlib.Path) -> bool:
    if f.suffix.lower() not in TEKST: return False
    if f.name.endswith(".words.json") or f.name.endswith(".log"): return False
    if f.suffix == ".json" and f.stat().st_size > MAX: return False
    if f.parent.name == "audio" and f.suffix == ".txt": return False          # izlazi provera (l1.txt, n1.txt ...)
    return f.stat().st_size <= 200_000


n = 0
for proj in sorted(p for p in P.iterdir() if p.is_dir()):
    for f in proj.rglob("*"):
        rel = f.relative_to(proj)
        if not f.is_file() or any(d in PRESKOCI for d in rel.parts[:-1]) or not uzmi(f): continue
        if rel.parts[0] == "out" and f.suffix != ".txt": continue
        cilj = K / proj.name / rel
        cilj.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, cilj); n += 1

# Nalozi za klipove (mali su) idu i kad su u preskocenom folderu.
for f in P.glob("*/klipovi.json"):
    shutil.copy2(f, K / f.parent.name / f.name); n += 1

# Font koji koriste montaza.py, naslovna.py i stori.py (Roboto Black, licenca OFL).
for f in (P / "jefimija" / "assets" / "fonts").glob("*"):
    if f.name in ("Roboto-Black.ttf", "OFL.txt"):
        (K / "fontovi").mkdir(exist_ok=True); shutil.copy2(f, K / "fontovi" / f.name); n += 1

# Nasi skillovi (mali, ne mogu da se instaliraju sa interneta).
S = K.parent / "skillovi"
for src in (R / ".claude" / "skills" / "kolaz-collage-video", pathlib.Path.home() / ".claude" / "skills" / "Goran1",
            pathlib.Path.home() / ".claude" / "skills" / "Tamara1"):
    if (src / "SKILL.md").exists():
        (S / src.name).mkdir(parents=True, exist_ok=True); shutil.copy2(src / "SKILL.md", S / src.name / "SKILL.md"); n += 1

for f in (R / ".env.example", R / "skills-lock.json"):
    if f.exists(): shutil.copy2(f, K / ("env.example" if f.name == ".env.example" else f.name)); n += 1
print("kopirano fajlova:", n)
