# python-video

Vertikalni video klipovi (1080x1920) od nepokretnih slika, naracije i muzike. Sve se pravi u Pythonu alatom **kolaz**: jedan JSON scenario opisuje ceo film.

U repozitorijumu su kod, pravila, tekstovi, istraživanja i nalozi za slike, glas i muziku. **Slike, zvuk i video nisu ovde**: ostaju na računaru ili se prave ponovo.

## Koje vrste videa možemo da pravimo

| Vrsta | Kako izgleda | Uzor u `projekti/` | Pravila |
| --- | --- | --- | --- |
| **Dostupno** (objašnjenja, zagonetke, psihologija, nauka) | tamnozelena mreža, crno-beli isečci, ljubičaste trake i pločice, brojači, crveni krugovi i strelice, muzika „m2“ | `paradoks-lazljivca`, `koliko-predaka-dostupno`, `doorway-effect` | [DOSTUPNO.md](docs/DOSTUPNO.md) |
| **Papirni kolaž, istorija i mesta** | stari papir, dokumenti, pečati, mape, arhivske slike | `ada-kale`, `koliko-predaka`, `lazar-milica` | [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md) |
| **Istorijske ličnosti** | tamnocrveni papir i prave fotografije, bez izmišljenih portreta | `nadezda`, `milunka` | [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md) |
| **Ličnosti bez fotografija** | fotorealistične scene u kolažu | `jefimija` | [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md) |
| **Ljubavne i porodične priče** | filmski kadrovi, topla svetla, mnogo slika, jedan emotivni vrhunac | `pismo`, `pise-ti-sin` | [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md) |
| **Upozorenja i kinetički tekst** | reč po reč uz glas, podloge, prstenovi, sjajevi | `lazni-glas` | [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md) |
| **Ilustrovani kolaž u slojevima** | naslikani likovi, pomeranje pozadina, dubina | `dolina-jorgovana` | [PRODUKCIJA.md](docs/PRODUKCIJA.md) |
| **Bajke od AI video klipova** | slike oživljene modelom Kling, pa montaža | `snezna-kraljica` | [AI-VIDEO-KLING.md](docs/AI-VIDEO-KLING.md) |
| **Kratak AI video od jednog naloga** | jedan snimak od oko 15 s | `strela-flow` | [PROMPTOVI-ZA-AI.md](docs/PROMPTOVI-ZA-AI.md) |
| **Tekst koji uleće (Goran1, Tamara1)** | samo tipografija, slova uleću iz kamere | — | [skillovi](docs/skillovi/) |
| **Ugrađene ilustracije** | crteži iz koda, bez ijedne slike | `examples/art` | [CLAUDE.md](CLAUDE.md) |

Teme za nove klipove: [baza od 197 priča](docs/price/README.md).

## Kako nastaje jedan klip

1. **Istraživanje** (`istrazivanje.md`): činjenice iz najmanje dva izvora.
2. **Tekst** (`naracija.txt`): jedna emotivna nit, jedan vrhunac, pa tišina.
3. **Glas** u tri verzije. Dalje se ne ide dok nije odobren.
4. **Slike** (`plan.py` → `slike.json` → `slike.py`) i **muzika** (`audio/muzika.py`).
5. **Montaža** (`film.py` → `scenario.json`), pregled kadrova, pa render.
6. **Završna obrada** (`gotovo.py`), naslovne (`naslovna.py`) i tekst objave.

Ceo postupak: [VODIC-KLIPOVI.md](docs/VODIC-KLIPOVI.md). Šta je do sada urađeno: [DNEVNIK.md](docs/DNEVNIK.md). Sve o dokumentaciji: [docs/README.md](docs/README.md).

## Pokretanje

```
python -m venv .venv
.venv\Scripts\pip install -e .[all]
copy .env.example .env          # upisati svoje ključeve; .env se nikad ne šalje na git
.venv\Scripts\python.exe -m kolaz doctor
.venv\Scripts\python.exe -m pytest -q
```

Potrebni su i `ffmpeg` i `ffprobe`. Komande i polja scenarija opisuje [CLAUDE.md](CLAUDE.md), a nov računar [PODESAVANJE.md](docs/PODESAVANJE.md).

## Šta nedostaje posle kloniranja

- Mediji: `img/`, `audio/*.wav`, `klipovi/`, `out/`. Nalozi iz kojih su nastali su tu, ali AI servis svaki put napravi malo drugačiju sliku ili glas, pa čuvaj kopiju originala.
- `scenario.json` u projektima: pravi ga `film.py`, kad su slike i zvuk na mestu.
- Slika mreže za stil Dostupno (`docs/slike-dostupno/`): prenosi se ručno.
- Fontovi u projektima: Roboto je u `docs/skripte/fontovi/`.
