# skripte/: kopije skripti, naloga i tekstova iz projekata

Ovo je kopija onoga što je u `projekti/` na dan 26. 12. 2026, bez slika, zvuka i videa. Služi da se na novom računaru ne piše sve iznova. Za novi film kopira se folder projekta, a ne napiše se novi.

## Šta je u ovom folderu

| Folder | Sadržaj | Napomena |
|---|---|---|
| `snezna-kraljica/` | Skripte: `slike.py`, `klip.py`, `montaza.py`, `naslovna.py`, `naslovna_b.py`, `stori.py`; audio skripte u `audio/`; nalozi `slike.json` i `klipovi.json`; tekstovi `naracija.txt`, `naracija-zarezi.txt`; `out/post.txt` | Ceo projekat AI klipova. Vidi [AI-VIDEO-KLING.md](../AI-VIDEO-KLING.md) |
| `strela-flow/` | `PROMPT-FLOW.md` (pravila za Omni), `prompt-video.txt`, `omni.py`, `slike.py`, `slike.json` | Omni video |
| `pismo/` | Skripte za film i slike, naracija, titl, `spisak.py`, `film.py` (pet verzija) | Kolaž |
| `nadezda/`, `milunka/`, `jefimija/`, `pise-ti-sin/` | Skripte i nalozi istorijskih i ljubavnih filmova | Kolaž |
| `lazar-milica/`, `lazni-glas/`, `dolina-jorgovana/` | Generatori scenarija i skripte | Kolaž |
| `fontovi/` | `Roboto-Black.ttf` i `OFL.txt` | Font za sve natpise |
| `skillovi` (u `docs/skillovi/`) | `kolaz-collage-video`, `Goran1`, `Tamara1` | Vidi [skillovi/](../skillovi/) |
| `skills-lock.json` | Verzije instaliranih Higgsfield skillova | Iz korena repozitorijuma |
| `env.example` | Prazan primer `.env` (imena promenljivih) | Pravi `.env` se ne kopira |

Pored toga u `docs/skripte/` je `osvezi.py`, skripta koja osvežava ceo folder iz `projekti/`.

## Šta nije u ovom folderu, i zašto

- **Slike** (`img/`, `ref/`, `incoming/`): veliki su i nisu tekst. Ostaju u `projekti/`.
- **Zvuk i video** (`audio/*.wav`, `*.mp3`, `klipovi/*.mp4`, `out/*.mp4`, `build/`): isto.
- **Odgovori servisa** (`klipovi/*.json` i `*.log`): sadrže adrese fajlova koje ističu i brojeve poslova. Nisu korisni na drugom računaru.
- **Veliki generisani scenariji** (`scenario*.json` preko 100 KB) i `*.words.json` (vremena reči, mogu da se naprave ponovo).
- **`.env`** i ključevi.

## Kako se koristi

**Pravljenje novog projekta** (primer: novi film `moja-prica`):

1. Iz korena repozitorijuma: kopirati `docs/skripte/snezna-kraljica/` u `projekti/moja-prica/`. Kopija sadrži samo skripte, naloge i tekstove; slike i zvuk se prave ponovo.
2. Upisati novu naraciju u `naracija.txt`.
3. Napraviti nove slike: `slike.json` se prepiše, pa `slike.py --provera` pa `slike.py`.
4. Glas, muzika, miks, montaža: ista komanda kao u dnevniku, u istom redosledu.

**Pažnja: putanje.** Skripte pretpostavljaju da je projekat u `projekti/<ime>/` u korenu repozitorijuma:

- `../../.venv/Scripts/python.exe` vodi do `.venv` u korenu.
- `montaza.py` čita font iz `projekti/jefimija/assets/fonts/Roboto-Black.ttf`. Bez foldera `jefimija` kopirati font iz `fontovi/` na tu putanju ili promeniti `FN` u skripti. `naslovna.py` i `stori.py` traže `Roboto-Black.ttf` u Windows fontovima i u projektima ispod `../`.
- `glas.py` i `muzika.py` čitaju `.env` iz korena repozitorijuma (tri nivoa iznad foldera `audio/`).
- `slike.py` i ostale skripte čitaju `.env` iz korena repozitorijuma; putanja je zapisana u svakoj skripti posebno (`parents[1]` ili `parents[2]`, zavisno od dubine foldera). Ako se projekat premesti, popraviti je.

**Osvežavanje kopije:**

```
.venv\Scripts\python.exe -X utf8 docs\skripte\osvezi.py
```

Skripta kopira male tekstualne fajlove (`.py`, `.json`, `.txt`, `.md`, `.sh`, `.srt`) iz svih `projekti/*`, preskače slike, zvuk, video, `build/`, `out/` (osim `.txt`), `img/`, `ref/`, `klipovi/` i fajlove preko 100 KB. Prepisuje postojeće kopije i ništa ne briše. Posle osvežavanja proveriti da nema ključeva.

## Napomena o starim putanjama

Pojedini zapisi u [DNEVNIK.md](../DNEVNIK.md) i u skriptama još pominju stare putanje (`dolina-jorgovana/` u korenu, `pismo/` u korenu, `C:\Users\Goran\...`). Ostavljene su kao istorija. Trenutna putanja je `projekti/<ime>/`.
